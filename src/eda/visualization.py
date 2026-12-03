"""Generate 300 DPI Vietnamese EDA figures across 12 subfolders plus figure & table manifests."""

from __future__ import annotations

from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from src.utils.paths import resolve_project_path


SUBFOLDERS = [
    "overview",
    "distributions",
    "temporal",
    "delivery",
    "geographic",
    "product",
    "seller",
    "customer_experience",
    "correlation",
    "statistics",
    "contribution",
    "sensitivity",
]


def _setup_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _save_fig(
    fig: plt.Figure,
    rel_path: str,
    caption: str,
    registry: list[dict[str, Any]],
    *,
    fig_id: str,
    title: str,
    subfolder: str,
    population: str,
    source_table: str,
    question_id: str,
) -> None:
    out_path = resolve_project_path(rel_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.text(0.5, 0.01, caption, ha="center", va="bottom", fontsize=8, color="#555555")
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    registry.append({
        "Figure_ID": fig_id,
        "Subfolder": subfolder,
        "Title": title,
        "Relative_Path": rel_path,
        "Population": population,
        "Source_Table": source_table,
        "Question_ID": question_id,
        "DPI": 300,
        "Size_Bytes": out_path.stat().st_size,
        "Status": "GENERATED",
    })


def generate_all_eda_figures(
    work_df: pd.DataFrame,
    pop_reg: pd.DataFrame,
    temporal_res: dict[str, pd.DataFrame],
    contrib_res: dict[str, Any],
    geo_res: dict[str, pd.DataFrame],
    prod_res: dict[str, pd.DataFrame],
    seller_res: dict[str, pd.DataFrame],
    cust_res: dict[str, pd.DataFrame],
    stat_res: dict[str, pd.DataFrame],
    bias_res: dict[str, pd.DataFrame],
    eda_res: dict[str, pd.DataFrame],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate all 12 subfolder figures at 300 DPI and write figure_manifest.csv & table_manifest.csv."""
    _setup_style()
    fig_root = resolve_project_path("artifacts/figures/eda")
    for sub in SUBFOLDERS:
        (fig_root / sub).mkdir(parents=True, exist_ok=True)

    fig_reg: list[dict[str, Any]] = []

    kpi_df = work_df[work_df["eligible_for_delivery_kpi"]]
    rev_df = work_df[work_df["has_review"]]
    del_rev = work_df[work_df["eligible_for_delivery_kpi"] & work_df["has_review"]]

    # 1. Overview: Population funnels & baseline KPI rates
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    pop_show = pop_reg[pop_reg["Population_ID"].isin([
        "POP_ALL_ORDERS", "POP_HAS_REVIEW", "POP_DELIVERED", "POP_DELIVERY_KPI", "POP_DELIVERY_REVIEW", "POP_STABLE_PERIOD"
    ])].copy()
    axes[0].barh(pop_show["Population_ID"], pop_show["Order_Count"], color="#1f4e79")
    axes[0].invert_yaxis()
    for idx, v in enumerate(pop_show["Order_Count"]):
        axes[0].text(v + 800, idx, f"{int(v):,}", va="center", fontsize=8.5)
    axes[0].set_title("Quy mô các quần thể phân tích chính")
    axes[0].set_xlabel("Số đơn hàng (order_id)")
    axes[0].set_xlim(0, pop_show["Order_Count"].max() * 1.18)

    kpi_bar_labels = [
        "Giao trễ\n(POP_DELIVERY_KPI)",
        "Review <=2\n(POP_HAS_REVIEW)",
        "Review <=2 khi trễ\n(POP_DELIVERY_REVIEW)",
        "Review <=2 khi không trễ\n(POP_DELIVERY_REVIEW)",
    ]
    vals = [
        kpi_df["is_late"].mean() * 100.0,
        (rev_df["review_score"] <= 2).mean() * 100.0,
        (del_rev.loc[del_rev["is_late"] == 1, "review_score"] <= 2).mean() * 100.0,
        (del_rev.loc[del_rev["is_late"] == 0, "review_score"] <= 2).mean() * 100.0,
    ]
    colors = ["#c0392b", "#2980b9", "#922b21", "#27ae60"]
    bars = axes[1].bar(kpi_bar_labels, vals, color=colors)
    for b, val in zip(bars, vals):
        axes[1].text(b.get_x() + b.get_width() / 2, val + 1.0, f"{val:.2f}%", ha="center", fontsize=9, fontweight="bold")
    axes[1].set_title("Các tỷ lệ KPI nền tảng (%)")
    axes[1].set_ylabel("Tỷ lệ (%)")
    axes[1].set_ylim(0, max(vals) * 1.18)
    axes[1].tick_params(axis="x", labelsize=8)
    fig.suptitle("Tổng quan quần thể và các chỉ số cốt lõi Olist (TASK 03)", fontsize=13, fontweight="bold")
    _save_fig(
        fig, "artifacts/figures/eda/overview/kpi_summary_banner.png",
        "Nguồn: clean_orders.parquet (TASK 02) | Phạm vi: POP_ALL_ORDERS (n=99,441), POP_DELIVERY_KPI (n=96,447)",
        fig_reg, fig_id="FIG-01", title="Tổng quan quần thể & KPI nền tảng", subfolder="overview",
        population="POP_ALL_ORDERS / POP_DELIVERY_KPI", source_table="data/metadata/population_registry.csv", question_id="Q01;Q17",
    )

    # 2. Distributions: numeric histograms + categorical top bars
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    plot_specs = [
        ("total_price", "Tổng giá sản phẩm (BRL, cắt P99)", "#1f4e79", 0.99),
        ("total_freight", "Tổng phí vận chuyển (BRL, cắt P99)", "#2980b9", 0.99),
        ("total_product_weight_g", "Tổng khối lượng (gram, cắt P99)", "#27ae60", 0.99),
        ("primary_seller_distance_km", "Khoảng cách Haversine ước lượng (km, cắt P99)", "#d35400", 0.99),
    ]
    for ax, (col, ttl, clr, q) in zip(axes.flat, plot_specs):
        s = work_df[col].dropna()
        cap = s.quantile(q)
        s_clip = s[s <= cap]
        ax.hist(s_clip, bins=40, color=clr, alpha=0.85, edgecolor="white")
        ax.axvline(s.median(), color="black", linestyle="--", linewidth=1.3, label=f"Median={s.median():.1f}")
        ax.set_title(f"{ttl} (n={len(s):,})")
        ax.legend(fontsize=8)
    fig.suptitle("Phân bố đơn biến các biến định lượng chính (cắt ngưỡng P99 để hiển thị rõ)", fontsize=13, fontweight="bold")
    _save_fig(
        fig, "artifacts/figures/eda/distributions/numeric_distributions.png",
        "Nguồn: clean_orders.parquet | Phạm vi: Giá trị hợp lệ <= P99",
        fig_reg, fig_id="FIG-02", title="Phân bố các biến định lượng chính", subfolder="distributions",
        population="POP_ALL_ORDERS", source_table="artifacts/tables/eda/descriptive_statistics.csv", question_id="Q13;Q14",
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    st_vc = work_df["customer_state_clean"].value_counts().head(10)
    axes[0].barh(st_vc.index[::-1], st_vc.values[::-1], color="#1f4e79")
    axes[0].set_title("Top 10 bang khách hàng theo số đơn")
    axes[0].set_xlabel("Số đơn hàng")
    pay_vc = work_df["primary_payment_type"].fillna("MISSING").value_counts()
    axes[1].barh(pay_vc.index[::-1], pay_vc.values[::-1], color="#2e86c1")
    axes[1].set_title("Phân bố phương thức thanh toán chính")
    axes[1].set_xlabel("Số đơn hàng")
    _save_fig(
        fig, "artifacts/figures/eda/distributions/categorical_overview.png",
        "Nguồn: clean_orders.parquet | Phạm vi: POP_ALL_ORDERS (n=99,441)",
        fig_reg, fig_id="FIG-03", title="Tổng quan phân bố theo bang và thanh toán", subfolder="distributions",
        population="POP_ALL_ORDERS", source_table="artifacts/tables/eda/categorical_summary.csv", question_id="Q07;Q15",
    )

    # 3. Temporal: Stable 20-month late rate trend + 26-month order volume
    monthly = temporal_res["monthly_kpis"]
    stable_m = monthly[monthly["Stable_Period_Flag"]].copy().reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(12, 5))
    x = np.arange(len(stable_m))
    y = stable_m["Late_Rate"] * 100.0
    y_lo = stable_m["Late_Rate_CI_Low"] * 100.0
    y_hi = stable_m["Late_Rate_CI_High"] * 100.0
    ax.plot(x, y, marker="o", color="#c0392b", linewidth=2.2, label="Tỷ lệ giao trễ (%)")
    ax.fill_between(x, y_lo, y_hi, color="#c0392b", alpha=0.15, label="Wilson 95% CI")
    ax.axhline(kpi_df["is_late"].mean() * 100.0, color="#1f4e79", linestyle="--", linewidth=1.2, label=f"Trung bình chung ({kpi_df['is_late'].mean()*100:.2f}%)")
    p_idx = int(np.argmax(y.to_numpy()))
    l_idx = int(np.argmin(y.to_numpy()))
    ax.annotate(f"Đỉnh: {stable_m.iloc[p_idx]['Year_Month']}\n{y.iloc[p_idx]:.2f}%", xy=(p_idx, y.iloc[p_idx]), xytext=(max(0, p_idx - 2.5), y.iloc[p_idx] + 1.5), arrowprops={"arrowstyle": "->"}, fontsize=9, fontweight="bold")
    ax.annotate(f"Thấp nhất: {stable_m.iloc[l_idx]['Year_Month']}\n{y.iloc[l_idx]:.2f}%", xy=(l_idx, y.iloc[l_idx]), xytext=(l_idx, y.iloc[l_idx] + 3.0), arrowprops={"arrowstyle": "->"}, fontsize=9, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(stable_m["Year_Month"], rotation=45, ha="right", fontsize=8.5)
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_title("Diễn biến tỷ lệ giao trễ theo tháng (giai đoạn ổn định 2017-01..2018-08)")
    ax.legend()
    _save_fig(
        fig, "artifacts/figures/eda/temporal/monthly_late_rate_trend.png",
        "Nguồn: monthly_kpis.csv | Phạm vi: POP_STABLE_WINDOW (2017-01..2018-08, n>=500 đơn/tháng theo DEC-012)",
        fig_reg, fig_id="FIG-04", title="Xu hướng tỷ lệ giao trễ theo tháng (2017-01..2018-08)", subfolder="temporal",
        population="POP_STABLE_WINDOW", source_table="artifacts/tables/eda/monthly_kpis.csv", question_id="Q01;Q02;Q06",
    )

    fig, ax = plt.subplots(figsize=(13, 5))
    bar_colors = ["#95a5a6" if bool(f) else "#1f4e79" for f in monthly["Low_Sample_Flag"]]
    ax.bar(np.arange(len(monthly)), monthly["Total_Orders"], color=bar_colors)
    ax.axhline(500, color="#c0392b", linestyle="--", linewidth=1.2, label="Ngưỡng DEC-012 (500 đơn)")
    ax.set_xticks(np.arange(len(monthly)))
    ax.set_xticklabels(monthly["Year_Month"], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Tổng số đơn hàng")
    ax.set_title("Sản lượng đơn hàng qua đủ 26 tháng lịch (xám = tháng biên ít mẫu <500 theo DEC-012)")
    ax.legend()
    _save_fig(
        fig, "artifacts/figures/eda/temporal/monthly_order_volume.png",
        "Nguồn: monthly_kpis.csv | Phạm vi: 26 tháng lịch liên tục 2016-09..2018-10 (bao gồm tháng trống 2016-11 = 0 đơn)",
        fig_reg, fig_id="FIG-05", title="Sản lượng đơn hàng qua 26 tháng lịch", subfolder="temporal",
        population="POP_MONTHLY_26", source_table="artifacts/tables/eda/monthly_kpis.csv", question_id="Q01;Q04",
    )

    # 4. Delivery: delay days histogram & processing vs transit bars
    fig, ax = plt.subplots(figsize=(11, 5))
    dd_clip = kpi_df["delivery_delay_days"].clip(-35, 35)
    ax.hist(dd_clip, bins=71, color="#2980b9", edgecolor="white", alpha=0.85)
    ax.axvline(0.5, color="#c0392b", linestyle="--", linewidth=1.8, label=f"Ngưỡng trễ (>0 ngày): {kpi_df['is_late'].mean():.2%}")
    ax.set_xlabel("delivery_delay_days (ngày dương = giao trễ; cắt hiển thị [-35, +35])")
    ax.set_ylabel("Số đơn hàng")
    ax.set_title(f"Phân bố số ngày giao trễ theo ngày lịch (POP_DELIVERY_KPI, n={len(kpi_df):,})")
    ax.legend()
    _save_fig(
        fig, "artifacts/figures/eda/delivery/delivery_delay_histogram.png",
        "Nguồn: clean_orders.parquet | Phạm vi: POP_DELIVERY_KPI (n=96,447)",
        fig_reg, fig_id="FIG-06", title="Phân bố số ngày giao trễ", subfolder="delivery",
        population="POP_DELIVERY_KPI", source_table="artifacts/tables/eda/delivery_delay_distribution.csv", question_id="Q05;Q18",
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    tr_sub = work_df[work_df["eligible_for_delivery_kpi"]].copy()
    labels_g = ["Xử lý (Processing)\nKhông trễ", "Xử lý (Processing)\nGiao trễ", "Vận chuyển (Transit)\nKhông trễ", "Vận chuyển (Transit)\nGiao trễ"]
    meds = [
        tr_sub.loc[(tr_sub["eligible_for_processing_kpi"]) & (tr_sub["is_late"] == 0), "processing_time_hours"].median(),
        tr_sub.loc[(tr_sub["eligible_for_processing_kpi"]) & (tr_sub["is_late"] == 1), "processing_time_hours"].median(),
        tr_sub.loc[(tr_sub["eligible_for_transit_kpi"]) & (tr_sub["is_late"] == 0), "transit_time_hours"].median(),
        tr_sub.loc[(tr_sub["eligible_for_transit_kpi"]) & (tr_sub["is_late"] == 1), "transit_time_hours"].median(),
    ]
    bars = ax.bar(labels_g, meds, color=["#27ae60", "#e67e22", "#2980b9", "#c0392b"])
    for b, m in zip(bars, meds):
        ax.text(b.get_x() + b.get_width() / 2, m + 4, f"{m:.1f}h\n({m/24:.1f}d)", ha="center", fontsize=9)
    ax.set_ylabel("Thời gian trung vị (giờ)")
    ax.set_ylim(0, max(meds) * 1.2)
    ax.set_title("So sánh trung vị thời gian xử lý và thời gian vận chuyển giữa đơn đúng hạn vs giao trễ")
    _save_fig(
        fig, "artifacts/figures/eda/delivery/processing_vs_transit_time.png",
        "Nguồn: processing_time_summary.csv & transit_time_summary.csv | Phạm vi: POP_PROCESSING_KPI & POP_TRANSIT_KPI",
        fig_reg, fig_id="FIG-07", title="Thời gian xử lý vs thời gian vận chuyển theo trạng thái trễ", subfolder="delivery",
        population="POP_PROCESSING_KPI / POP_TRANSIT_KPI", source_table="artifacts/tables/eda/transit_time_summary.csv", question_id="Q05",
    )

    # 5. Geographic: state late rate vs volume, route type, distance bins
    gst = geo_res["customer_state"].sort_values("Denominator", ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(11, 5.5))
    colors_st = ["#95a5a6" if bool(w) else "#c0392b" for w in gst["Low_Sample_Flag"]]
    bars = ax.bar(gst["Group"], gst["Rate"] * 100.0, color=colors_st)
    for b, (_, r) in zip(bars, gst.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["Rate"] * 100.0 + 0.4, f"{r['Rate']*100:.1f}%\n(n={int(r['Denominator']):,})", ha="center", fontsize=7.5)
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_ylim(0, gst["Rate"].max() * 125)
    ax.set_title("Tỷ lệ giao trễ ở Top 15 bang khách hàng lớn nhất (kèm cỡ mẫu)")
    _save_fig(
        fig, "artifacts/figures/eda/geographic/state_late_rate_vs_volume.png",
        "Nguồn: customer_state_analysis.csv | Phạm vi: POP_DELIVERY_KPI",
        fig_reg, fig_id="FIG-08", title="Tỷ lệ giao trễ Top 15 bang khách hàng", subfolder="geographic",
        population="POP_DELIVERY_KPI", source_table="artifacts/tables/eda/customer_state_analysis.csv", question_id="Q07;Q11",
    )

    rt_df = geo_res["delivery_route"]
    rt_df = rt_df[rt_df["Route_Level"] == "Intra_vs_Inter"].copy()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(rt_df["Group"], rt_df["Rate"] * 100.0, color=["#27ae60", "#c0392b", "#d35400"])
    for b, (_, r) in zip(bars, rt_df.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["Rate"] * 100.0 + 0.3, f"{r['Rate']*100:.2f}%\n(n={int(r['Denominator']):,})", ha="center", fontsize=9)
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_ylim(0, rt_df["Rate"].max() * 128)
    ax.set_title("So sánh tỷ lệ giao trễ giữa đơn nội bang, liên bang và hỗn hợp đa người bán")
    _save_fig(
        fig, "artifacts/figures/eda/geographic/interstate_vs_intrastate.png",
        "Nguồn: delivery_route_analysis.csv | Phạm vi: POP_DELIVERY_KPI",
        fig_reg, fig_id="FIG-09", title="Tỷ lệ giao trễ theo loại tuyến nội bang vs liên bang", subfolder="geographic",
        population="POP_DELIVERY_KPI", source_table="artifacts/tables/eda/delivery_route_analysis.csv", question_id="Q08",
    )

    dist_df = geo_res["distance"].copy()
    fig, ax = plt.subplots(figsize=(9.5, 5))
    bars = ax.bar(dist_df["Group"], dist_df["Rate"] * 100.0, color="#2980b9")
    for b, (_, r) in zip(bars, dist_df.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["Rate"] * 100.0 + 0.3, f"{r['Rate']*100:.2f}%\n(n={int(r['Denominator']):,})", ha="center", fontsize=8.5)
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_ylim(0, dist_df["Rate"].max() * 125)
    ax.set_title("Tỷ lệ giao trễ theo khoảng cách Haversine ước lượng (seller -> buyer)")
    _save_fig(
        fig, "artifacts/figures/eda/geographic/distance_vs_late_rate.png",
        "Nguồn: distance_analysis.csv | Lưu ý: Khoảng cách Haversine từ centroid ZIP (W10 kiểm tra độ nhạy)",
        fig_reg, fig_id="FIG-10", title="Khoảng cách Haversine vs tỷ lệ giao trễ", subfolder="geographic",
        population="POP_DELIVERY_KPI (valid geo)", source_table="artifacts/tables/eda/distance_analysis.csv", question_id="Q09",
    )

    # 6. Product: Top categories & weight vs delay
    cat_df = prod_res["primary_category"]
    cat_top = cat_df[~cat_df["Low_Sample_Flag"]].sort_values("Rate", ascending=False).head(15)
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(cat_top["Group"][::-1], cat_top["Rate"][::-1] * 100.0, color="#8e44ad")
    for idx, (_, r) in enumerate(cat_top.iloc[::-1].iterrows()):
        ax.text(r["Rate"] * 100.0 + 0.2, idx, f"{r['Rate']*100:.2f}% (n={int(r['Denominator']):,})", va="center", fontsize=8)
    ax.set_xlabel("Tỷ lệ giao trễ (%)")
    ax.set_xlim(0, cat_top["Rate"].max() * 130)
    ax.set_title("Top 15 danh mục sản phẩm có tỷ lệ giao trễ cao nhất (đủ mẫu n >= 30)")
    _save_fig(
        fig, "artifacts/figures/eda/product/top_categories_late_rate.png",
        "Nguồn: primary_category_analysis.csv | Phạm vi: POP_DELIVERY_KPI (Primary category, n>=30)",
        fig_reg, fig_id="FIG-11", title="Top 15 danh mục sản phẩm có tỷ lệ giao trễ cao", subfolder="product",
        population="POP_DELIVERY_KPI", source_table="artifacts/tables/eda/primary_category_analysis.csv", question_id="Q12",
    )

    pc_df = prod_res["product_characteristics"]
    wt_rows = pc_df[pc_df["Dimension"] == "Weight_Bins_Complete_Coverage_100pct"]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    bars = ax.bar(wt_rows["Group"], wt_rows["Rate"] * 100.0, color="#16a085")
    for b, (_, r) in zip(bars, wt_rows.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["Rate"] * 100.0 + 0.25, f"{r['Rate']*100:.2f}%\n(n={int(r['Denominator']):,})", ha="center", fontsize=8.5)
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_ylim(0, wt_rows["Rate"].max() * 125)
    ax.set_title("Tỷ lệ giao trễ theo nhóm trọng lượng sản phẩm (complete weight)")
    _save_fig(
        fig, "artifacts/figures/eda/product/weight_volume_vs_delay.png",
        "Nguồn: product_characteristic_analysis.csv | Phạm vi: POP_COMPLETE_WEIGHT_KPI (W12)",
        fig_reg, fig_id="FIG-12", title="Trọng lượng sản phẩm vs tỷ lệ giao trễ", subfolder="product",
        population="POP_COMPLETE_WEIGHT_KPI", source_table="artifacts/tables/eda/product_characteristic_analysis.csv", question_id="Q13",
    )

    # 7. Seller: volume vs late rate & segments
    sb_df = seller_res["seller_performance"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    small_s = sb_df[sb_df["Low_Sample_Flag"] & (sb_df["Denominator"] > 0)]
    rel_s = sb_df[~sb_df["Low_Sample_Flag"]]
    axes[0].scatter(small_s["Denominator"], small_s["Rate"] * 100.0, alpha=0.3, s=15, color="#95a5a6", label="< 30 đơn (nhiễu cao)")
    axes[0].scatter(rel_s["Denominator"], rel_s["Rate"] * 100.0, alpha=0.6, s=25, color="#c0392b", label=">= 30 đơn (W11)")
    axes[0].axvline(30, color="black", linestyle="--", linewidth=1.2)
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Số đơn KPI của seller (thang log)")
    axes[0].set_ylabel("Tỷ lệ giao trễ (%)")
    axes[0].set_title("Phân tán quy mô seller vs tỷ lệ giao trễ")
    axes[0].legend(fontsize=8)

    sseg = seller_res["seller_volume_segments"]
    axes[1].bar(sseg["Volume_Segment"], sseg["Pooled_Late_Rate"] * 100.0, color="#2c3e50")
    axes[1].tick_params(axis="x", rotation=20, labelsize=8)
    axes[1].set_ylabel("Tỷ lệ giao trễ (%)")
    axes[1].set_title("Tỷ lệ giao trễ theo phân khúc quy mô seller")
    _save_fig(
        fig, "artifacts/figures/eda/seller/seller_late_rate_vs_volume.png",
        "Nguồn: seller_performance.csv | Phạm vi: POP_SELLER_BRIDGE (W11 cảnh báo n<30)",
        fig_reg, fig_id="FIG-13", title="Hiệu suất seller theo quy mô đơn hàng", subfolder="seller",
        population="POP_SELLER_BRIDGE", source_table="artifacts/tables/eda/seller_performance.csv", question_id="Q16",
    )

    # 8. Customer experience: delay vs low review, severity curve, on-time low review
    dvr_df = cust_res["delay_vs_review"]
    three = dvr_df[dvr_df["Dimension"] == "Three_Way_Timing"].copy()
    fig, ax = plt.subplots(figsize=(8.5, 5))
    bars = ax.bar(three["Group"], three["Rate"] * 100.0, color=["#27ae60", "#f39c12", "#c0392b"])
    for b, (_, r) in zip(bars, three.iterrows()):
        ax.text(b.get_x() + b.get_width() / 2, r["Rate"] * 100.0 + 1.2, f"{r['Rate']*100:.2f}%\n(n={int(r['Reviewed_Orders']):,})", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("Tỷ lệ đánh giá thấp (review_score <= 2) (%)")
    ax.set_ylim(0, three["Rate"].max() * 125)
    ax.set_title("Tỷ lệ đánh giá thấp theo trạng thái giao hàng (POP_DELIVERY_REVIEW)")
    _save_fig(
        fig, "artifacts/figures/eda/customer_experience/delay_vs_low_review.png",
        "Nguồn: delay_vs_review.csv | Lưu ý: review_score <= 2 là proxy không hài lòng, không phải hoàn trả thực tế",
        fig_reg, fig_id="FIG-14", title="Trạng thái giao hàng vs tỷ lệ đánh giá thấp", subfolder="customer_experience",
        population="POP_DELIVERY_REVIEW", source_table="artifacts/tables/eda/delay_vs_review.csv", question_id="Q17",
    )

    sev_df = cust_res["delay_severity_vs_low_review"]
    fig, ax = plt.subplots(figsize=(11, 5.5))
    x_s = np.arange(len(sev_df))
    y_s = sev_df["Rate"] * 100.0
    err_lo = (sev_df["Rate"] - sev_df["CI_Low"]) * 100.0
    err_hi = (sev_df["CI_High"] - sev_df["Rate"]) * 100.0
    ax.errorbar(x_s, y_s, yerr=[err_lo, err_hi], fmt="o-", color="#922b21", linewidth=2.3, capsize=4)
    for xi, yi, ni in zip(x_s, y_s, sev_df["Reviewed_Orders"]):
        ax.text(xi, yi + 2.5, f"{yi:.1f}%\n({int(ni):,})", ha="center", fontsize=8)
    ax.set_xticks(x_s)
    ax.set_xticklabels(sev_df["Group"], rotation=20, ha="right", fontsize=8.5)
    ax.set_ylabel("Tỷ lệ đánh giá thấp <=2 sao (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Đường cong leo thang trải nghiệm tiêu cực theo mức độ trễ giao hàng (95% Wilson CI)")
    _save_fig(
        fig, "artifacts/figures/eda/customer_experience/delay_severity_curve.png",
        "Nguồn: delay_severity_vs_low_review.csv | Phạm vi: POP_DELIVERY_REVIEW",
        fig_reg, fig_id="FIG-15", title="Đường cong mức độ trễ vs đánh giá thấp", subfolder="customer_experience",
        population="POP_DELIVERY_REVIEW", source_table="artifacts/tables/eda/delay_severity_vs_low_review.csv", question_id="Q18",
    )

    ot_df = cust_res["customer_experience_segments"].copy()
    ot_df["Label"] = ot_df["Dimension"] + ": " + ot_df["Group"].astype(str)
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.barh(ot_df["Label"][::-1], ot_df["Rate"][::-1] * 100.0, color="#d35400")
    for idx, (_, r) in enumerate(ot_df.iloc[::-1].iterrows()):
        ax.text(r["Rate"] * 100.0 + 0.4, idx, f"{r['Rate']*100:.2f}% (n={int(r['Reviewed_Orders']):,})", va="center", fontsize=7.5)
    ax.set_xlabel("Tỷ lệ đánh giá thấp (%)")
    ax.set_xlim(0, ot_df["Rate"].max() * 132)
    ax.set_title("Tỷ lệ đánh giá thấp qua các phân khúc khách hàng, đơn hàng & nhóm không trễ")
    _save_fig(
        fig, "artifacts/figures/eda/customer_experience/on_time_low_review_segments.png",
        "Nguồn: customer_experience_segments.csv | Phạm vi: POP_HAS_REVIEW & POP_DELIVERY_REVIEW",
        fig_reg, fig_id="FIG-16", title="Phân khúc trải nghiệm khách hàng & đánh giá thấp", subfolder="customer_experience",
        population="POP_HAS_REVIEW / POP_DELIVERY_REVIEW", source_table="artifacts/tables/eda/customer_experience_segments.csv", question_id="Q19;Q21",
    )

    # 9. Correlation: Spearman heatmap (no IDs)
    corr_cols = [
        "delivery_delay_days", "processing_time_hours", "transit_time_hours",
        "total_delivery_time_hours", "estimated_delivery_window_days",
        "primary_seller_distance_km", "total_price", "total_freight",
        "total_product_weight_g", "n_items", "review_score",
    ]
    sp_mat = work_df[corr_cols].astype(float).corr(method="spearman")
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(sp_mat, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-1, vmax=1, ax=ax, annot_kws={"size": 8})
    ax.set_title("Ma trận tương quan Spearman các biến định lượng hợp lệ (không dùng ID/ZIP)")
    _save_fig(
        fig, "artifacts/figures/eda/correlation/numeric_correlation_heatmap.png",
        "Nguồn: clean_orders.parquet -> correlation_matrix.csv | Phương pháp: Spearman rank correlation",
        fig_reg, fig_id="FIG-17", title="Ma trận tương quan Spearman các biến định lượng", subfolder="correlation",
        population="POP_ALL_ORDERS (pairwise complete)", source_table="artifacts/tables/eda/correlation_matrix.csv", question_id="Q14;Q20",
    )

    # 10. Statistics: Hypothesis test summary
    tdf = stat_res["statistical_test_results"].copy()
    fig, ax = plt.subplots(figsize=(10.5, 5))
    labels_h = [f"{r['Hypothesis_ID']}: {r['Effect_Size_Name']}" for _, r in tdf.iterrows()]
    neg_log_p = [-np.log10(max(float(p), 1e-16)) for p in tdf["Adjusted_p_Value_Holm"]]
    ax.barh(labels_h[::-1], neg_log_p[::-1], color="#1f4e79")
    for idx, (_, r) in enumerate(tdf.iloc[::-1].iterrows()):
        p_txt = "<1e-16" if r["Adjusted_p_Value_Holm"] < 1e-16 else f"{r['Adjusted_p_Value_Holm']:.2e}"
        ax.text(neg_log_p[::-1][idx] + 0.3, idx, f"Holm p={p_txt} | val={r['Effect_Size_Value']:.3f}", va="center", fontsize=8)
    ax.axvline(-np.log10(0.05), color="#c0392b", linestyle="--", label="Ngưỡng Holm alpha=0.05")
    ax.set_xlabel("-log10(Holm Adjusted p-value) [cắt trần tại 16]")
    ax.set_xlim(0, 24)
    ax.set_title("Tổng hợp kết quả kiểm định giả thuyết H01–H07 (kèm Effect Size & Holm-Bonferroni)")
    ax.legend()
    _save_fig(
        fig, "artifacts/figures/eda/statistics/hypothesis_effect_sizes.png",
        "Nguồn: statistical_test_results.csv | Hiệu chỉnh đa kiểm định: Holm-Bonferroni",
        fig_reg, fig_id="FIG-18", title="Tổng hợp kết quả kiểm định H01–H07", subfolder="statistics",
        population="POP_DELIVERY_REVIEW / POP_DELIVERY_KPI", source_table="artifacts/tables/eda/statistical_test_results.csv", question_id="Q17;Q18;Q20",
    )

    # 11. Contribution: Peak month Kitagawa decomposition
    mc = contrib_res["contributions_df"]
    peak_st_rows = mc[(mc["Comparison_Label"] == "HIGHEST_VS_PREV_MONTH") & (mc["Dimension"] == "customer_state_clean")].head(10)
    inc_st_rows = mc[(mc["Comparison_Label"] == "LARGEST_MOM_INCREASE") & (mc["Dimension"] == "customer_state_clean")]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    peak_rate = mc[(mc["Comparison_Label"] == "HIGHEST_VS_PREV_MONTH") & (mc["Dimension"] == "customer_state_clean")]["Rate_Effect_PP"].sum()
    peak_comp = mc[(mc["Comparison_Label"] == "HIGHEST_VS_PREV_MONTH") & (mc["Dimension"] == "customer_state_clean")]["Composition_Effect_PP"].sum()
    inc_rate = inc_st_rows["Rate_Effect_PP"].sum()
    inc_comp = inc_st_rows["Composition_Effect_PP"].sum()

    p_cur = str(peak_st_rows["Current_Period"].iloc[0])
    p_ref = str(peak_st_rows["Reference_Period"].iloc[0])
    i_cur = str(inc_st_rows["Current_Period"].iloc[0])
    i_ref = str(inc_st_rows["Reference_Period"].iloc[0])

    cat_names = [f"Đỉnh {p_cur}\nvs {p_ref}", f"Tăng MoM lớn nhất\n{i_cur} vs {i_ref}"]
    x_c = np.arange(2)
    axes[0].bar(x_c - 0.18, [peak_rate, inc_rate], width=0.35, color="#c0392b", label="Rate Effect (pp)")
    axes[0].bar(x_c + 0.18, [peak_comp, inc_comp], width=0.35, color="#2980b9", label="Composition Effect (pp)")
    axes[0].axhline(0, color="black", linewidth=0.8)
    axes[0].set_xticks(x_c)
    axes[0].set_xticklabels(cat_names)
    axes[0].set_ylabel("Đóng góp vào biến động (điểm %)")
    axes[0].set_title("Phân rã Kitagawa: Rate Effect vs Composition Effect")
    axes[0].legend()

    axes[1].barh(peak_st_rows["Group"][::-1], peak_st_rows["Total_Contribution_PP"][::-1], color="#922b21")
    axes[1].set_xlabel("Đóng góp tổng (điểm %)")
    axes[1].set_title(f"Top 10 bang đóng góp lớn nhất vào đỉnh {p_cur}")
    _save_fig(
        fig, "artifacts/figures/eda/contribution/peak_month_driver_contribution.png",
        "Nguồn: monthly_group_contribution.csv | Phương pháp: Kitagawa Two-Component Decomposition",
        fig_reg, fig_id="FIG-19", title="Phân rã nguyên nhân biến động tháng đỉnh & đợt tăng lớn nhất", subfolder="contribution",
        population="POP_DELIVERY_KPI", source_table="artifacts/tables/eda/monthly_group_contribution.csv", question_id="Q03;Q10",
    )

    # 12. Sensitivity & Bias: Population comparison
    pb = bias_res["population_bias_comparison"]
    pb_plot = pb[pb["Group_Name"].isin([
        "POP_ALL_ORDERS", "POP_DELIVERED", "POP_DELIVERY_KPI", "POP_HAS_REVIEW", "POP_CANCELED", "POP_BOUNDARY_PERIODS"
    ])].copy()
    fig, ax = plt.subplots(figsize=(11, 5))
    x_p = np.arange(len(pb_plot))
    ax.bar(x_p, pb_plot["Low_Review_Rate"].fillna(0) * 100.0, color="#8e44ad")
    for xi, (_, r) in zip(x_p, pb_plot.iterrows()):
        val = r["Low_Review_Rate"] * 100.0 if pd.notna(r["Low_Review_Rate"]) else 0.0
        ax.text(xi, val + 1.2, f"{val:.1f}%\n(n={int(r['Reviewed_Orders']):,})", ha="center", fontsize=8)
    ax.set_xticks(x_p)
    ax.set_xticklabels(pb_plot["Group_Name"], rotation=15, ha="right", fontsize=8.5)
    ax.set_ylabel("Tỷ lệ đánh giá thấp <=2 sao (%)")
    ax.set_ylim(0, pb_plot["Low_Review_Rate"].max() * 120)
    ax.set_title("So sánh tỷ lệ đánh giá thấp qua các quần thể & đánh giá thiên lệch chọn mẫu (W14)")
    _save_fig(
        fig, "artifacts/figures/eda/sensitivity/population_bias_comparison.png",
        "Nguồn: population_bias_comparison.csv | Phạm vi: So sánh chọn mẫu giữa các quần thể TASK 03",
        fig_reg, fig_id="FIG-20", title="So sánh thiên lệch chọn mẫu giữa các quần thể", subfolder="sensitivity",
        population="POP_ALL_ORDERS vs Subpopulations", source_table="artifacts/tables/eda/population_bias_comparison.csv", question_id="Q17;Q19",
    )

    fig_manifest = pd.DataFrame(fig_reg)
    fig_manifest.to_csv(fig_root / "figure_manifest.csv", index=False, encoding="utf-8")

    # Build Table Manifest across artifacts/tables/eda/
    tbl_dir = resolve_project_path("artifacts/tables/eda")
    tbl_rows = []
    for p in sorted(tbl_dir.glob("*.csv")):
        if p.name == "table_manifest.csv":
            continue
        tmp = pd.read_csv(p)
        tbl_rows.append({
            "Table_Name": p.name,
            "Relative_Path": f"artifacts/tables/eda/{p.name}",
            "Row_Count": int(len(tmp)),
            "Column_Count": int(tmp.shape[1]),
            "Columns": ";".join(tmp.columns.astype(str)),
            "Size_Bytes": int(p.stat().st_size),
            "Status": "GENERATED",
        })
    table_manifest = pd.DataFrame(tbl_rows)
    table_manifest.to_csv(tbl_dir / "table_manifest.csv", index=False, encoding="utf-8")

    return fig_manifest, table_manifest
