"""Feature Schemas, Lineage, Contracts, EXP-02 Protocol, Manifests & 300 DPI Figures (TASK 04.15, 04.17, 04.20)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from src.utils.paths import resolve_project_path


def _file_sha(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_contracts_lineage_and_figures(
    feat_a: pd.DataFrame,
    feat_b: pd.DataFrame,
    eligible_orders: pd.DataFrame,
    funnel_df: pd.DataFrame,
    avail_summary: pd.DataFrame,
    seller_cold_m: pd.DataFrame,
    route_cold_m: pd.DataFrame,
    seller_cov: pd.DataFrame,
    route_cov: pd.DataFrame,
) -> dict[str, Any]:
    """Write JSON schemas, feature lineage, contracts, EXP-02 protocol, processed manifest, and FE figures."""
    meta_dir = resolve_project_path("data/metadata")
    proc_dir = resolve_project_path("data/processed")
    fig_dir = resolve_project_path("artifacts/figures/feature_engineering")
    exp_dir = resolve_project_path("doc/experiments")
    for d in [meta_dir, proc_dir, fig_dir, exp_dir]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Schemas JSON
    for name, fdf in [("feature_set_a_schema.json", feat_a), ("feature_set_b_schema.json", feat_b)]:
        schema = {
            "row_count": int(len(fdf)),
            "column_count": int(fdf.shape[1]),
            "feature_count": int(fdf.shape[1] - 1),
            "grain": "order_id",
            "dtypes": {str(c): str(fdf[c].dtype) for c in fdf.columns},
        }
        (meta_dir / name).write_text(json.dumps(schema, indent=2, ensure_ascii=False), encoding="utf-8")

    # 2. Feature Group Registry & Model Feature Lineage
    a_cols = [c for c in feat_a.columns if c != "order_id"]
    b_only = [c for c in feat_b.columns if c not in feat_a.columns]

    def _infer_group(col: str) -> tuple[str, str, str, str]:
        if col.startswith(("purchase_", "approved_", "approval_time", "is_purchase_weekend")):
            return ("GRP_TIME_T0_T1", "Time Features (T0 & T1)", "AVAILABLE_AT_T1", "NONE")
        if col.startswith(("estimated_", "remaining_promised")):
            return ("GRP_PROMISED_SLA", "Promised Delivery Window", "AVAILABLE_AT_T1", "NONE")
        if col in {"n_items", "n_distinct_products", "n_distinct_sellers", "n_distinct_categories", "is_multi_seller", "is_multi_category"}:
            return ("GRP_COMPLEXITY", "Order Basket Complexity", "SNAPSHOT_AT_T1", "NONE")
        if col in {"total_price", "total_freight", "mean_item_price", "min_item_price", "max_item_price", "primary_item_price", "freight_ratio", "freight_per_item", "value_per_item"}:
            return ("GRP_VALUE_FREIGHT", "Price & Freight Features", "SNAPSHOT_AT_T1", "NONE")
        if "payment" in col or col == "has_voucher":
            return ("GRP_PAYMENT_T1", "Payment Features (T1)", "SNAPSHOT_AT_T1", "NONE")
        if any(k in col for k in ["weight", "volume", "category"]):
            return ("GRP_PRODUCT_PHYS", "Product Physical & Category", "SNAPSHOT_AT_T1", "NONE")
        if any(k in col for k in ["state", "route_pair", "distance", "customer_has_valid", "dispersion"]):
            return ("GRP_GEO_ROUTE", "Geography & Haversine Distance", "STATIC_GEO_AT_T1", "NONE")
        if col in {"freight_per_kg", "weight_per_item", "volume_per_item", "distance_x_weight_kg", "distance_x_freight", "promised_days_per_100km"}:
            return ("GRP_INTERACTIONS", "Domain Interactions", "DERIVED_AT_T1", "NONE")
        if col.startswith(("seller_", "sellers_")):
            win = "30d" if "30d" in col else ("90d" if "90d" in col else "Expanding (< T1)")
            return ("GRP_SELLER_HIST", "Historical Seller Features (PIT)", "HISTORICAL_ASOF_ONLY", win)
        return ("GRP_ROUTE_HIST", "Historical Route Features (PIT)", "HISTORICAL_ASOF_ONLY", "30d/90d/Expanding (< T1)")

    lin_rows = []
    grp_counts: dict[str, dict[str, Any]] = {}
    for col in a_cols + b_only:
        gid, gname, avail, win = _infer_group(col)
        fset = "Feature_Set_A; Feature_Set_B" if col in a_cols else "Feature_Set_B"
        src = "clean_orders (TASK 02)" if col in a_cols else ("historical_events (Seller)" if gid == "GRP_SELLER_HIST" else "historical_events (Route)")
        lin_rows.append(
            {
                "Feature_Name": col,
                "Feature_Group_ID": gid,
                "Feature_Group_Name": gname,
                "Source_Table": src,
                "Source_Columns": col if col in a_cols else "order_approved_at; order_delivered_customer_date; is_late; delivery_delay_days",
                "Formula_Summary": "Direct or stateless T1 derivation" if col in a_cols else f"Strict '< T1' point-in-time aggregate ({win})",
                "Grain": "order_id",
                "Unit": "Hours/Days/Km/BRL/Ratio/Count/Flag",
                "Availability_At_T1": avail,
                "Missing_Policy": "NaN preserved for TASK 05 fit; NA for cold-start rate (no 0% imputation)",
                "Historical_Window": win,
                "Feature_Sets": fset,
                "Status": "APPROVED_CANDIDATE",
            }
        )
        if gid not in grp_counts:
            grp_counts[gid] = {"Feature_Group_ID": gid, "Group_Name": gname, "Feature_Sets": fset, "Count": 0}
        grp_counts[gid]["Count"] += 1

    pd.DataFrame(lin_rows).to_csv(meta_dir / "model_feature_lineage.csv", index=False, encoding="utf-8")
    pd.DataFrame(list(grp_counts.values())).to_csv(meta_dir / "feature_group_registry.csv", index=False, encoding="utf-8")

    # 3. Inference Feature Contract YAML
    inf_contract = {
        "contract_version": "1.0",
        "prediction_cutoff": "T1 (order_approved_at)",
        "supported_feature_sets": ["Feature_Set_A (Base T1)", "Feature_Set_B (Base T1 + PIT Seller/Route History)"],
        "user_provided_raw_inputs": [
            {"field": "order_purchase_timestamp", "type": "datetime", "unit": "ISO timestamp", "required": True},
            {"field": "order_approved_at", "type": "datetime", "unit": "ISO timestamp", "required": True},
            {"field": "order_estimated_delivery_date", "type": "datetime", "unit": "Date", "required": True},
            {"field": "customer_state_clean", "type": "string", "unit": "2-letter BR state", "required": True},
            {"field": "primary_seller_state", "type": "string", "unit": "2-letter BR state", "required": True},
            {"field": "primary_seller_id", "type": "string", "unit": "UUID", "required": False, "note": "Needed only for Feature Set B lookup; cold-start handled if unseen"},
            {"field": "n_items", "type": "int", "unit": "count >= 1", "required": True},
            {"field": "total_price", "type": "float", "unit": "BRL >= 0", "required": True},
            {"field": "total_freight", "type": "float", "unit": "BRL >= 0", "required": True},
            {"field": "total_product_weight_g", "type": "float", "unit": "grams >= 0", "required": False},
            {"field": "total_product_volume_cm3", "type": "float", "unit": "cm3 >= 0", "required": False},
            {"field": "primary_category_english", "type": "string", "unit": "category name", "required": False},
            {"field": "primary_payment_type", "type": "string", "unit": "credit_card/boleto/voucher/debit_card", "required": False},
            {"field": "primary_seller_distance_km", "type": "float", "unit": "km >= 0", "required": False},
        ],
        "system_derived_features": [
            "approval_time_hours", "remaining_promised_delivery_time_at_t1_days",
            "cyclical calendar features (sin/cos)", "freight_ratio", "freight_per_item", "value_per_item",
            "freight_per_kg", "weight_per_item", "volume_per_item", "distance_x_weight_kg",
            "distance_x_freight", "promised_days_per_100km", "is_interstate_route", "route_pair",
        ],
        "historical_lookup_contract": {
            "engine": "src.feature_engineering.point_in_time.compute_single_order_historical_features",
            "rule": "Available_At < query prediction_timestamp AND Order_ID != query order_id",
            "cold_start_behavior": "hist_count=0, hist_late_rate=NaN, cold_start_flag=1",
            "data_freshness_limitation": "Olist dataset ends Oct 2018; prospective live post-2018 inference reflects retrospective Olist patterns or user-supplied demo scenarios, not current seller SLAs.",
        },
        "forbidden_inputs_at_inference": [
            "order_status", "order_delivered_carrier_date", "order_delivered_customer_date",
            "delivery_delay_days", "is_late", "processing_time_hours", "transit_time_hours", "review_score",
        ],
    }
    with open(meta_dir / "inference_feature_contract.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(inf_contract, f, allow_unicode=True, sort_keys=False)

    # 4. Model-Ready Data Contract YAML
    data_contract = {
        "contract_version": "1.0",
        "grain": "order_id",
        "row_count": int(len(feat_a)),
        "feature_set_a_path": "data/processed/feature_set_a.parquet",
        "feature_set_b_path": "data/processed/feature_set_b.parquet",
        "targets_path": "data/processed/model_targets.parquet",
        "eligibility_path": "data/processed/model_eligibility.parquet",
        "preprocessing_status": "UNFITTED_RAW_MODEL_READY_NO_LEAKAGE",
        "next_task_requirements": "TASK 05 must split temporally (70/15/15) FIRST before fitting SimpleImputer, StandardScaler, or Encoders on Train only.",
    }
    with open(meta_dir / "model_ready_data_contract.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(data_contract, f, allow_unicode=True, sort_keys=False)

    # 5. EXP-02 Protocol Markdown (dynamic column counts)
    n_a = len(a_cols)
    n_s = len([c for c in b_only if c.startswith(("seller_", "sellers_"))])
    n_r = len([c for c in b_only if c.startswith("route_")])
    n_b = n_a + n_s + n_r
    exp_md = "\n".join(
        [
            "# GIAO THỨC THÍ NGHIỆM EXP-02-HISTORICAL-FEATURES (`EXP-PROP-02`)",
            "",
            "- **Trạng thái:** `DESIGN_DIRECTION_APPROVED — DETAILED_PROTOCOL_PENDING_STUDENT_CONFIRMATION` (chưa huấn luyện mô hình trong TASK 04).",
            "- **Câu hỏi nghiên cứu:** Việc bổ sung đặc trưng lịch sử Point-in-Time của người bán (`Seller History`) và tuyến vận chuyển (`Route History`) tại thời điểm `T1 = order_approved_at` có cải thiện khả năng dự đoán tín hiệu đánh giá thấp (`review_score <= 2`) so với chỉ dùng thuộc tính tĩnh/thông thường của đơn hàng (`Feature Set A`) hay không?",
            f"- **Nhóm đối chứng (Control Group):** `Feature Set A` (`{n_a}` đặc trưng cơ sở khả dụng tại `T1`).",
            f"- **Nhóm thực nghiệm (Experimental Group):** `Feature Set B` (`{n_b}` đặc trưng = `A` + `{n_s}` đặc trưng lịch sử Seller + `{n_r}` đặc trưng lịch sử Route).",
            "- **Giả thuyết đề xuất:**",
            "  - `H0`: `PR-AUC(Feature Set B) <= PR-AUC(Feature Set A)` hoặc khác biệt không có ý nghĩa thực tế/thống kê.",
            "  - `H1`: `PR-AUC(Feature Set B) > PR-AUC(Feature Set A)` (kèm kiểm tra Recall+, F1+ và Brier Score).",
            "- **Biến kiểm soát bắt buộc (Fair Comparison Protocol):**",
            f"  - Cùng chính xác `{len(feat_a):,}` `order_id`, cùng `target_low_review`, cùng `T1`, cùng bộ chia Temporal `70/15/15` (`shuffle=False`, `seed=42`), cùng Time-aware CV, cùng thuật toán & giao thức tuning, giữ nguyên toàn bộ đơn cold-start ở cả A và B.",
            "- **Kế hoạch Ablation cho TASK 09:**",
            f"  - `A`: Base Features (`{n_a}` cols)",
            f"  - `B1`: Base + Seller History (`{n_a + n_s}` cols)",
            f"  - `B2`: Base + Route History (`{n_a + n_r}` cols)",
            f"  - `B3`: Base + Seller + Route History (`{n_b}` cols)",
            "- **Mục chờ sinh viên xác nhận trước TASK 05–09:** ngưỡng cải thiện có ý nghĩa thực tế tối thiểu (`delta PR-AUC`), phương pháp ước lượng khoảng tin cậy (ví dụ bootstrap trên Validation/Test), và danh sách phân khúc cold-start ưu tiên đánh giá.",
        ]
    )
    (exp_dir / "EXP_02_HISTORICAL_FEATURES_PROTOCOL.md").write_text(exp_md, encoding="utf-8")

    # 6. Processed Data Manifest
    proc_files = sorted(proc_dir.glob("*.parquet"))
    pm_rows = []
    for pf in proc_files:
        tmp = pd.read_parquet(pf)
        pm_rows.append(
            {
                "File_Name": pf.name,
                "Relative_Path": f"data/processed/{pf.name}",
                "Row_Count": int(len(tmp)),
                "Column_Count": int(tmp.shape[1]),
                "Size_Bytes": int(pf.stat().st_size),
                "SHA256": _file_sha(pf),
            }
        )
    pd.DataFrame(pm_rows).to_csv(meta_dir / "processed_data_manifest.csv", index=False, encoding="utf-8")

    # 7. Generate 300 DPI Vietnamese Feature Engineering Figures
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.spines.top": False, "axes.spines.right": False})

    # Fig 1: Model Population Funnel & Target Distribution
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    axes[0].barh(funnel_df["Funnel_Step"], funnel_df["Retained_Orders"], color="#1f4e79")
    axes[0].invert_yaxis()
    for i, r in funnel_df.iterrows():
        axes[0].text(r["Retained_Orders"] + 800, i, f"{int(r['Retained_Orders']):,}", va="center", fontsize=8)
    axes[0].set_xlim(0, funnel_df["Retained_Orders"].max() * 1.18)
    axes[0].set_xlabel("Số đơn hàng giữ lại")
    axes[0].set_title("Phễu lọc quần thể mô hình tại T1 (99,441 → 94,472)")

    pos_n = int((eligible_orders["review_score"] <= 2).sum())
    neg_n = len(eligible_orders) - pos_n
    bars = axes[1].bar(["Target = 0 (Review 3–5)", "Target = 1 (Review 1–2)"], [neg_n, pos_n], color=["#27ae60", "#c0392b"])
    for b, cnt in zip(bars, [neg_n, pos_n]):
        axes[1].text(b.get_x() + b.get_width() / 2, cnt + 1200, f"{cnt:,}\n({cnt/len(eligible_orders):.2%})", ha="center", fontweight="bold")
    axes[1].set_ylim(0, max(neg_n, pos_n) * 1.18)
    axes[1].set_ylabel("Số đơn hàng")
    axes[1].set_title("Phân bố Target đại diện trên quần thể mô hình")
    fig.suptitle("Quần thể mô hình tại Prediction Cutoff T1 (order_approved_at)", fontweight="bold")
    fig.tight_layout()
    fig.savefig(fig_dir / "model_population_funnel_and_target.png", dpi=300)
    plt.close(fig)

    # Fig 2: Target positive rate over time & Label delay distribution
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    m_tgt = eligible_orders.groupby("purchase_year_month").agg(n=("order_id", "size"), pos_rate=("review_score", lambda s: (s <= 2).mean())).reset_index()
    m_tgt = m_tgt[m_tgt["n"] >= 100]
    axes[0].plot(np.arange(len(m_tgt)), m_tgt["pos_rate"] * 100.0, marker="o", color="#c0392b")
    axes[0].set_xticks(np.arange(len(m_tgt)))
    axes[0].set_xticklabels(m_tgt["purchase_year_month"], rotation=45, ha="right", fontsize=8)
    axes[0].set_ylabel("Tỷ lệ target_low_review = 1 (%)")
    axes[0].set_title("Diễn biến tỷ lệ Target dương qua các tháng (n>=100)")

    t1_lbl = ((eligible_orders["selected_review_answer_timestamp"] - eligible_orders["order_approved_at"]).dt.total_seconds() / 86400.0).clip(0, 60)
    axes[1].hist(t1_lbl, bins=40, color="#2980b9", edgecolor="white")
    axes[1].axvline(t1_lbl.median(), color="black", linestyle="--", label=f"Median={t1_lbl.median():.1f} ngày")
    axes[1].set_xlabel("Số ngày từ T1 đến label_available_at (cắt 60 ngày)")
    axes[1].set_ylabel("Số đơn hàng")
    axes[1].set_title("Độ trễ khả dụng nhãn sau Prediction Cutoff T1")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "target_monthly_and_label_delay.png", dpi=300)
    plt.close(fig)

    # Fig 3: Feature Availability Summary (126 columns) & Historical Coverage/Cold-start
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5))
    axes[0].barh(avail_summary["Final_Status"], avail_summary["Column_Count"], color="#2c3e50")
    axes[0].invert_yaxis()
    for i, v in enumerate(avail_summary["Column_Count"]):
        axes[0].text(v + 0.5, i, str(int(v)), va="center", fontsize=8.5)
    axes[0].set_xlim(0, avail_summary["Column_Count"].max() * 1.15)
    axes[0].set_title("Phân loại 126 cột clean_orders theo tính khả dụng tại T1 (W20)")
    axes[0].set_xlabel("Số lượng cột")

    sc = seller_cold_m[seller_cold_m["Order_Count"] >= 50]
    rc = route_cold_m[route_cold_m["Order_Count"] >= 50]
    axes[1].plot(np.arange(len(sc)), sc["Seller_Cold_Start_Rate"] * 100.0, marker="o", label="Seller Cold-Start (%)", color="#d35400")
    axes[1].plot(np.arange(len(rc)), rc["Route_Cold_Start_Rate"] * 100.0, marker="s", label="Route Cold-Start (%)", color="#16a085")
    axes[1].set_xticks(np.arange(len(sc)))
    axes[1].set_xticklabels(sc["purchase_year_month"], rotation=45, ha="right", fontsize=8)
    axes[1].set_ylabel("Tỷ lệ Cold-Start (%)")
    axes[1].set_title("Tỷ lệ đơn Cold-Start lịch sử theo tháng (Point-in-Time < T1)")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "feature_availability_and_cold_start.png", dpi=300)
    plt.close(fig)

    # Fig 4: Set A vs B count & Prediction/Event Timeline Schematic
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))
    bars = axes[0].bar(["Feature Set A\n(Base T1)", "Feature Set B\n(Base + PIT History)"], [feat_a.shape[1] - 1, feat_b.shape[1] - 1], color=["#2980b9", "#8e44ad"])
    for b, val in zip(bars, [feat_a.shape[1] - 1, feat_b.shape[1] - 1]):
        axes[0].text(b.get_x() + b.get_width() / 2, val + 2, f"{val} features", ha="center", fontweight="bold")
    axes[0].set_ylim(0, feat_b.shape[1] * 1.15)
    axes[0].set_ylabel("Số lượng đặc trưng")
    axes[0].set_title("Quy mô bộ đặc trưng thí nghiệm EXP-PROP-02")

    stages = ["T0: Purchase\n(Đặt hàng)", "T1: Approved\n(CUTOFF DỰ ĐOÁN)", "T2: Carrier\n(Bàn giao - Cấm)", "T3: Delivered\n(Giao - Hậu kiểm)", "T4: Review Ans\n(LABEL AVAILABLE)"]
    xpos = [0, 1.5, 3.0, 4.5, 6.0]
    axes[1].plot(xpos, [0, 0, 0, 0, 0], color="#34495e", linewidth=2)
    clrs = ["#27ae60", "#c0392b", "#7f8c8d", "#7f8c8d", "#2980b9"]
    axes[1].scatter(xpos, [0]*5, s=160, c=clrs, zorder=5)
    for xp, stg in zip(xpos, stages):
        axes[1].text(xp, 0.12, stg, ha="center", va="bottom", fontsize=8, fontweight="bold")
    axes[1].annotate("Lịch sử Point-in-Time (< T1)\nFeature Set A & B hợp lệ", xy=(0.75, -0.05), xytext=(0.75, -0.35), ha="center", fontsize=8, color="#1f4e79", arrowprops={"arrowstyle": "->"})
    axes[1].annotate("Vùng CẤM rò rỉ (> T1)", xy=(3.75, -0.05), xytext=(3.75, -0.35), ha="center", fontsize=8, color="#c0392b", arrowprops={"arrowstyle": "->"})
    axes[1].set_ylim(-0.6, 0.6)
    axes[1].axis("off")
    axes[1].set_title("Sơ đồ phương pháp dòng thời gian dự đoán tại T1")
    fig.tight_layout()
    fig.savefig(fig_dir / "feature_sets_and_timeline_schematic.png", dpi=300)
    plt.close(fig)

    return {"processed_files": len(pm_rows), "figures_generated": 4}
