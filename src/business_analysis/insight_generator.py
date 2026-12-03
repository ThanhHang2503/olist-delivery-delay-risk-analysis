"""Dynamic evidence-based Business Insight Registry, Q01-Q28 mapping, Dashboard Contract, and Feature Candidate Notes."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import yaml

from src.business_analysis.contribution_analysis import (
    analyze_period_drivers,
    compare_periods,
    generate_evidence_based_summary,
)
from src.business_analysis.kpi import compute_kpis
from src.utils.paths import resolve_project_path


INSIGHT_COLUMNS = [
    "Insight_ID",
    "Question_ID",
    "Data_Scope",
    "Population",
    "Finding",
    "Evidence_Metrics",
    "Denominator",
    "Reference_Group_Or_Period",
    "Difference_Or_Magnitude",
    "Analysis_Method",
    "Statistical_Test",
    "Effect_Size",
    "Evidence_Figure",
    "Evidence_Table",
    "Explanation",
    "Business_Significance",
    "Limitations",
    "Recommended_Action",
    "Confidence_Level",
    "Next_Research_Question",
]


def _fmt_p(val: float) -> str:
    if pd.isna(val):
        return "NA"
    if val < 1e-16:
        return "< 1e-16"
    return f"{val:.3e}"


def generate_business_insights_and_metadata(
    df: pd.DataFrame,
    temporal_res: dict[str, pd.DataFrame],
    contrib_res: dict[str, Any],
    geo_res: dict[str, pd.DataFrame],
    prod_res: dict[str, pd.DataFrame],
    seller_res: dict[str, pd.DataFrame],
    cust_res: dict[str, pd.DataFrame],
    stat_res: dict[str, pd.DataFrame],
    bias_res: dict[str, pd.DataFrame],
    eda_res: dict[str, pd.DataFrame],
) -> dict[str, Any]:
    """Build business insights, recommended actions, Q01-Q28 matrix, contract, and feature candidates from live results."""
    bi_dir = resolve_project_path("artifacts/business_insights")
    bi_dir.mkdir(parents=True, exist_ok=True)
    meta_dir = resolve_project_path("data/metadata")
    meta_dir.mkdir(parents=True, exist_ok=True)

    overall = compute_kpis(df)
    stable_df = df[df["is_stable_analysis_period"]]
    stable_k = compute_kpis(stable_df)

    monthly = temporal_res["monthly_kpis"]
    stable_m = monthly[monthly["Stable_Period_Flag"] & (~monthly["Low_Sample_Flag"])].copy()
    peak_m = stable_m.loc[stable_m["Late_Rate"].idxmax()]
    low_m = stable_m.loc[stable_m["Late_Rate"].idxmin()]
    bf_m = stable_m[stable_m["Year_Month"] == "2017-11"].iloc[0]

    peak_ym = str(peak_m["Year_Month"])
    low_ym = str(low_m["Year_Month"])
    peak_pos = list(stable_m["Year_Month"]).index(peak_ym)
    prev_peak_ym = str(list(stable_m["Year_Month"])[max(0, peak_pos - 1)])
    next_peak_ym = str(list(stable_m["Year_Month"])[min(len(stable_m) - 1, peak_pos + 1)])

    comp_peak = compare_periods(df, prev_peak_ym, peak_ym)
    drivers_peak = analyze_period_drivers(df, prev_peak_ym, peak_ym, ["customer_state_clean", "primary_seller_state", "primary_category_english", "distance_group"])
    summary_peak = generate_evidence_based_summary(df, prev_peak_ym, peak_ym, "customer_state_clean")
    rec_peak_st = [r for r in drivers_peak["reconciliations"] if r["Dimension"] == "customer_state_clean"][0]

    comp_bf = compare_periods(df, "2017-10", "2017-11")
    drivers_bf = analyze_period_drivers(df, "2017-10", "2017-11", ["customer_state_clean"])
    rec_bf_st = drivers_bf["reconciliations"][0]

    comp_rec = compare_periods(df, peak_ym, next_peak_ym)

    tests_df = stat_res["statistical_test_results"].set_index("Hypothesis_ID")
    eff_df = stat_res["effect_size_summary"].set_index("Hypothesis_ID")
    cont_df = stat_res["contingency_tables"]

    sev_df = cust_res["delay_severity_vs_low_review"].set_index("Group")
    sev_mild = sev_df.loc["Trễ nhẹ (1–3 ngày)"]
    sev_severe = sev_df.loc["Trễ nghiêm trọng (> 14 ngày)"]
    sev_early = sev_df.loc["Sớm (> 7 ngày)"]

    route_all = geo_res["delivery_route"]
    route_df = route_all[route_all["Route_Level"] == "Intra_vs_Inter"].set_index("Group")
    intra_r = route_df.loc["Nội bang (Intra-state)"]
    inter_r = route_df.loc["Liên bang (Inter-state)"]

    geo_st = geo_res["customer_state"]
    geo_st_rel = geo_st[~geo_st["Low_Sample_Flag"]].sort_values("Rate", ascending=False)
    top_state_late = geo_st_rel.iloc[0]
    sp_state = geo_st[geo_st["Group"] == "SP"].iloc[0]

    cat_df = prod_res["primary_category"]
    cat_rel = cat_df[~cat_df["Low_Sample_Flag"]].sort_values("Rate", ascending=False)
    top_cat_late = cat_rel.iloc[0]

    seller_rank = seller_res["seller_performance"]
    seller_n30 = seller_rank[~seller_rank["Low_Sample_Flag"]]
    seller_high_risk = seller_n30.sort_values("Rate", ascending=False).iloc[0]

    cx_seg = cust_res["customer_experience_segments"]
    ms_seg = cx_seg[cx_seg["Dimension"] == "Seller_Structure_Group"].set_index("Group")

    rev_bias = bias_res["review_availability_bias"].set_index("Group_Name")
    rev_conf = bias_res["review_conflict_sensitivity"].set_index("Scenario")
    tr_sum = eda_res["transit_time_summary"]
    tr_late_med = tr_sum.loc[(tr_sum["Dimension"] == "Transit_Hours_By_Late") & (tr_sum["Group"] == "Giao trễ (is_late=1)"), "Median_P50"].iloc[0]
    tr_ok_med = tr_sum.loc[(tr_sum["Dimension"] == "Transit_Hours_By_Late") & (tr_sum["Group"] == "Không trễ (is_late=0)"), "Median_P50"].iloc[0]
    pr_sum = eda_res["processing_time_summary"]
    pr_late_med = pr_sum.loc[(pr_sum["Dimension"] == "By_Late_Flag (KPI)") & (pr_sum["Group"] == "Giao trễ (is_late=1)"), "Median_P50"].iloc[0]
    pr_ok_med = pr_sum.loc[(pr_sum["Dimension"] == "By_Late_Flag (KPI)") & (pr_sum["Group"] == "Không trễ (is_late=0)"), "Median_P50"].iloc[0]

    h01_late_tot = int(cont_df.loc[(cont_df["Hypothesis_ID"] == "H01") & (cont_df["Row_Group"] == "Giao trễ (is_late=1)"), "Total_Count"].iloc[0])
    h01_ok_tot = int(cont_df.loc[(cont_df["Hypothesis_ID"] == "H01") & (cont_df["Row_Group"] == "Không trễ (is_late=0)"), "Total_Count"].iloc[0])

    insights = [
        {
            "Insight_ID": "INS-01",
            "Question_ID": "Q17",
            "Data_Scope": "All reviewed delivery-KPI orders (2016-09..2018-08)",
            "Population": "POP_DELIVERY_REVIEW",
            "Finding": "[Statistical Insight] Đơn giao trễ có tỷ lệ đánh giá thấp (<=2 sao) cao gấp nhiều lần so với đơn giao không trễ.",
            "Evidence_Metrics": f"Late low_review={overall['low_review_rate_late']:.2%}; Not-late low_review={overall['low_review_rate_not_late']:.2%}",
            "Denominator": f"n={int(tests_df.loc['H01', 'Sample_Size_n']):,} (Late={h01_late_tot:,}, Not-late={h01_ok_tot:,})",
            "Reference_Group_Or_Period": "Không trễ (is_late=0)",
            "Difference_Or_Magnitude": f"+{eff_df.loc['H01', 'Risk_Diff_pp']:.2f} pp (RR={eff_df.loc['H01', 'Risk_Ratio']:.2f}x, OR={eff_df.loc['H01', 'Odds_Ratio']:.2f})",
            "Analysis_Method": "2x2 Contingency Analysis + 1-order/customer cluster sensitivity",
            "Statistical_Test": f"Chi2={tests_df.loc['H01', 'Statistic_Value']:.1f}, Holm_p={_fmt_p(tests_df.loc['H01', 'Adjusted_p_Value_Holm'])}",
            "Effect_Size": f"RD={eff_df.loc['H01', 'Risk_Diff_pp']:.2f} pp; Cramers_V={eff_df.loc['H01', 'Cramers_V_or_Cliffs_Delta']:.4f}",
            "Evidence_Figure": "artifacts/figures/eda/customer_experience/delay_vs_low_review.png",
            "Evidence_Table": "artifacts/tables/eda/delay_vs_review.csv",
            "Explanation": "Trễ hẹn phá vỡ kỳ vọng thời gian giao hàng đã công bố khi đặt mua, dẫn đến phản hồi tiêu cực tập trung mạnh ở nhóm 1–2 sao.",
            "Business_Significance": "Giảm tỷ lệ giao trễ là đòn bẩy quan trọng nhất quan sát được để hạ tỷ lệ trải nghiệm tiêu cực (proxy rủi ro hoàn trả).",
            "Limitations": "review_score <= 2 chỉ là tín hiệu không hài lòng đại diện, không phải hoàn trả vật lý thực tế; 768 đơn thiếu review được tách riêng.",
            "Recommended_Action": "Ưu tiên cảnh báo sớm và chăm sóc chủ động cho nhóm đơn có nguy cơ trễ trước khi chạm hạn giao dự kiến.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Xây dựng mô hình dự đoán rủi ro đánh giá thấp tại thời điểm trước bàn giao vận chuyển (TASK 04+).",
        },
        {
            "Insight_ID": "INS-02",
            "Question_ID": "Q18",
            "Data_Scope": "All reviewed delivery-KPI orders",
            "Population": "POP_DELIVERY_REVIEW",
            "Finding": "[Diagnostic Insight] Tỷ lệ đánh giá thấp tăng đơn điệu rất mạnh theo mức độ trễ (escalation curve), leo thang rõ rệt khi trễ từ 4–7 ngày trở lên.",
            "Evidence_Metrics": f"Sớm (>7d)={sev_early['Rate']:.2%}; Trễ nhẹ (1-3d)={sev_mild['Rate']:.2%}; Trễ >14d={sev_severe['Rate']:.2%}",
            "Denominator": f"n={int(tests_df.loc['H03', 'Sample_Size_n']):,} across 7 severity buckets",
            "Reference_Group_Or_Period": "Sớm (> 7 ngày) và Trễ nhẹ (1-3 ngày)",
            "Difference_Or_Magnitude": f"Trễ >14d vs Sớm >7d: +{(sev_severe['Rate'] - sev_early['Rate'])*100:.2f} pp; >=8d vs 1-3d RD={eff_df.loc['H03', 'Risk_Diff_pp']:.2f} pp",
            "Analysis_Method": "7-group Severity Curve + Spearman + Chi2",
            "Statistical_Test": f"H02 Spearman rho={tests_df.loc['H02', 'Statistic_Value']:.4f}, H03 Chi2={tests_df.loc['H03', 'Statistic_Value']:.1f}, Holm_p={_fmt_p(tests_df.loc['H03', 'Adjusted_p_Value_Holm'])}",
            "Effect_Size": f"Cramers_V={eff_df.loc['H03', 'Cramers_V_or_Cliffs_Delta']:.4f}; H02 Cliffs_delta={eff_df.loc['H02', 'Cramers_V_or_Cliffs_Delta']:.4f}",
            "Evidence_Figure": "artifacts/figures/eda/customer_experience/delay_severity_curve.png",
            "Evidence_Table": "artifacts/tables/eda/delay_severity_vs_low_review.csv",
            "Explanation": "Trễ nhẹ 1–3 ngày đã làm tỷ lệ đánh giá thấp nhảy vọt so với giao đúng ngày, và kéo dài >=8 ngày đẩy mức bất mãn lên rất cao.",
            "Business_Significance": "Can thiệp CSKH ngay tại mốc vừa quá hạn 1 ngày và xử lý vận tải khẩn ở mốc >=4 ngày có giá trị thực tế lớn.",
            "Limitations": "Quan hệ quan sát không chứng minh nhân quả đơn biến; có thể cộng hưởng với lỗi sản phẩm.",
            "Recommended_Action": "Thiết lập quy trình thông báo/xin lỗi chủ động khi đơn vừa quá hạn 1 ngày và escalation vận tải ở mốc >=4 ngày.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Định lượng ngưỡng ngày trễ tối ưu để kích hoạt biện pháp hỗ trợ CSKH.",
        },
        {
            "Insight_ID": "INS-03",
            "Question_ID": "Q01;Q02;Q06",
            "Data_Scope": "Stable window 2017-01..2018-08 (20 full months) + Boundary audit",
            "Population": "POP_STABLE_WINDOW / POP_DELIVERY_KPI",
            "Finding": f"[Descriptive Insight] Tỷ lệ giao trễ biến động mạnh qua từng tháng trong 2017-01..2018-08, đạt đỉnh cao nhất tại {peak_ym} và thấp nhất tại {low_ym}.",
            "Evidence_Metrics": f"Peak {peak_ym}: {peak_m['Late_Rate']:.2%} ({int(peak_m['Late_Orders'])}/{int(peak_m['Eligible_Delivery_KPI_Orders'])}); Low {low_ym}: {low_m['Late_Rate']:.2%} ({int(low_m['Late_Orders'])}/{int(low_m['Eligible_Delivery_KPI_Orders'])}); Black Friday 2017-11: {bf_m['Late_Rate']:.2%}",
            "Denominator": f"Stable KPI n={stable_k['eligible_delivery_kpi_orders']:,} (Overall KPI n={overall['eligible_delivery_kpi_orders']:,})",
            "Reference_Group_Or_Period": f"Baseline 2017-01..2018-08 ({stable_k['late_rate']:.2%})",
            "Difference_Or_Magnitude": f"Biên độ đỉnh-đáy = +{(peak_m['Late_Rate'] - low_m['Late_Rate'])*100:.2f} pp",
            "Analysis_Method": "26-month calendar grid + MoM comparison + DEC-012 low-sample check",
            "Statistical_Test": f"H07 Monthly heterogeneity: {tests_df.loc['H07', 'Secondary_Effect_Summary'].split('; ')[-1]}",
            "Effect_Size": f"Biên độ tháng {(peak_m['Late_Rate'] - low_m['Late_Rate'])*100:.2f} pp giữa đỉnh và đáy",
            "Evidence_Figure": "artifacts/figures/eda/temporal/monthly_late_rate_trend.png",
            "Evidence_Table": "artifacts/tables/eda/monthly_kpis.csv",
            "Explanation": "Hai đợt tăng đột biến chính rơi vào 2017-11 (sản lượng đơn tăng mạnh mùa Black Friday) và 2018-02..03 (tỷ lệ trễ tăng rộng ở nhiều bang).",
            "Business_Significance": "Cho thấy hiệu suất giao hàng không đứng yên theo thời gian; mô hình dự báo bắt buộc phải dùng Temporal Split và kiểm tra drift.",
            "Limitations": "Chưa đủ 2 năm trọn vẹn để khẳng định tính mùa vụ lặp lại; thiếu biến ngoại sinh (đình công/thời tiết).",
            "Recommended_Action": "Theo dõi cảnh báo MoM hàng tháng và kiểm tra drift theo từng cohort trong TASK 04–05.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Kiểm tra phân phối drift giữa tập train quá khứ và giai đoạn 2018-03..2018-08.",
        },
        {
            "Insight_ID": "INS-04",
            "Question_ID": "Q03;Q10",
            "Data_Scope": "Monthly Period-over-Period comparison (Kitagawa Decomposition)",
            "Population": "POP_DELIVERY_KPI",
            "Finding": f"[Diagnostic Insight] Khi phân rã biến động tăng vọt ở tháng đỉnh {peak_ym} so với {prev_peak_ym} và 2017-11 so với 2017-10, phần lớn mức tăng đến từ Rate Effect (tỷ lệ trễ nội nhóm tăng) hơn là Composition Effect.",
            "Evidence_Metrics": f"{peak_ym} vs {prev_peak_ym}: delta={comp_peak['Rate_Change_PP']:+.2f} pp (Rate={rec_peak_st['Sum_Rate_PP']:+.2f} pp vs Comp={rec_peak_st['Sum_Composition_PP']:+.2f} pp); 2017-11 vs 2017-10: delta={comp_bf['Rate_Change_PP']:+.2f} pp (Rate={rec_bf_st['Sum_Rate_PP']:+.2f} pp)",
            "Denominator": f"{peak_ym} n={comp_peak['Current_Eligible_Orders']:,} vs {prev_peak_ym} n={comp_peak['Reference_Eligible_Orders']:,}",
            "Reference_Group_Or_Period": f"{prev_peak_ym} & 2017-10",
            "Difference_Or_Magnitude": f"Delta {peak_ym}={comp_peak['Rate_Change_PP']:+.2f} pp; Recovery {next_peak_ym} vs {peak_ym}={comp_rec['Rate_Change_PP']:+.2f} pp",
            "Analysis_Method": "Kitagawa Two-Component Decomposition (Rate Effect + Composition Effect)",
            "Statistical_Test": "Exact mathematical identity (Reconciliation_Diff_PP < 1e-6)",
            "Effect_Size": f"Reconciliation error = {rec_peak_st['Reconciliation_Diff_PP']:.2e} pp",
            "Evidence_Figure": "artifacts/figures/eda/contribution/peak_month_driver_contribution.png",
            "Evidence_Table": "artifacts/tables/eda/monthly_group_contribution.csv",
            "Explanation": summary_peak,
            "Business_Significance": "Giúp Dashboard trả lời Q03 định lượng cho bất kỳ tháng nào người dùng chọn, tránh quy kết sai cho cơ cấu địa lý khi thực chất tỷ lệ nội tuyến xấu đi.",
            "Limitations": "Kitagawa phân rã biến động thống kê trên các nhóm quan sát được, không tự kết luận nguyên nhân ngoại sinh (đình công/thời tiết).",
            "Recommended_Action": "Tích hợp hàm `decompose_rate_change` động vào Trang 03 Dashboard để người dùng chọn cặp tháng bất kỳ.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Kết hợp phân rã đa chiều theo bang, tuyến và danh mục trên giao diện Dashboard.",
        },
        {
            "Insight_ID": "INS-05",
            "Question_ID": "Q07;Q08;Q09;Q11",
            "Data_Scope": "Delivery-KPI orders with state, route, and geo metadata",
            "Population": "POP_DELIVERY_KPI",
            "Finding": "[Operational Insight] Đơn liên bang (Inter-state) và khoảng cách xa có tỷ lệ giao trễ cao hơn rõ rệt so với nội bang (Intra-state); các tuyến xuất phát tới RJ, MG, BA và vùng ngoài SP cần ưu tiên vận hành.",
            "Evidence_Metrics": f"Inter-state={inter_r['Rate']:.2%} (n={int(inter_r['Denominator']):,}) vs Intra-state={intra_r['Rate']:.2%} (n={int(intra_r['Denominator']):,}); SP={sp_state['Rate']:.2%} vs Top high-vol state {top_state_late['Group']}={top_state_late['Rate']:.2%}",
            "Denominator": f"Route n={int(inter_r['Denominator'] + intra_r['Denominator']):,}; H04 valid geo n={int(tests_df.loc['H04', 'Sample_Size_n']):,}",
            "Reference_Group_Or_Period": "Nội bang (Intra-state) & Bang SP",
            "Difference_Or_Magnitude": f"Inter vs Intra: +{eff_df.loc['H04', 'Risk_Diff_pp']:.2f} pp (RR={eff_df.loc['H04', 'Risk_Ratio']:.2f}x); Non-SP vs SP: +{eff_df.loc['H07', 'Risk_Diff_pp']:.2f} pp",
            "Analysis_Method": "State & Exact (state, city) Aggregation (DEC-013) + Haversine Sensitivity (W10)",
            "Statistical_Test": f"H04 Mann-Whitney U={tests_df.loc['H04', 'Statistic_Value']:.0f}, Holm_p={_fmt_p(tests_df.loc['H04', 'Adjusted_p_Value_Holm'])}; H07 Chi2 p={_fmt_p(tests_df.loc['H07', 'Adjusted_p_Value_Holm'])}",
            "Effect_Size": f"Distance Cliffs_delta={eff_df.loc['H04', 'Cramers_V_or_Cliffs_Delta']:.4f}; State Cramers_V={eff_df.loc['H07', 'Cramers_V_or_Cliffs_Delta']:.4f}",
            "Evidence_Figure": "artifacts/figures/eda/geographic/state_late_rate_vs_volume.png",
            "Evidence_Table": "artifacts/tables/eda/customer_state_analysis.csv",
            "Explanation": "Người bán tập trung lớn tại SP/Đông Nam, nên đơn giao liên bang đi các bang xa kéo dài chặng vận chuyển chính.",
            "Business_Significance": "Tập trung cải thiện SLA dự kiến và đối tác giao nhận ở các bang có sản lượng lớn & số đơn trễ tuyệt đối cao.",
            "Limitations": "Haversine từ centroid ZIP chỉ là ước lượng đường chim bay; kết luận giữ vững khi loại 215 ZIP high-dispersion (W10).",
            "Recommended_Action": "Ưu tiên kiểm tra tuyến SP->RJ, SP->MG, SP->BA và cân chỉnh thời gian cam kết thực tế.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Đưa khoảng cách Haversine và đặc trưng tuyến liên bang vào tập candidate features TASK 04.",
        },
        {
            "Insight_ID": "INS-06",
            "Question_ID": "Q05;Q09",
            "Data_Scope": "Processing & Transit KPI eligible orders",
            "Population": "POP_PROCESSING_KPI / POP_TRANSIT_KPI",
            "Finding": "[Diagnostic Insight] Thời gian vận chuyển (transit_time_hours) và thời gian xử lý (processing_time_hours) ở đơn trễ đều lớn hơn đáng kể đơn không trễ, với chênh lệch lớn nhất ở khâu vận chuyển.",
            "Evidence_Metrics": f"Median Transit: Late={tr_late_med:.1f}h ({tr_late_med/24:.1f}d) vs Not-Late={tr_ok_med:.1f}h ({tr_ok_med/24:.1f}d); Median Processing: Late={pr_late_med:.1f}h vs Not-Late={pr_ok_med:.1f}h",
            "Denominator": f"Transit KPI n={int(tr_sum.loc[tr_sum['Dimension']=='Transit_Hours_Overall','Count'].iloc[0]):,}; Processing KPI n={int(pr_sum.loc[pr_sum['Dimension']=='Overall','Count'].iloc[0]):,}",
            "Reference_Group_Or_Period": "Đơn giao không trễ (is_late=0)",
            "Difference_Or_Magnitude": f"Transit median chênh +{tr_late_med - tr_ok_med:.1f}h (~{(tr_late_med - tr_ok_med)/24:.1f} ngày); Processing chênh +{pr_late_med - pr_ok_med:.1f}h",
            "Analysis_Method": "Stage-by-stage Logistics Breakdown",
            "Statistical_Test": "Quantile & Non-parametric comparison",
            "Effect_Size": f"Transit median gấp {tr_late_med/tr_ok_med:.2f}x",
            "Evidence_Figure": "artifacts/figures/eda/delivery/processing_vs_transit_time.png",
            "Evidence_Table": "artifacts/tables/eda/transit_time_summary.csv",
            "Explanation": "Khâu vận chuyển sau bàn giao chiếm phần lớn thời lượng trễ, nhưng seller bàn giao chậm cũng làm hẹp quỹ thời gian dự phòng.",
            "Business_Significance": "Cảnh báo Leakage: `transit_time_hours` và `processing_time_hours` là thông tin hậu kiểm, KHÔNG được dùng cho mô hình dự đoán tại thời điểm đặt hàng (T0).",
            "Limitations": "Không có dữ liệu chi tiết từng chặng trung chuyển nội bộ của hãng vận tải.",
            "Recommended_Action": "Khóa ranh giới thời điểm dự báo (prediction cutoff) chặt chẽ tại TASK 04 để loại bỏ các biến post-order.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "So sánh hiệu năng mô hình theo từng cutoff (đặt hàng vs duyệt thanh toán) ở TASK 04.",
        },
        {
            "Insight_ID": "INS-07",
            "Question_ID": "Q12;Q13;Q14;Q15",
            "Data_Scope": "Delivery-KPI orders with item/product metadata",
            "Population": "POP_DELIVERY_KPI / POP_COMPLETE_WEIGHT_KPI",
            "Finding": "[Operational Insight] Danh mục, trọng lượng lớn và đơn nhiều mặt hàng/multi-seller có liên hệ nhẹ–trung bình với giao trễ; phí vận chuyển cao đi kèm quãng đường xa và hàng nặng hơn là giao nhanh.",
            "Evidence_Metrics": f"Top reliable category={top_cat_late['Group']} ({top_cat_late['Rate']:.2%}, n={int(top_cat_late['Denominator']):,}); Multi-seller late={eff_df.loc['H05','Group1_Rate_or_Median']:.2%} vs Single={eff_df.loc['H05','Group2_Rate_or_Median']:.2%}",
            "Denominator": f"H05 n={int(tests_df.loc['H05', 'Sample_Size_n']):,}; H06 complete weight n={int(tests_df.loc['H06', 'Sample_Size_n']):,}",
            "Reference_Group_Or_Period": "Single-seller & light/local orders",
            "Difference_Or_Magnitude": f"Multi-seller RD={eff_df.loc['H05', 'Risk_Diff_pp']:+.2f} pp; Weight Cliffs_delta={eff_df.loc['H06', 'Cramers_V_or_Cliffs_Delta']:.4f}",
            "Analysis_Method": "Primary vs Bridge Category (W12) + Mann-Whitney U + 100% weight check",
            "Statistical_Test": f"H05 Holm_p={_fmt_p(tests_df.loc['H05', 'Adjusted_p_Value_Holm'])}; H06 Holm_p={_fmt_p(tests_df.loc['H06', 'Adjusted_p_Value_Holm'])}",
            "Effect_Size": f"H05 Cramers_V={eff_df.loc['H05', 'Cramers_V_or_Cliffs_Delta']:.4f}; H06 Cliffs_delta={eff_df.loc['H06', 'Cramers_V_or_Cliffs_Delta']:.4f}",
            "Evidence_Figure": "artifacts/figures/eda/product/top_categories_late_rate.png",
            "Evidence_Table": "artifacts/tables/eda/primary_category_analysis.csv",
            "Explanation": "Cước phí vận chuyển phản ánh quãng đường và khối lượng, không đại diện cho gói giao hỏa tốc.",
            "Business_Significance": "Cảnh báo mô hình và nghiệp vụ không diễn giải nhầm freight cao là dịch vụ giao nhanh.",
            "Limitations": "Đơn đa danh mục rất ít (~0.03%), nên kết quả Primary và Bridge gần như đồng nhất.",
            "Recommended_Action": "Dùng cả `freight_ratio`, `weight_g`, `n_items`, `is_multi_seller` làm feature candidate ở TASK 04.",
            "Confidence_Level": "MEDIUM",
            "Next_Research_Question": "Kiểm chứng mức đóng góp biên của weight & freight khi đã kiểm soát distance.",
        },
        {
            "Insight_ID": "INS-08",
            "Question_ID": "Q16",
            "Data_Scope": "Seller participation bridge (order_seller_bridge)",
            "Population": "POP_SELLER_BRIDGE",
            "Finding": "[Operational Insight] Tỷ lệ giao trễ phân hóa đáng kể giữa các seller đủ mẫu (n>=30), nhưng đa số seller có sản lượng nhỏ nên cần kiểm soát cỡ mẫu khi xếp hạng.",
            "Evidence_Metrics": f"Sellers in KPI={len(seller_rank):,}; Sellers n>=30={len(seller_n30):,}; Highest >=30 seller={seller_high_risk['Rate']:.2%} ({int(seller_high_risk['Numerator'])}/{int(seller_high_risk['Denominator'])})",
            "Denominator": f"Total seller-order participations in KPI={int(seller_rank['Denominator'].sum()):,}",
            "Reference_Group_Or_Period": f"Overall KPI average ({overall['late_rate']:.2%})",
            "Difference_Or_Magnitude": "Biên độ Wilson CI ở nhóm <10 đơn rất rộng so với nhóm >=100 đơn",
            "Analysis_Method": "Seller Bridge Aggregation + Volume Segmentation + Thresholds 30/50/100 (W11)",
            "Statistical_Test": "Wilson 95% CI & threshold sensitivity",
            "Effect_Size": "Chênh lệch >15 pp ở top seller có mẫu >=30 so với trung bình sàn",
            "Evidence_Figure": "artifacts/figures/eda/seller/seller_late_rate_vs_volume.png",
            "Evidence_Table": "artifacts/tables/eda/seller_performance.csv",
            "Explanation": "Tỷ lệ trễ ở cấp seller chịu đồng thời tốc độ bàn giao của seller và quãng đường tuyến khách đặt.",
            "Business_Significance": "Tránh quy trách nhiệm sai cho seller nhỏ lẻ hoặc trễ do hãng vận chuyển tuyến xa.",
            "Limitations": "Không có dữ liệu tách riêng SLA nội bộ từng đơn vị vận chuyển cho từng seller.",
            "Recommended_Action": "Luôn kết hợp `Median_Processing_Hours`, cỡ mẫu và Wilson CI khi đánh giá seller (W11).",
            "Confidence_Level": "MEDIUM",
            "Next_Research_Question": "Tính smoothed historical seller delay rate theo thời gian (expanding window) tránh leakage ở TASK 04.",
        },
        {
            "Insight_ID": "INS-09",
            "Question_ID": "Q19;Q20;Q21",
            "Data_Scope": "All reviewed orders (including on-time & non-delivered)",
            "Population": "POP_HAS_REVIEW / POP_DELIVERY_REVIEW",
            "Finding": "[Operational Insight] Ngay cả trong nhóm không trễ hẹn (is_late=0), tỷ lệ đánh giá thấp vẫn đáng kể và tăng lên ở nhóm multi-seller hoặc đơn bị hủy/chưa giao — chứng tỏ trễ giao là động lực mạnh nhất nhưng không phải yếu tố duy nhất.",
            "Evidence_Metrics": f"Not-late low_review={overall['low_review_rate_not_late']:.2%}; Multi-seller overall low_review={ms_seg.loc['Multi-seller (>=2)', 'Rate']:.2%} vs Single={ms_seg.loc['Single-seller (1)', 'Rate']:.2%} (No-item={ms_seg.loc['No-item/Unknown-seller', 'Rate']:.2%})",
            "Denominator": f"On-time reviewed n={h01_ok_tot:,}",
            "Reference_Group_Or_Period": "Single-seller single-item on-time orders",
            "Difference_Or_Magnitude": f"Multi-seller vs Single overall low_review chênh +{(ms_seg.loc['Multi-seller (>=2)', 'Rate'] - ms_seg.loc['Single-seller (1)', 'Rate'])*100:.2f} pp",
            "Analysis_Method": "Customer Experience Segmentation + Stratified Consistency Check",
            "Statistical_Test": "Zero Simpson's Paradox reversal across 6 stratification dimensions",
            "Effect_Size": "Hướng tác động của giao trễ dương đồng nhất trên mọi tầng lọc",
            "Evidence_Figure": "artifacts/figures/eda/customer_experience/on_time_low_review_segments.png",
            "Evidence_Table": "artifacts/tables/eda/customer_experience_segments.csv",
            "Explanation": "Khách đánh giá thấp ở đơn đúng hạn thường gắn với đơn tách kiện nhiều người bán, lỗi chất lượng sản phẩm hoặc đơn bị hủy.",
            "Business_Significance": "Phân định rõ Q21: phân tích lịch sử gợi ý CSKH ưu tiên đơn trễ & đa seller, còn cảnh báo đơn mới chờ mô hình TASK 05–08.",
            "Limitations": "Chưa khai thác nội dung text review tiếng Bồ Đào Nha trong TASK 03.",
            "Recommended_Action": "Tách riêng hàng đợi CSKH lịch sử theo mức độ trễ và cờ multi-seller; chờ điểm rủi ro mô hình ở TASK 11.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Đưa đặc trưng multi-seller, multi-item và lịch sử tuyến vào mô hình phân loại rủi ro.",
        },
        {
            "Insight_ID": "INS-10",
            "Question_ID": "Q17;Q19",
            "Data_Scope": "All 99,441 orders (Population & Conflict Bias Audit)",
            "Population": "POP_ALL_ORDERS",
            "Finding": "[Data Quality Insight] Thiên lệch thiếu review (768 đơn) tập trung cao hơn ở đơn trễ và đơn chưa giao/hủy; ngược lại 96 đơn xung đột review nhị phân chỉ gây dao động tối đa ~0.10 pp.",
            "Evidence_Metrics": f"Missing review n={overall['total_orders']-overall['reviewed_orders']} (KPI Late_Rate={rev_bias.loc['Missing Review (has_review=False)','Late_Rate']:.2%} vs Has-review={rev_bias.loc['Has Review (has_review=True)','Late_Rate']:.2%}); Conflict spread={(rev_conf.loc['Upper Bound (All 96 binary conflicts set to <=2)','Low_Review_Rate'] - rev_conf.loc['Lower Bound (All 96 binary conflicts set to >2)','Low_Review_Rate'])*100:.2f} pp",
            "Denominator": f"Total orders n={overall['total_orders']:,}; Reviewed n={overall['reviewed_orders']:,}",
            "Reference_Group_Or_Period": "POP_ALL_ORDERS vs POP_HAS_REVIEW vs POP_DELIVERY_KPI",
            "Difference_Or_Magnitude": "Đơn thiếu review có tỷ lệ chưa giao & giao trễ cao hơn nhóm có review",
            "Analysis_Method": "Selection Bias Audit + Bounds Sensitivity on 96 Binary Conflicts (W14)",
            "Statistical_Test": "Exact Lower/Upper Sensitivity Bounds",
            "Effect_Size": "Conflict max spread < 0.10 pp; Missing review = 0.77%",
            "Evidence_Figure": "artifacts/figures/eda/sensitivity/population_bias_comparison.png",
            "Evidence_Table": "artifacts/tables/eda/review_availability_bias.csv",
            "Explanation": "Việc giữ nguyên missing review là NaN (không ép về positive/negative) là đúng đắn vì đơn thiếu review có cơ cấu rủi ro khác hẳn phần còn lại.",
            "Business_Significance": "Bảo đảm tính liêm chính thống kê cho toàn bộ EDA, Dashboard và thiết kế tập huấn luyện ở TASK 04.",
            "Limitations": "Không rõ nguyên nhân hành vi khiến khách hàng không phản hồi khảo sát.",
            "Recommended_Action": "Ghi rõ Population_ID cho mọi chỉ số trên Dashboard và loại sạch missing review khỏi nhãn giám sát ở TASK 04.",
            "Confidence_Level": "HIGH",
            "Next_Research_Question": "Khóa Population chính thức cho tập Train/Val/Test ở TASK 04.",
        },
    ]

    ins_df = pd.DataFrame(insights, columns=INSIGHT_COLUMNS)
    ins_df.to_csv(bi_dir / "business_insight_registry.csv", index=False, encoding="utf-8")

    actions = ins_df[["Insight_ID", "Question_ID", "Recommended_Action", "Business_Significance", "Confidence_Level", "Limitations"]].copy()
    actions["Action_ID"] = [f"ACT-{i:02d}" for i in range(1, len(actions) + 1)]
    actions["Priority_Level"] = ["HIGH", "HIGH", "HIGH", "HIGH", "HIGH", "HIGH", "MEDIUM", "MEDIUM", "HIGH", "MEDIUM"]
    actions = actions[["Action_ID", "Insight_ID", "Question_ID", "Priority_Level", "Recommended_Action", "Business_Significance", "Confidence_Level", "Limitations"]]
    actions.to_csv(bi_dir / "recommended_actions.csv", index=False, encoding="utf-8")

    md_lines = [
        "# BUSINESS INSIGHTS & EVIDENCE REPORT (TASK 03)\n",
        f"- **Phạm vi dữ liệu:** `clean_orders.parquet` (`n = {overall['total_orders']:,}` đơn; ổn định `2017-01..2018-08`: `{stable_k['total_orders']:,}` đơn).\n",
        f"- **Baseline Delivery KPI (`POP_DELIVERY_KPI`):** `n = {overall['eligible_delivery_kpi_orders']:,}`, `is_late = {overall['late_orders']:,}` (`{overall['late_rate']:.4%}`).\n\n",
    ]
    for row in insights:
        md_lines.extend([
            f"## {row['Insight_ID']} ({row['Question_ID']}) — Độ tin cậy: `{row['Confidence_Level']}`\n",
            f"- **Phát hiện:** {row['Finding']}\n",
            f"- **Minh chứng:** {row['Evidence_Metrics']} | Mẫu số: {row['Denominator']} | Chênh lệch: {row['Difference_Or_Magnitude']}\n",
            f"- **Kiểm định & Effect size:** {row['Statistical_Test']} | {row['Effect_Size']}\n",
            f"- **Nguồn:** `{row['Evidence_Table']}` | `{row['Evidence_Figure']}`\n",
            f"- **Giải thích & Ý nghĩa:** {row['Explanation']} {row['Business_Significance']}\n",
            f"- **Giới hạn:** {row['Limitations']}\n",
            f"- **Hành động đề xuất:** {row['Recommended_Action']}\n\n",
        ])
    (bi_dir / "business_insights.md").write_text("".join(md_lines), encoding="utf-8")

    # Canonical Q01-Q28 Matrix (exact Section 21 wording and 14 columns)
    q_cols = [
        "Question_ID", "Business_Question", "Population", "Required_Data",
        "Analysis_Method", "Metric", "Result_Summary", "Evidence_Table",
        "Evidence_Figure", "Statistical_Test_ID", "Insight_ID", "Limitation",
        "Answer_Status", "Assigned_Task",
    ]
    q_rows = [
        ("Q01", "Tỷ lệ giao trễ thay đổi như thế nào qua từng tháng?", "POP_STABLE_WINDOW / POP_MONTHLY_26", "order_purchase_timestamp, is_late, eligible_for_delivery_kpi", "26-month calendar grid + MoM trend", "late_rate, order_count, Wilson 95% CI", f"Biến động mạnh trong 2017-01..2018-08 từ {low_m['Late_Rate']:.2%} ({low_ym}) lên {peak_m['Late_Rate']:.2%} ({peak_ym}); tháng biên gắn cờ DEC-012.", "artifacts/tables/eda/monthly_kpis.csv", "artifacts/figures/eda/temporal/monthly_late_rate_trend.png", "H07", "INS-03", "Các tháng biên 2016 và 2018-09..10 thiếu mẫu (<500).", "ANSWERED", "TASK_03"),
        ("Q02", "Tháng nào có tỷ lệ giao trễ cao nhất và thấp nhất?", "POP_STABLE_WINDOW", "monthly_kpis (2017-01..2018-08)", "Argmax/Argmin trên các tháng đủ mẫu (>=500 đơn)", "late_rate, late_orders, eligible_orders", f"Cao nhất: {peak_ym} ({peak_m['Late_Rate']:.2%}, {int(peak_m['Late_Orders'])}/{int(peak_m['Eligible_Delivery_KPI_Orders'])}); Thấp nhất: {low_ym} ({low_m['Late_Rate']:.2%}).", "artifacts/tables/eda/monthly_kpis.csv", "artifacts/figures/eda/temporal/monthly_late_rate_trend.png", "H07", "INS-03", "Không tính tháng biên ít mẫu làm đỉnh/đáy đại diện.", "ANSWERED", "TASK_03"),
        ("Q03", "Tại sao tỷ lệ giao trễ của một tháng tăng hoặc giảm?", "POP_DELIVERY_KPI", "monthly_kpis, clean_orders multi-dimensions", "Kitagawa Rate & Composition Decomposition (động)", "delta_pp, rate_effect_pp, composition_effect_pp", f"Ở đỉnh {peak_ym} vs {prev_peak_ym} ({comp_peak['Rate_Change_PP']:+.2f} pp), Rate Effect giải thích phần lớn biến động ({rec_peak_st['Sum_Rate_PP']:+.2f} pp); ở 2017-11 gắn với surge đơn hàng lớn.", "artifacts/tables/eda/monthly_group_contribution.csv", "artifacts/figures/eda/contribution/peak_month_driver_contribution.png", "NA (Accounting Identity)", "INS-04", "Không có dữ liệu ngoại sinh (thời tiết, đình công hãng vận tải) nên dừng ở đóng góp thống kê nội bộ.", "PARTIALLY_ANSWERED", "TASK_03"),
        ("Q04", "Tháng có nhiều đơn hàng hơn có tỷ lệ giao trễ cao hơn không?", "POP_STABLE_WINDOW", "monthly_kpis (Total_Orders, Late_Rate)", "Spearman correlation across 20 stable months", "Spearman rho, Late_Rate vs Total_Orders", "2017-11 (đỉnh đơn) có tỷ lệ trễ tăng vọt, nhưng đỉnh trễ cao nhất Q1-2018 không phải tháng nhiều đơn nhất -> quan hệ phi tuyến.", "artifacts/tables/eda/monthly_kpis.csv", "artifacts/figures/eda/temporal/monthly_order_volume.png", "NA", "INS-03", "Chỉ có 20 tháng đủ mẫu nên lực kiểm định theo tháng bị hạn chế.", "ANSWERED", "TASK_03"),
        ("Q05", "Thời gian xử lý đơn hàng thay đổi như thế nào?", "POP_PROCESSING_KPI", "processing_time_hours, transit_time_hours, monthly_kpis", "Quantile & monthly median trend", "median_processing_hours, median_transit_hours", f"Median processing={pr_ok_med:.1f}h (không trễ) vs {pr_late_med:.1f}h (trễ); median transit={tr_ok_med:.1f}h vs {tr_late_med:.1f}h.", "artifacts/tables/eda/processing_time_summary.csv", "artifacts/figures/eda/delivery/processing_vs_transit_time.png", "NA", "INS-06", "Thiếu thông tin năng lực kho/carrier theo ngày.", "ANSWERED", "TASK_03"),
        ("Q06", "Có xuất hiện các giai đoạn biến động bất thường không?", "POP_STABLE_WINDOW", "monthly_kpis, monthly_anomaly_candidates", "IQR & Robust MAD anomaly check across 20 stable months", "MoM change (pp), Robust_Z_MAD, IQR bounds", f"Có hai giai đoạn tăng bất thường rõ rệt: 2017-11 (Black Friday) và 2018-02..{peak_ym} (đạt {peak_m['Late_Rate']:.2%}).", "artifacts/tables/eda/monthly_anomaly_candidates.csv", "artifacts/figures/eda/temporal/monthly_late_rate_trend.png", "H07", "INS-03;INS-04", "Không thể kiểm tra tính lặp lại nhiều năm vì dữ liệu chưa đủ 2 năm đầy đủ.", "ANSWERED", "TASK_03"),
        ("Q07", "Bang hoặc thành phố nào có tỷ lệ giao trễ cao nhất?", "POP_DELIVERY_KPI", "customer_state_clean, (customer_state_clean, customer_city_clean)", "Exact state & (state, city) aggregation + low_sample warning", "Rate, Wilson CI, Total_Orders", f"Ngoài SP ({sp_state['Rate']:.2%}), các bang đủ mẫu ngoài trung tâm như {top_state_late['Group']} ({top_state_late['Rate']:.2%}, n>={30}) có tỷ lệ trễ cao.", "artifacts/tables/eda/customer_state_analysis.csv", "artifacts/figures/eda/geographic/state_late_rate_vs_volume.png", "H07", "INS-05", "Không dùng fuzzy matching (DEC-013); các bang/thành phố <30 đơn gắn cờ cảnh báo.", "ANSWERED", "TASK_03"),
        ("Q08", "Tuyến vận chuyển nào thường phát sinh giao trễ?", "POP_DELIVERY_KPI", "primary_seller_state -> customer_state_clean", "Route aggregation + Intra vs Inter-state comparison", "Rate, Denominator, Numerator", f"Đơn liên bang có tỷ lệ trễ {inter_r['Rate']:.2%} so với {intra_r['Rate']:.2%} ở nội bang; các tuyến SP->RJ, SP->MG, SP->BA đóng góp số đơn trễ lớn.", "artifacts/tables/eda/delivery_route_analysis.csv", "artifacts/figures/eda/geographic/interstate_vs_intrastate.png", "H04", "INS-05", "Đơn multi-seller (<1.5%) có cờ Mixed riêng để không mất thông tin.", "ANSWERED", "TASK_03"),
        ("Q09", "Khoảng cách vận chuyển có liên hệ với độ trễ không?", "POP_DELIVERY_KPI (valid geo)", "primary_seller_distance_km, is_late, delivery_delay_days", "Mann-Whitney U + Spearman + Distance bins + W10 sensitivity", "Cliffs delta, Spearman rho, Rate by distance bin", f"Khoảng cách xa hơn có liên hệ rõ với giao trễ (Cliffs delta={eff_df.loc['H04','Cramers_V_or_Cliffs_Delta']:.4f}, Holm p={_fmt_p(tests_df.loc['H04','Adjusted_p_Value_Holm'])}); ổn định khi loại 215 ZIP high-dispersion.", "artifacts/tables/eda/distance_analysis.csv", "artifacts/figures/eda/geographic/distance_vs_late_rate.png", "H04", "INS-05", "Haversine dựa trên centroid ZIP nên chỉ phản ánh khoảng cách ước lượng đường chim bay.", "ANSWERED", "TASK_03"),
        ("Q10", "Cơ cấu đơn hàng theo khu vực ảnh hưởng thế nào đến biến động tỷ lệ giao trễ?", "POP_DELIVERY_KPI", "monthly customer_state_clean & route mix", "Kitagawa Composition Effect vs Rate Effect", "Composition_Effect_PP, Rate_Effect_PP", "Tỷ trọng đơn theo bang biến động nhẹ qua các tháng, nên Composition Effect thường nhỏ hơn Rate Effect trong các tháng đột biến.", "artifacts/tables/eda/monthly_composition_effect.csv", "artifacts/figures/eda/contribution/peak_month_driver_contribution.png", "NA", "INS-04", "Phân rã theo phân hoạch bang; có thể kiểm tra đồng thời trên các chiều khác trong monthly_group_contribution.csv.", "ANSWERED", "TASK_03"),
        ("Q11", "Khu vực nào cần ưu tiên cải thiện vận hành?", "POP_DELIVERY_KPI", "customer_state_analysis, delivery_route_analysis", "Priority matrix combining high volume & high Rate/Numerator", "Numerator (late orders), Rate, SP vs Non-SP", "Các bang và tuyến có số đơn trễ tuyệt đối lớn và tỷ lệ vượt mặt bằng ngoài SP (như RJ, BA, MG, RS và các bang Đông Bắc đủ mẫu).", "artifacts/tables/eda/customer_state_analysis.csv", "artifacts/figures/eda/geographic/state_late_rate_vs_volume.png", "H04;H07", "INS-05", "Không có dữ liệu chi phí vận hành/hãng vận tải từng vùng để tối ưu ngân sách trực tiếp.", "ANSWERED", "TASK_03"),
        ("Q12", "Danh mục sản phẩm nào thường xuyên giao trễ?", "POP_DELIVERY_KPI / CATEGORY_BRIDGE", "primary_category_english, order_category_bridge", "Primary vs Bridge Category comparison + Pareto + W11 min_sample", "Rate, Wilson CI, Numerator share", f"Ngành hàng đủ mẫu có tỷ lệ trễ cao nhất gồm {top_cat_late['Group']} ({top_cat_late['Rate']:.2%}); đồng nhất giữa Primary và Bridge.", "artifacts/tables/eda/primary_category_analysis.csv", "artifacts/figures/eda/product/top_categories_late_rate.png", "NA", "INS-07", "Các ngành hàng nhỏ (<30 đơn) bị nhiễu tỷ lệ nên được gắn cờ cảnh báo.", "ANSWERED", "TASK_03"),
        ("Q13", "Khối lượng và thể tích sản phẩm liên quan thế nào đến độ trễ?", "POP_COMPLETE_WEIGHT_KPI", "total_product_weight_g, total_product_volume_cm3, is_late", "Mann-Whitney U + Quantile bins + 100% coverage sensitivity (W12)", "Cliffs delta, Rate by weight/volume bins", f"Đơn trễ có trọng lượng cao hơn nhẹ có ý nghĩa thống kê (Cliffs delta={eff_df.loc['H06','Cramers_V_or_Cliffs_Delta']:.4f}, Holm p={_fmt_p(tests_df.loc['H06','Adjusted_p_Value_Holm'])}).", "artifacts/tables/eda/product_characteristic_analysis.csv", "artifacts/figures/eda/product/weight_volume_vs_delay.png", "H06", "INS-07", "Ảnh hưởng vật lý nhỏ và đồng biến với loại hàng/khoảng cách.", "ANSWERED", "TASK_03"),
        ("Q14", "Phí vận chuyển cao có đi kèm với hiệu suất giao hàng tốt hơn không?", "POP_DELIVERY_KPI (has_items)", "total_freight, total_price, primary_seller_distance_km, is_late", "Mann-Whitney U + Correlation Matrix", "Spearman rho, Cliffs delta", "Không; đơn trễ thậm chí có phí vận chuyển trung vị cao hơn đơn không trễ vì phí ship tỷ lệ thuận với quãng đường xa và trọng lượng.", "artifacts/tables/eda/correlation_matrix.csv", "artifacts/figures/eda/correlation/numeric_correlation_heatmap.png", "H06", "INS-07", "Olist không có cột phân loại gói dịch vụ nhanh/chậm tách khỏi cước khoảng cách.", "ANSWERED", "TASK_03"),
        ("Q15", "Đơn hàng có nhiều mặt hàng có dễ giao trễ hơn không?", "POP_DELIVERY_KPI (has_items)", "n_items, is_multi_seller, is_late", "2x2 Chi-square (Multi-seller & Multi-item vs Single)", "Risk Difference, Risk Ratio, Cramers V", f"Multi-seller vs Single: RD={eff_df.loc['H05','Risk_Diff_pp']:+.2f} pp (Holm p={_fmt_p(tests_df.loc['H05','Adjusted_p_Value_Holm'])}); kiểm tra tương tự với multi-item (>1).", "artifacts/tables/eda/multi_seller_analysis.csv", "artifacts/figures/eda/distributions/categorical_overview.png", "H05", "INS-07;INS-09", "Đơn đa seller chiếm tỷ lệ nhỏ (<1.5%) trên toàn sàn.", "ANSWERED", "TASK_03"),
        ("Q16", "Người bán hoặc nhóm người bán nào có tỷ lệ giao trễ cao?", "POP_SELLER_BRIDGE", "order_seller_bridge, seller_performance.csv", "Bridge order_id-unique grouping + Volume segments + Thresholds 30/50/100 (W11)", "Rate, Wilson CI, Median_Processing_Hours", f"Phát hiện nhóm seller đủ mẫu (>=30 đơn) có tỷ lệ trễ vượt trội (tới {seller_high_risk['Rate']:.2%}); nhưng nhiều seller nhỏ (<30 đơn) cần cẩn trọng khi đánh giá.", "artifacts/tables/eda/seller_performance.csv", "artifacts/figures/eda/seller/seller_late_rate_vs_volume.png", "NA", "INS-08", "Không quy trách nhiệm đơn phương cho seller khi chưa tách phần trễ do hãng vận chuyển.", "ANSWERED", "TASK_03"),
        ("Q17", "Tỷ lệ đánh giá thấp của đơn giao đúng hạn và giao trễ khác nhau như thế nào?", "POP_DELIVERY_REVIEW", "is_late, review_score <= 2", "Chi-square + Risk Ratio + Odds Ratio + 1-order/customer cluster check", "Low review rate, RD, RR, OR, Wilson CI", f"Đơn giao trễ có tỷ lệ đánh giá thấp {overall['low_review_rate_late']:.2%} vs {overall['low_review_rate_not_late']:.2%} ở đơn không trễ (RD=+{eff_df.loc['H01','Risk_Diff_pp']:.2f} pp, RR={eff_df.loc['H01','Risk_Ratio']:.2f}x).", "artifacts/tables/eda/delay_vs_review.csv", "artifacts/figures/eda/customer_experience/delay_vs_low_review.png", "H01", "INS-01", "review_score <= 2 là biến đại diện không hài lòng, không phải return thực tế; có 768 đơn thiếu review.", "ANSWERED", "TASK_03"),
        ("Q18", "Số ngày giao trễ càng lớn thì tín hiệu không hài lòng có tăng không?", "POP_DELIVERY_REVIEW", "delivery_delay_days, delay_severity_group, review_score", "Spearman + 7-group Severity Curve + Pairwise (>=8d vs 1-3d)", "Rate (low review) by severity bin, Spearman rho", f"Tăng rất rõ theo từng nấc: sớm (>7d) {sev_early['Rate']:.2%}, trễ nhẹ 1-3d {sev_mild['Rate']:.2%}, trễ >14d {sev_severe['Rate']:.2%}.", "artifacts/tables/eda/delay_severity_vs_low_review.csv", "artifacts/figures/eda/customer_experience/delay_severity_curve.png", "H02;H03", "INS-02", "Có thể tồn tại yếu tố cộng hưởng với hủy/khiếu nại sản phẩm.", "ANSWERED", "TASK_03"),
        ("Q19", "Nhóm khách hàng hoặc đơn hàng nào có tỷ lệ trải nghiệm tiêu cực cao?", "POP_HAS_REVIEW / POP_DELIVERY_REVIEW", "delay_severity, order_status, multi-seller, value, repeat buyer", "Customer Experience Segmentation", "Rate (low review) by segment", "Nhóm rủi ro cao nhất là đơn giao trễ nặng, đơn bị hủy (nếu có review), đơn multi-seller và đơn giá trị/tuyến xa.", "artifacts/tables/eda/customer_experience_segments.csv", "artifacts/figures/eda/customer_experience/on_time_low_review_segments.png", "H01;H05", "INS-09;INS-10", "Độ phủ review không đồng đều giữa đơn thành công và đơn hủy.", "ANSWERED", "TASK_03"),
        ("Q20", "Yếu tố nào có liên hệ mạnh với tín hiệu rủi ro?", "POP_DELIVERY_REVIEW", "clean_orders numeric + categorical features", "Spearman Correlation + Stratified Risk Diff across 6 dims", "Spearman rho, Risk Diff, Effect size", "Biến có liên hệ mạnh nhất với low review trong dữ liệu lịch sử là delivery_delay_days / is_late và tổng thời gian giao hàng; khoảng cách và multi-seller liên hệ gián tiếp qua độ trễ.", "artifacts/tables/eda/stratified_analysis.csv", "artifacts/figures/eda/statistics/hypothesis_effect_sizes.png", "H01..H07", "INS-01;INS-02;INS-06;INS-09", "Các biến sau giao hàng có tương quan mạnh nhất nhưng bị leakage nếu dùng dự báo sớm.", "ANSWERED", "TASK_03"),
        ("Q21", "Đâu là nhóm đơn hàng nên được bộ phận CSKH ưu tiên?", "POP_DELIVERY_REVIEW / POP_ALL_ORDERS", "delay_severity, multi-seller, customer_experience segments", "Historical segment prioritization (cảnh báo dự báo tương lai chờ TASK 05+)", "Rate (low review), Total_Orders", "Phân tích lịch sử gợi ý ưu tiên: (1) đơn trễ >=4 ngày hoặc vừa vượt hạn 1-3 ngày; (2) đơn đa người bán/tuyến xa. Cảnh báo đơn tương lai trước khi trễ cần mô hình ở TASK 05–08.", "artifacts/tables/eda/customer_experience_segments.csv", "artifacts/figures/eda/customer_experience/on_time_low_review_segments.png", "H01;H03", "INS-01;INS-02;INS-09", "Phân tích lịch sử chưa phải danh sách dự báo real-time cho đơn mới đặt.", "PARTIALLY_ANSWERED", "TASK_03;TASK_05..TASK_08;TASK_11"),
        ("Q22", "Mô hình nào có hiệu suất tốt nhất?", "TBD_MODEL_POPULATION", "Model evaluation artifacts (TASK 05-08)", "Cross-validation + Test benchmarking", "ROC-AUC, PR-AUC, F1, Brier", "Chưa thực hiện trong TASK 03 theo đúng phạm vi; chờ huấn luyện và đánh giá các mô hình tại TASK 05–08.", "NA", "NA", "NA", "NA", "Phụ thuộc mô hình thực nghiệm TASK 05–08.", "PENDING_MODEL", "TASK_05..TASK_08"),
        ("Q23", "Tại sao lựa chọn mô hình đó làm mô hình chính?", "TBD_MODEL_POPULATION", "Benchmarking, calibration & interpretability (TASK 08-09)", "Model selection & trade-off audit", "PR-AUC, Calibration, Latency, Stability", "Chưa thực hiện trong TASK 03; chờ so sánh chính thức tại TASK 08.", "NA", "NA", "NA", "NA", "Phụ thuộc kết quả lựa chọn mô hình tại TASK 08.", "PENDING_MODEL", "TASK_08"),
        ("Q24", "Đặc trưng nào có ảnh hưởng mạnh đến kết quả dự đoán?", "TBD_MODEL_POPULATION", "Feature importance / SHAP artifacts (TASK 09)", "Global SHAP & Permutation Importance", "Mean |SHAP|, Permutation drop", "Chưa thực hiện trong TASK 03; chỉ mới đề xuất danh sách feature candidate tại TASK 03.20.", "artifacts/tables/eda/correlation_matrix.csv (EDA proxy only)", "NA", "NA", "NA", "Phụ thuộc mô hình đã huấn luyện ở TASK 08–09.", "PENDING_MODEL", "TASK_09"),
        ("Q25", "Tại sao một đơn hàng được dự đoán có rủi ro cao?", "TBD_MODEL_POPULATION", "Local SHAP waterfall (TASK 09 & TASK 11)", "Local SHAP explanation", "SHAP contribution per feature", "Chưa thực hiện trong TASK 03; chờ SHAP giải thích cục bộ tại TASK 09 và Trang 04 Streamlit.", "NA", "NA", "NA", "NA", "Phụ thuộc mô hình và SHAP tại TASK 09.", "PENDING_MODEL", "TASK_09;TASK_11"),
        ("Q26", "Mô hình thường dự đoán sai ở nhóm nào?", "TBD_MODEL_POPULATION", "Error analysis by subgroup (TASK 09)", "False Positive / False Negative slice audit", "Subgroup FPR, FNR, ECE", "Chưa thực hiện trong TASK 03; chờ phân tích lỗi mô hình tại TASK 09.", "NA", "NA", "NA", "NA", "Phụ thuộc dự đoán trên validation/test tại TASK 09.", "PENDING_MODEL", "TASK_09"),
        ("Q27", "Thay đổi threshold ảnh hưởng thế nào đến chi phí cảnh báo nhầm và bỏ sót?", "TBD_MODEL_POPULATION", "Threshold tuning & cost matrix (TASK 08-09)", "Threshold sweep & expected cost curve", "Precision, Recall, Cost vs Threshold", "Chưa thực hiện trong TASK 03; chờ tối ưu threshold theo chi phí nghiệp vụ tại TASK 08–09.", "NA", "NA", "NA", "NA", "Phụ thuộc xác suất dự đoán hiệu chỉnh tại TASK 08.", "PENDING_MODEL", "TASK_08..TASK_09"),
        ("Q28", "Nếu thay đổi một đặc trưng đầu vào hợp lệ thì kết quả dự đoán thay đổi như thế nào?", "TBD_MODEL_POPULATION", "What-if simulator on trained pipeline (TASK 09 & 11)", "Counterfactual / What-if inference", "Delta predicted probability", "Chưa thực hiện trong TASK 03; chờ pipeline suy luận tại TASK 08 và Trang 04 Streamlit.", "NA", "NA", "NA", "NA", "Phụ thuộc pipeline đã fit từ TASK 04–08.", "PENDING_MODEL", "TASK_09;TASK_11"),
    ]
    q_df = pd.DataFrame(q_rows, columns=q_cols)
    q_df.to_csv(meta_dir / "business_question_analysis_v3.csv", index=False, encoding="utf-8")

    # Dashboard Analytics Contract YAML
    contract = {
        "contract_version": "1.0",
        "created_in_task": "TASK_03",
        "target_task": "TASK_11_STREAMLIT_4_PAGES",
        "source_datasets": {
            "primary": {"path": "data/interim/clean_orders.parquet", "grain": "order_id", "rows": int(len(df))},
            "supporting_bridges": [
                {"path": "data/interim/order_items_enriched.parquet", "grain": "(order_id, order_item_id)"},
                {"path": "data/interim/order_seller_bridge.parquet", "grain": "(order_id, seller_id)"},
                {"path": "data/interim/order_category_bridge.parquet", "grain": "(order_id, category_english)"},
            ],
        },
        "default_time_window": {"start_month": "2017-01", "end_month": "2018-08", "time_basis": "order_purchase_timestamp"},
        "registries": {
            "population_registry": "data/metadata/population_registry.csv",
            "kpi_registry": "data/metadata/kpi_registry.csv",
            "business_insight_registry": "artifacts/business_insights/business_insight_registry.csv",
            "business_questions": "data/metadata/business_question_analysis_v3.csv",
        },
        "supported_filters": [
            "start_month", "end_month", "customer_states", "customer_cities", "seller_states",
            "categories", "sellers", "order_statuses", "delay_levels", "distance_bins",
            "order_value_bins", "has_review", "eligible_delivery_only",
        ],
        "denominator_and_sample_rules": {
            "delivery_kpi_denominator": "eligible_for_delivery_kpi == True",
            "review_kpi_denominator": "has_review == True",
            "low_sample_month_rule": "Total_Orders < 500 OR Eligible_Delivery_KPI_Orders < 500 (DEC-012)",
            "low_sample_group_default": 30,
            "low_sample_group_sensitivity": [30, 50, 100],
            "city_uniqueness_rule": "Always pair with state: (customer_state_clean, customer_city_clean) (DEC-013)",
            "missing_value_policy": "Never coerce missing review to positive or missing delivery date to on-time",
        },
        "reusable_analytics_modules": {
            "population_and_filter": "src.business_analysis.population",
            "kpi_calculator": "src.business_analysis.kpi",
            "temporal": "src.business_analysis.temporal_analysis",
            "contribution_dynamic": "src.business_analysis.contribution_analysis",
            "geographic": "src.business_analysis.geographic_analysis",
            "product": "src.business_analysis.product_analysis",
            "seller": "src.business_analysis.seller_analysis",
            "customer_experience": "src.business_analysis.customer_experience",
        },
        "streamlit_pages_mapping": {
            "page_01_overview": ["KPI cards", "26-month trend", "Population & KPI disclaimers"],
            "page_02_eda_statistical": ["Distributions", "Delay severity curve", "H01-H07 test results & bias summary"],
            "page_03_business_analytics_7_tabs": [
                "Dynamic filters", "Geographic drilldown", "Product & Category", "Seller performance",
                "Period-over-Period comparison", "Dynamic Kitagawa Contribution Analysis", "Customer segments & Insights",
            ],
            "page_04_model_and_risk_simulator": {
                "status": "PENDING_TASK_04_TO_10",
                "required_future_artifacts": [
                    "models/final_pipeline.joblib", "artifacts/metrics/model_comparison.csv",
                    "artifacts/explainability/shap_summary.csv", "data/processed/feature_schema.yaml",
                ],
            },
        },
    }
    with open(meta_dir / "dashboard_analytics_contract.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(contract, f, allow_unicode=True, sort_keys=False)

    # Feature Candidate Notes (TASK 03.20 — descriptive vs predictive & leakage prevention)
    feat_rows = [
        ("FC-01", "estimated_delivery_window_days", "Thời gian hứa giao (estimated - purchase)", "Order Creation (T0)", "SAFE_AT_T0", "Hứa ngắn hạn làm giảm quỹ đệm chống trễ.", "CANDIDATE"),
        ("FC-02", "primary_seller_distance_km", "Khoảng cách Haversine seller -> buyer (km)", "Order Creation (T0)", "SAFE_AT_T0", "Cliffs delta dương có ý nghĩa cho giao trễ (H04).", "CANDIDATE"),
        ("FC-03", "is_interstate_route", "Cờ đơn liên bang (customer_state != seller_state)", "Order Creation (T0)", "SAFE_AT_T0", "Tỷ lệ trễ liên bang cao hơn rõ rệt nội bang (H04).", "CANDIDATE"),
        ("FC-04", "customer_state_clean / route_pair", "Bang khách hàng & cặp tuyến seller->customer", "Order Creation (T0)", "SAFE_AT_T0_NEEDS_ENCODING", "Cần encoding chống leakage trong CV/Temporal split.", "CANDIDATE"),
        ("FC-05", "n_items / is_multi_seller / n_distinct_sellers", "Độ phức tạp đơn hàng", "Order Creation (T0)", "SAFE_AT_T0", "Đơn multi-seller/multi-item có tỷ lệ trễ và low_review cao hơn (H05).", "CANDIDATE"),
        ("FC-06", "total_price / total_freight / freight_ratio", "Giá trị đơn, phí vận chuyển, tỷ lệ phí/giá", "Order Creation (T0)", "SAFE_AT_T0", "Liên hệ với khoảng cách và kích cỡ hàng hóa.", "CANDIDATE"),
        ("FC-07", "total_product_weight_g / total_product_volume_cm3", "Tổng khối lượng và thể tích sản phẩm", "Order Creation (T0)", "SAFE_AT_T0", "Hàng nặng hơn có xác suất trễ cao hơn nhẹ (H06); cần xử lý missing/0 weight.", "CANDIDATE"),
        ("FC-08", "purchase_month / purchase_day_of_week / is_black_friday_week", "Đặc trưng lịch thời điểm đặt hàng", "Order Creation (T0)", "REQUIRES_VERIFICATION", "Cần kiểm chứng trên Temporal Split để tránh overfit vào 1 tháng bất thường như 2018-03.", "REQUIRES_VERIFICATION"),
        ("FC-09", "seller_historical_late_rate_expanding", "Tỷ lệ trễ quá khứ của seller (chỉ tính trước ngày đặt hàng)", "Order Creation (T0)", "SAFE_ONLY_WITH_TIME_CUTOFF", "Cực dễ rò rỉ nếu tính trên toàn bộ dữ liệu thay vì expanding window quá khứ!", "REQUIRES_VERIFICATION"),
        ("FC-10", "approval_time_hours", "Thời gian duyệt thanh toán", "Order Approval (T1)", "SAFE_ONLY_AT_T1_CUTOFF", "Chỉ dùng được nếu chọn cutoff sau khi duyệt thanh toán.", "REQUIRES_VERIFICATION"),
        ("FC-11", "processing_time_hours", "Thời gian từ duyệt đơn đến bàn giao hãng vận chuyển", "Carrier Handover (T2)", "LEAKAGE_AT_T0_T1", "CHỈ DÙNG TRONG EDA MÔ TẢ hoặc kịch bản dự đoán sau bàn giao (T2). Tuyệt đối cấm ở T0/T1!", "CANDIDATE_T2_ONLY_LEAKAGE_AT_T0"),
        ("FC-12", "transit_time_hours / total_delivery_time_hours / delivery_delay_days / is_late", "Các biến sau khi đã giao hàng thành công", "Post-Delivery (T3)", "SEVERE_TARGET_LEAKAGE", "CHỈ DÙNG ĐỂ PHÂN TÍCH MÔ TẢ / KIỂM ĐỊNH EDA. Cấm đưa vào bất kỳ mô hình dự đoán sớm nào!", "EXCLUDED_SEVERE_LEAKAGE"),
    ]
    feat_df = pd.DataFrame(feat_rows, columns=[
        "Candidate_ID", "Feature_Or_Group", "Description", "Available_Timestamp_Stage",
        "Leakage_Risk_Status", "EDA_Evidence_Note", "Approval_Status",
    ])
    feat_df.to_csv(meta_dir / "feature_candidate_notes.csv", index=False, encoding="utf-8")

    return {
        "business_insight_registry": ins_df,
        "recommended_actions": actions,
        "business_question_analysis_v3": q_df,
        "feature_candidate_notes": feat_df,
    }
