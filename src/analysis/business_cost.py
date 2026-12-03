"""Relative Assumed Business Cost & Break-Even Analysis (TASK 09.8 / DEC-045)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_business_cost_analysis() -> dict[str, pd.DataFrame]:
    """Evaluate relative assumed FP/FN linear cost scenarios & break-even cost ratio bounds."""
    cost_cfg = load_yaml_config("configs/business_cost_config.yaml")["business_cost"]
    scenarios = cost_cfg["scenarios"]

    err_df = load_verified_error_population()
    cap_df = pd.read_csv(resolve_project_path("artifacts/sensitivity/capacity_sensitivity.csv"))
    ref_df = pd.read_csv(resolve_project_path("artifacts/sensitivity/threshold_reference_comparison.csv"))

    # Compute exact policy confusion counts dynamically from frozen Test cohort (zero hardcoding!)
    n_tot = len(err_df)
    n_pos = int(err_df["y_true"].sum())
    n_neg = n_tot - n_pos

    r_ref050 = ref_df[ref_df["Policy_Name"] == "Reference_0.50"].iloc[0]
    r_locked = ref_df[ref_df["Policy_Name"] == "Locked_Official_Threshold"].iloc[0]
    r_top15 = cap_df[np.isclose(cap_df["Capacity_Rate"], 0.15)].iloc[0]

    policies = [
        {"Policy_ID": "A_NO_ALERT", "Policy_Label": "No-Alert (All Negative)", "FP": 0, "FN": n_pos, "Alert_Rate": 0.0, "Policy_Type": "BASELINE_EXTREME"},
        {"Policy_ID": "B_RF_REF_050", "Policy_Label": "Main Model @ 0.50", "FP": int(r_ref050["FP"]), "FN": int(r_ref050["FN"]), "Alert_Rate": float(r_ref050["Alert_Rate"]), "Policy_Type": "REFERENCE_THRESHOLD"},
        {"Policy_ID": "C_RF_LOCKED_OPT", "Policy_Label": "Main Model @ Locked (0.1548)", "FP": int(r_locked["FP"]), "FN": int(r_locked["FN"]), "Alert_Rate": float(r_locked["Alert_Rate"]), "Policy_Type": "OFFICIAL_LOCKED_POLICY"},
        {"Policy_ID": "D_ALL_ALERT", "Policy_Label": "All-Alert (All Positive)", "FP": n_neg, "FN": 0, "Alert_Rate": 1.0, "Policy_Type": "BASELINE_EXTREME"},
        {"Policy_ID": "E_TOP_15PCT_CAP", "Policy_Label": "Exploratory Top 15% Capacity", "FP": int(r_top15["False_Alarms"]), "FN": int(r_top15["Remaining_Missed_Positives"]), "Alert_Rate": 0.15, "Policy_Type": "POST_HOC_EXPLORATORY"},
    ]

    reg_rows = [
        {
            "Scenario_ID": s["scenario_id"],
            "Scenario_Name": s["name"],
            "Cost_FP_Unit": float(s["cost_fp"]),
            "Cost_FN_Unit": float(s["cost_fn"]),
            "Cost_Ratio_FN_Over_FP": float(s["cost_fn"]) / float(s["cost_fp"]),
            "Registration_Status": s["registration"],
            "Unit_Disclaimer": cost_cfg["unit_note"],
        }
        for s in scenarios
    ]
    reg_df = pd.DataFrame(reg_rows)

    cmp_rows = []
    for s in reg_rows:
        cfp, cfn = s["Cost_FP_Unit"], s["Cost_FN_Unit"]
        cost_no_alert = n_pos * cfn
        cost_all_alert = n_neg * cfp
        for pol in policies:
            tot_cost = pol["FP"] * cfp + pol["FN"] * cfn
            red_vs_no = (cost_no_alert - tot_cost) / cost_no_alert if cost_no_alert > 0 else np.nan
            red_vs_all = (cost_all_alert - tot_cost) / cost_all_alert if cost_all_alert > 0 else np.nan
            cmp_rows.append(
                {
                    "Scenario_ID": s["Scenario_ID"],
                    "Scenario_Name": s["Scenario_Name"],
                    "Registration_Status": s["Registration_Status"],
                    "Cost_Ratio_FN_Over_FP": s["Cost_Ratio_FN_Over_FP"],
                    "Policy_ID": pol["Policy_ID"],
                    "Policy_Label": pol["Policy_Label"],
                    "Policy_Type": pol["Policy_Type"],
                    "FP": pol["FP"],
                    "FN": pol["FN"],
                    "Alert_Rate": pol["Alert_Rate"],
                    "Total_Relative_Cost": tot_cost,
                    "Cost_Per_Order": tot_cost / n_tot,
                    "Relative_Cost_Reduction_vs_No_Alert": red_vs_no,
                    "Relative_Cost_Reduction_vs_All_Alert": red_vs_all,
                }
            )
    cmp_df = pd.DataFrame(cmp_rows)

    # Analytical break-even vs No-Alert and vs All-Alert for Locked Main Model
    fp_m, fn_m = int(r_locked["FP"]), int(r_locked["FN"])
    be_no_alert = fp_m / (n_pos - fn_m) if (n_pos - fn_m) > 0 else np.inf
    be_all_alert = (n_neg - fp_m) / fn_m if fn_m > 0 else np.inf
    be_df = pd.DataFrame(
        [
            {
                "Comparison": "Main_Model_Locked vs No_Alert",
                "Inequality": f"{fp_m} + {fn_m}*r < {n_pos}*r",
                "Break_Even_Ratio_r": be_no_alert,
                "Advantage_Interval": f"r > {be_no_alert:.4f}",
                "Main_Model_FP": fp_m,
                "Main_Model_FN": fn_m,
                "Reference_Cost_At_BreakEven": fp_m + fn_m * be_no_alert,
            },
            {
                "Comparison": "Main_Model_Locked vs All_Alert",
                "Inequality": f"{fp_m} + {fn_m}*r < {n_neg}",
                "Break_Even_Ratio_r": be_all_alert,
                "Advantage_Interval": f"r < {be_all_alert:.4f}",
                "Main_Model_FP": fp_m,
                "Main_Model_FN": fn_m,
                "Reference_Cost_At_BreakEven": float(n_neg),
            },
            {
                "Comparison": "Main_Model_Strict_Dominance_Range",
                "Inequality": "Beats BOTH No_Alert and All_Alert",
                "Break_Even_Ratio_r": np.nan,
                "Advantage_Interval": f"{be_no_alert:.4f} < Cost_FN/Cost_FP < {be_all_alert:.4f}",
                "Main_Model_FP": fp_m,
                "Main_Model_FN": fn_m,
                "Reference_Cost_At_BreakEven": np.nan,
            },
        ]
    )

    # Capacity vs Cost sensitivity across Top 1%..30%
    cap_cost_rows = []
    for s in reg_rows:
        cfp, cfn = s["Cost_FP_Unit"], s["Cost_FN_Unit"]
        cost_no_alert = n_pos * cfn
        for _, cr in cap_df.iterrows():
            fp_k = int(cr["False_Alarms"])
            fn_k = int(cr["Remaining_Missed_Positives"])
            c_tot = fp_k * cfp + fn_k * cfn
            cap_cost_rows.append(
                {
                    "Scenario_ID": s["Scenario_ID"],
                    "Cost_Ratio_FN_Over_FP": s["Cost_Ratio_FN_Over_FP"],
                    "Capacity_Rate": float(cr["Capacity_Rate"]),
                    "K_Orders": int(cr["K_Orders"]),
                    "FP": fp_k,
                    "FN": fn_k,
                    "Total_Relative_Cost": c_tot,
                    "Relative_Cost_Reduction_vs_No_Alert": (cost_no_alert - c_tot) / cost_no_alert,
                }
            )
    cap_cost_df = pd.DataFrame(cap_cost_rows)

    out_dir = resolve_project_path("artifacts/business/cost_analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    reg_df.to_csv(out_dir / "business_cost_scenario_registry.csv", index=False, encoding="utf-8")
    cmp_df.to_csv(out_dir / "business_cost_comparison.csv", index=False, encoding="utf-8")
    be_df.to_csv(out_dir / "business_cost_break_even.csv", index=False, encoding="utf-8")
    cap_cost_df.to_csv(out_dir / "capacity_cost_sensitivity.csv", index=False, encoding="utf-8")

    assump_md = f"""# GIẢ ĐỊNH VÀ GIỚI HẠN PHÂN TÍCH CHI PHÍ NGHIỆP VỤ (`DEC-045`)

1. **Bản chất chi phí giả định:** Toàn bộ giá trị `Cost_FP` và `Cost_FN` chỉ là **đơn vị chi phí tương đối giả định**, KHÔNG phải dữ liệu chi phí tài chính thật (BRL/USD/VND) của sàn Olist.
2. **Không dùng để chọn lại ngưỡng:** Ngưỡng triển khai chính thức của `Main Model` vẫn khóa cố định ở `0.1547673640213468`.
3. **Khoảng hòa vốn định lượng trên Nominal Test (`14,171` đơn; `FP={fp_m}`, `FN={fn_m}`):**
   - Thấp hơn `No-Alert` (`FN={n_pos}`) khi `Cost_FN / Cost_FP > {be_no_alert:.4f}` (tức bỏ sót 1 đơn đánh giá thấp đắt gấp > ~4.61 lần cảnh báo nhầm).
   - Thấp hơn `All-Alert` (`FP={n_neg}`) khi `Cost_FN / Cost_FP < {be_all_alert:.4f}`.
   - Trong khoảng `{be_no_alert:.4f} < r < {be_all_alert:.4f}`, `Main Model @ 0.1548` có chi phí tương đối thấp hơn cả hai cực trị.
4. **Giới hạn mô hình tuyến tính:** Công thức `FP*Cost_FP + FN*Cost_FN` chưa tính chi phí can thiệp cho `TP`, chi phí vận hành CSKH, xác suất can thiệp giúp đổi review, hay giới hạn nhân sự theo ngày.
"""
    (out_dir / "business_cost_assumptions.md").write_text(assump_md, encoding="utf-8")

    return {"registry": reg_df, "comparison": cmp_df, "break_even": be_df, "capacity_cost": cap_cost_df}
