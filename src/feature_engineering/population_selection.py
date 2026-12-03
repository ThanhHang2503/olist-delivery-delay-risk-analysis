"""Prediction cutoff T1, Target construction, Model Population Funnel, and Selection Bias (TASK 04.3-04.5)."""

from __future__ import annotations

import json
from typing import Any

import numpy as np
import pandas as pd

from src.business_analysis.kpi import wilson_ci
from src.utils.paths import resolve_project_path


def build_cutoff_target_and_population(df: pd.DataFrame) -> dict[str, Any]:
    """Validate prediction cutoff T1, construct target_low_review, audit label availability, and build Model Population Funnel."""
    tbl_dir = resolve_project_path("artifacts/tables/feature_engineering")
    tbl_dir.mkdir(parents=True, exist_ok=True)
    meta_dir = resolve_project_path("data/metadata")
    meta_dir.mkdir(parents=True, exist_ok=True)
    proc_dir = resolve_project_path("data/processed")
    proc_dir.mkdir(parents=True, exist_ok=True)

    work = df.copy()
    work["prediction_timestamp"] = work["order_approved_at"]

    # Construct target_low_review strictly on valid review_score in {1, 2, 3, 4, 5}
    valid_score_mask = work["has_review"] & work["review_score"].isin([1, 2, 3, 4, 5])
    target = pd.Series(pd.NA, index=work.index, dtype="Int64")
    target.loc[valid_score_mask] = np.where(work.loc[valid_score_mask, "review_score"] <= 2, 1, 0)
    work["target_low_review"] = target

    # Label availability timestamp: verified selected_review_answer_timestamp >= selected_review_creation_date
    work["label_available_at"] = work["selected_review_answer_timestamp"]
    work["label_creation_date"] = work["selected_review_creation_date"]

    # Individual T0-T4 checks (never mutate raw timestamps!)
    cond_delivered = work["is_delivered"].astype(bool)
    cond_has_review = work["has_review"].astype(bool)
    cond_valid_review = valid_score_mask.astype(bool)
    cond_has_t1 = (
        work["order_purchase_timestamp"].notna()
        & work["prediction_timestamp"].notna()
        & (work["prediction_timestamp"] >= work["order_purchase_timestamp"])
    )
    cond_label_after_t1 = cond_has_t1 & work["label_available_at"].notna() & (work["label_available_at"] > work["prediction_timestamp"])
    cond_not_deliv_at_t1 = cond_has_t1 & (
        work["order_delivered_customer_date"].isna()
        | (work["order_delivered_customer_date"] > work["prediction_timestamp"])
    )
    cond_not_carrier_at_t1 = cond_has_t1 & (
        work["order_delivered_carrier_date"].isna()
        | (work["order_delivered_carrier_date"] > work["prediction_timestamp"])
    )

    # Sequential funnel masks
    f1 = cond_delivered
    f2 = f1 & cond_has_review
    f3 = f2 & cond_valid_review
    f4 = f3 & cond_has_t1
    f5 = f4 & cond_label_after_t1
    f6 = f5 & cond_not_deliv_at_t1
    f7 = f6 & cond_not_carrier_at_t1

    # Assign mutually exclusive primary exclusion reason for full 99,441 traceability
    excl_reason = pd.Series("ELIGIBLE", index=work.index, dtype="string")
    excl_reason.loc[~f1] = "NOT_DELIVERED_" + work.loc[~f1, "order_status"].astype(str)
    excl_reason.loc[f1 & (~cond_has_review)] = "MISSING_REVIEW"
    excl_reason.loc[f2 & (~cond_valid_review)] = "INVALID_REVIEW_SCORE"
    excl_reason.loc[f3 & (~cond_has_t1)] = "MISSING_OR_INVALID_T1_APPROVAL"
    excl_reason.loc[f4 & (~cond_label_after_t1)] = "LABEL_AT_OR_BEFORE_T1"
    excl_reason.loc[f5 & (~cond_not_deliv_at_t1)] = "DELIVERED_AT_OR_BEFORE_T1"
    excl_reason.loc[f6 & (~cond_not_carrier_at_t1)] = "CARRIER_HANDOFF_AT_OR_BEFORE_T1"

    work["is_model_eligible"] = f7
    work["exclusion_reason"] = excl_reason

    # 1. Model Population Funnel table
    funnel_steps = [
        ("Step 1: Tất cả đơn hàng (clean_orders)", pd.Series(True, index=work.index)),
        ("Step 2: Đơn trạng thái delivered", f1),
        ("Step 3: Đơn delivered có review", f2),
        ("Step 4: Đơn có review hợp lệ (1-5)", f3),
        ("Step 5: Có prediction_timestamp T1 hợp lệ (>= T0)", f4),
        ("Step 6: Nhãn phát sinh sau T1 (label_available_at > T1)", f5),
        ("Step 7: Chưa giao cho khách tại/trước T1", f6),
        ("Step 8: Chưa bàn giao hãng vận chuyển tại/trước T1 (Model-Ready T1)", f7),
    ]
    funnel_rows = []
    prev_n = len(work)
    for step_name, mask in funnel_steps:
        sub = work[mask]
        n_kept = int(len(sub))
        n_dropped = prev_n - n_kept
        t_valid = sub["target_low_review"].dropna()
        n_pos = int((t_valid == 1).sum())
        n_neg = int((t_valid == 0).sum())
        pos_rate = (n_pos / len(t_valid)) if len(t_valid) > 0 else np.nan
        funnel_rows.append(
            {
                "Funnel_Step": step_name,
                "Input_Orders": prev_n,
                "Retained_Orders": n_kept,
                "Excluded_At_Step": n_dropped,
                "Exclusion_Rate_At_Step": (n_dropped / prev_n) if prev_n > 0 else 0.0,
                "Cumulative_Retention_Rate": n_kept / len(work),
                "Target_1_Count": n_pos,
                "Target_0_Count": n_neg,
                "Target_Positive_Rate": pos_rate,
            }
        )
        prev_n = n_kept
    funnel_df = pd.DataFrame(funnel_rows)
    funnel_df.to_csv(tbl_dir / "model_population_funnel.csv", index=False, encoding="utf-8")

    # 2. Exclusions breakdown
    excl_summary = (
        work.groupby("exclusion_reason")
        .agg(
            Order_Count=("order_id", "size"),
            Target_Known_Count=("target_low_review", lambda s: int(s.notna().sum())),
            Target_1_Count=("target_low_review", lambda s: int((s == 1).sum())),
        )
        .reset_index()
        .sort_values("Order_Count", ascending=False)
    )
    excl_summary["Share_Of_All_Orders"] = excl_summary["Order_Count"] / len(work)
    excl_summary["Target_Positive_Rate"] = np.where(
        excl_summary["Target_Known_Count"] > 0,
        excl_summary["Target_1_Count"] / excl_summary["Target_Known_Count"],
        np.nan,
    )
    excl_summary.to_csv(tbl_dir / "model_population_exclusions.csv", index=False, encoding="utf-8")

    # 3. Prediction cutoff T1 validation table
    cut_rows = [
        ("Total Orders in clean_orders", int(len(work)), "Primary grain order_id"),
        ("Missing order_purchase_timestamp (T0)", int(work["order_purchase_timestamp"].isna().sum()), "Required"),
        ("Missing order_approved_at (T1)", int(work["order_approved_at"].isna().sum()), "Excluded if delivered (14 orders); non-delivered mostly canceled"),
        ("approval_before_purchase (T1 < T0)", int((work["order_approved_at"] < work["order_purchase_timestamp"]).sum()), "Zero violations"),
        ("carrier_before_or_at_T1 (T2 <= T1)", int((work["order_delivered_carrier_date"] <= work["order_approved_at"]).sum()), "Excluded under strict pre-handoff T1 definition"),
        ("delivered_before_or_at_T1 (T3 <= T1)", int((work["order_delivered_customer_date"] <= work["order_approved_at"]).sum()), "Already delivered at T1 — strictly excluded"),
        ("review_answer_before_or_at_T1 (T4 <= T1)", int((work["has_review"] & (work["selected_review_answer_timestamp"] <= work["order_approved_at"])).sum()), "Target already occurred before/at T1 — strictly excluded"),
        ("review_creation_before_or_at_T1", int((work["has_review"] & (work["selected_review_creation_date"] <= work["order_approved_at"])).sum()), "Creation date truncated to 00:00:00 in Olist; answer timestamp verifies response"),
        ("estimated_before_T1", int((work["order_estimated_delivery_date"] < work["order_approved_at"]).sum()), "Retained if eligible; negative remaining promised time captured"),
    ]
    pd.DataFrame(cut_rows, columns=["Check_Item", "Order_Count", "Policy_Note"]).to_csv(
        tbl_dir / "prediction_cutoff_validation.csv", index=False, encoding="utf-8"
    )

    # 4. Target artifacts & label maturity
    eligible_df = work[work["is_model_eligible"]].copy()
    t_dist_rows = []
    for pop_name, sub_df in [("POP_HAS_REVIEW (98,673)", work[work["has_review"]]), ("POP_MODEL_ELIGIBLE_T1", eligible_df)]:
        n_tot = len(sub_df)
        n_pos = int((sub_df["target_low_review"] == 1).sum())
        n_neg = int((sub_df["target_low_review"] == 0).sum())
        ci_l, ci_h = wilson_ci(n_pos, n_tot)
        t_dist_rows.append(
            {
                "Population": pop_name,
                "Order_Count": n_tot,
                "Target_1_Low_Review": n_pos,
                "Target_0_Satisfied": n_neg,
                "Target_Positive_Rate": n_pos / n_tot,
                "CI_95_Low": ci_l,
                "CI_95_High": ci_h,
            }
        )
    pd.DataFrame(t_dist_rows).to_csv(tbl_dir / "target_distribution.csv", index=False, encoding="utf-8")

    # Target conflict audit
    conf_rows = []
    for flag_val, grp in eligible_df.groupby("has_review_binary_conflict"):
        n_g = len(grp)
        n_p = int((grp["target_low_review"] == 1).sum())
        conf_rows.append(
            {
                "has_review_binary_conflict": bool(flag_val),
                "Order_Count": int(n_g),
                "Target_1_Count": n_p,
                "Target_Positive_Rate": n_p / n_g,
                "Policy": "Retained in model population; flag saved in metadata for TASK 09 sensitivity",
            }
        )
    pd.DataFrame(conf_rows).to_csv(tbl_dir / "target_conflict_audit.csv", index=False, encoding="utf-8")

    # Label availability & delay profile
    rev_all = work[work["has_review"]].copy()
    eligible_df["t1_to_label_days"] = (eligible_df["label_available_at"] - eligible_df["prediction_timestamp"]).dt.total_seconds() / 86400.0
    eligible_df["delivery_to_label_days"] = (eligible_df["label_available_at"] - eligible_df["order_delivered_customer_date"]).dt.total_seconds() / 86400.0

    avail_rows = [
        ("Total reviewed orders", int(len(rev_all)), "selected_review_answer_timestamp non-null 100%"),
        ("Answer timestamp < Creation date", int((rev_all["selected_review_answer_timestamp"] < rev_all["selected_review_creation_date"]).sum()), "Verified 0 cases"),
        ("Eligible model orders with T1 < label_available_at", int(len(eligible_df)), "Strictly after T1"),
        ("Eligible orders with T1_to_Label <= 7 days", int((eligible_df["t1_to_label_days"] <= 7).sum()), "Fast responses"),
        ("Eligible orders with T1_to_Label <= 30 days", int((eligible_df["t1_to_label_days"] <= 30).sum()), "30-day maturity"),
        ("Eligible orders with T1_to_Label <= 60 days", int((eligible_df["t1_to_label_days"] <= 60).sum()), "60-day maturity"),
        ("Eligible orders with T1_to_Label > 60 days", int((eligible_df["t1_to_label_days"] > 60).sum()), "Long tail / right-censoring risk at end of dataset"),
    ]
    pd.DataFrame(avail_rows, columns=["Availability_Metric", "Order_Count", "Notes"]).to_csv(
        tbl_dir / "target_label_availability.csv", index=False, encoding="utf-8"
    )

    delay_prof_rows = []
    for col_name, lbl in [("t1_to_label_days", "Days from T1 to label_available_at"), ("delivery_to_label_days", "Days from Delivery T3 to label_available_at")]:
        s = eligible_df[col_name].dropna()
        delay_prof_rows.append(
            {
                "Metric": lbl,
                "Count": int(len(s)),
                "Mean": float(s.mean()),
                "Min": float(s.min()),
                "P10": float(s.quantile(0.10)),
                "P25": float(s.quantile(0.25)),
                "Median_P50": float(s.quantile(0.50)),
                "P75": float(s.quantile(0.75)),
                "P90": float(s.quantile(0.90)),
                "P95": float(s.quantile(0.95)),
                "P99": float(s.quantile(0.99)),
                "Max": float(s.max()),
            }
        )
    pd.DataFrame(delay_prof_rows).to_csv(tbl_dir / "label_delay_profile.csv", index=False, encoding="utf-8")

    # 5. Population Selection Bias Comparison
    bias_slices = [
        ("POP_ALL_ORDERS (99,441)", work),
        ("POP_DELIVERED (96,478)", work[f1]),
        ("POP_MODEL_ELIGIBLE_T1", eligible_df),
        ("Excluded: Carrier <= T1", work[f6 & (~cond_not_carrier_at_t1)]),
        ("Excluded: Delivered <= T1 or Label <= T1", work[f4 & (~f6)]),
        ("Excluded: Missing Review", work[~cond_has_review]),
        ("Excluded: Canceled", work[work["is_canceled"]]),
        ("Excluded: Other Non-Delivered", work[(~f1) & (~work["is_canceled"])]),
    ]
    bias_rows = []
    for name, sub in bias_slices:
        n_s = len(sub)
        t_known = sub["target_low_review"].dropna()
        bias_rows.append(
            {
                "Cohort": name,
                "Order_Count": int(n_s),
                "Share_Of_All_Orders": n_s / len(work),
                "Target_Known_Count": int(len(t_known)),
                "Target_Positive_Rate": float((t_known == 1).mean()) if len(t_known) > 0 else np.nan,
                "Mean_Price_BRL": float(sub.loc[sub["has_items"], "total_price"].mean()) if sub["has_items"].any() else np.nan,
                "Median_Distance_Km": float(sub["primary_seller_distance_km"].median()) if sub["primary_seller_distance_km"].notna().any() else np.nan,
                "SP_Customer_Share": float((sub["customer_state_clean"] == "SP").mean()) if n_s > 0 else np.nan,
                "Mean_Est_Window_Days": float(sub["estimated_delivery_window_days"].mean()) if n_s > 0 else np.nan,
            }
        )
    pd.DataFrame(bias_rows).to_csv(tbl_dir / "population_bias_comparison.csv", index=False, encoding="utf-8")

    # 6. Save target_definition.json, model_targets.parquet, model_eligibility.parquet
    target_def = {
        "target_column": "target_low_review",
        "positive_rule": "review_score in [1, 2] -> 1",
        "negative_rule": "review_score in [3, 4, 5] -> 0",
        "missing_or_invalid_rule": "NA (excluded from supervised training/eval, never coerced)",
        "review_selection_rule": "Latest review per DEC-006 (review_creation_date, review_answer_timestamp, review_id)",
        "label_available_at": "selected_review_answer_timestamp",
        "proxy_disclaimer": "review_score <= 2 is an observed negative experience signal, NOT verified physical return/refund.",
        "model_eligible_count": int(len(eligible_df)),
        "model_eligible_positive_count": int((eligible_df["target_low_review"] == 1).sum()),
        "model_eligible_positive_rate": round(float((eligible_df["target_low_review"] == 1).mean()), 6),
    }
    (meta_dir / "target_definition.json").write_text(json.dumps(target_def, indent=2, ensure_ascii=False), encoding="utf-8")

    # Save parquet outputs (preserving deterministic purchase/approval order)
    elig_out = work[
        [
            "order_id",
            "order_purchase_timestamp",
            "prediction_timestamp",
            "label_available_at",
            "order_status",
            "is_delivered",
            "has_review",
            "has_multi_review",
            "has_review_binary_conflict",
            "target_low_review",
            "is_model_eligible",
            "exclusion_reason",
        ]
    ].copy()
    elig_out.to_parquet(proc_dir / "model_eligibility.parquet", index=False)

    targets_out = work.loc[
        work["is_model_eligible"],
        [
            "order_id",
            "order_purchase_timestamp",
            "prediction_timestamp",
            "label_available_at",
            "review_score",
            "target_low_review",
            "has_multi_review",
            "has_review_score_conflict",
            "has_review_binary_conflict",
            "primary_seller_id",
            "primary_seller_state",
            "customer_state_clean",
            "is_multi_seller",
        ],
    ].sort_values(["prediction_timestamp", "order_id"]).reset_index(drop=True)
    targets_out.to_parquet(proc_dir / "model_targets.parquet", index=False)

    return {
        "work_df": work,
        "eligible_targets": targets_out,
        "funnel_df": funnel_df,
        "target_def": target_def,
    }
