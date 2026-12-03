"""Snapshot Assumption Audit & Fixed-Model Conditional Feature Sensitivity (TASK 09.15)."""

from __future__ import annotations

import joblib
import numpy as np
import pandas as pd

from src.evaluation.frozen_prediction_loader import load_verified_error_population
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_snapshot_assumption_sensitivity() -> dict[str, pd.DataFrame]:
    """Audit conditional T1 snapshot features and measure fixed-model score sensitivity under valid missingness."""
    adv_cfg = load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]
    locked_thr = float(adv_cfg["locked_threshold"])

    # 1. Exact registry audit from feature_availability_registry_v2.csv
    reg = pd.read_csv(resolve_project_path("data/metadata/feature_availability_registry_v2.csv"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    set_a_cols = [c for c in fa.columns if c != "order_id"]
    cond_a = reg[reg["Feature_Name"].isin(set_a_cols)].copy()
    audit_df = cond_a[
        [
            "Feature_Name", "Source_Table", "Earliest_Availability",
            "Availability_At_T1", "Leakage_Risk", "Inference_Availability",
            "Final_Status", "Reason",
        ]
    ].copy()
    audit_df["Snapshot_Dependent"] = audit_df["Availability_At_T1"] == "YES_WITH_SNAPSHOT_ASSUMPTION"

    # 2. Fixed-Model Sensitivity (Zero retrain; valid missing policy matching training preprocessing)
    pipe = joblib.load(resolve_project_path("models/main_model/main_model.joblib"))
    err_df = load_verified_error_population()
    test_fa = err_df[["order_id", "y_true", "Y_Score_Main", "Y_Pred_Main_OptF1"]].merge(
        fa, on="order_id", how="left", validate="one_to_one"
    )
    yt = test_fa["y_true"].to_numpy(dtype="int64")
    base_scores = test_fa["Y_Score_Main"].to_numpy(dtype="float64")
    base_preds = test_fa["Y_Pred_Main_OptF1"].to_numpy(dtype="int64")
    X_base = test_fa[set_a_cols].copy()

    def _eval_scenario(sc_id: str, sc_name: str, X_mod: pd.DataFrame, cols_changed: list[str], note: str) -> dict:
        X_in = prepare_X_for_sklearn(X_mod, set_a_cols)
        sc_scores = extract_positive_proba(pipe, X_in, positive_label=1)
        sc_preds = (sc_scores >= locked_thr).astype("int64")
        abs_diff = np.abs(sc_scores - base_scores)
        pm = compute_probability_metrics(yt, sc_scores)
        return {
            "Scenario_ID": sc_id,
            "Scenario_Name": sc_name,
            "Methodology": "FIXED_MODEL_MASKING_NO_RETRAIN (NOT confirmatory ablation)",
            "Affected_Feature_Count": len(cols_changed),
            "Affected_Features": ", ".join(cols_changed[:10]) + ("..." if len(cols_changed) > 10 else ""),
            "Mean_Abs_Score_Change": float(np.mean(abs_diff)),
            "Median_Abs_Score_Change": float(np.median(abs_diff)),
            "P95_Abs_Score_Change": float(np.quantile(abs_diff, 0.95)),
            "Max_Abs_Score_Change": float(np.max(abs_diff)),
            "Alert_Flip_Count": int(np.sum(sc_preds != base_preds)),
            "Alert_Flip_Rate": float(np.mean(sc_preds != base_preds)),
            "Pos_to_Neg_Flips": int(np.sum((base_preds == 1) & (sc_preds == 0))),
            "Neg_to_Pos_Flips": int(np.sum((base_preds == 0) & (sc_preds == 1))),
            "Scenario_AP": float(pm["average_precision"]),
            "Scenario_ROC_AUC": float(pm["roc_auc"]),
            "Scenario_Brier": float(pm["brier_score"]),
            "Epistemic_Status": "POST_HOC_EXPLORATORY",
            "Out_Of_Distribution_Caveat": note,
        }

    sens_rows = []
    # Scenario A: Product physical dimension/weight snapshot unavailable at T1 -> valid missingness + derived coverage=0
    X_w = X_base.copy()
    w_cols = ["total_product_weight_g", "max_product_weight_g", "total_product_volume_cm3", "max_product_volume_cm3",
              "valid_weight_item_count", "missing_weight_item_count", "zero_weight_item_count",
              "valid_volume_item_count", "missing_volume_item_count", "weight_coverage_rate",
              "volume_coverage_rate", "has_complete_weight", "has_complete_volume", "missing_weight_flag", "missing_volume_flag"]
    for c in ["total_product_weight_g", "max_product_weight_g", "total_product_volume_cm3", "max_product_volume_cm3"]:
        if c in X_w:
            X_w[c] = np.nan
    for c in ["weight_coverage_rate", "volume_coverage_rate", "has_complete_weight", "has_complete_volume", "valid_weight_item_count", "valid_volume_item_count"]:
        if c in X_w:
            X_w[c] = 0
    for c in ["missing_weight_flag", "missing_volume_flag"]:
        if c in X_w:
            X_w[c] = 1
    sens_rows.append(_eval_scenario("SNAP_01_PRODUCT_DIM_UNAVAILABLE", "Mask Product Weight/Volume Snapshot -> Consistent Missing Policy", X_w, w_cols, "Valid missing-value representation under TREE_PREPROCESSOR median fallback"))

    # Scenario B: Geolocation Haversine distance lookup unavailable -> NaN distance + missing_distance_flag=1
    X_g = X_base.copy()
    g_cols = ["primary_seller_distance_km", "mean_seller_customer_distance_km", "min_seller_customer_distance_km",
              "max_seller_customer_distance_km", "mean_unique_seller_distance_km", "valid_distance_item_count",
              "missing_distance_item_count", "missing_distance_flag", "customer_has_valid_geo", "customer_geo_high_dispersion"]
    for c in ["primary_seller_distance_km", "mean_seller_customer_distance_km", "min_seller_customer_distance_km", "max_seller_customer_distance_km", "mean_unique_seller_distance_km"]:
        if c in X_g:
            X_g[c] = np.nan
    if "valid_distance_item_count" in X_g:
        X_g["valid_distance_item_count"] = 0
    if "missing_distance_item_count" in X_g:
        X_g["missing_distance_item_count"] = X_g["n_items"]
    for c in ["missing_distance_flag"]:
        if c in X_g:
            X_g[c] = 1
    for c in ["customer_has_valid_geo", "customer_geo_high_dispersion"]:
        if c in X_g:
            X_g[c] = 0
    sens_rows.append(_eval_scenario("SNAP_02_GEO_DISTANCE_UNAVAILABLE", "Mask Customer/Seller Geo Distance Lookup -> Consistent Missing Flag", X_g, g_cols, "Masks static ZIP geolocation lookup dependence"))

    # Scenario C: Category taxonomy unavailable -> '__MISSING__' / unknown category
    X_c = X_base.copy()
    if "primary_category_english" in X_c:
        X_c["primary_category_english"] = "unknown"
    sens_rows.append(_eval_scenario("SNAP_03_CATEGORY_UNKNOWN", "Mask Product Category to 'unknown'", X_c, ["primary_category_english"], "Simulates missing catalog category taxonomy at T1"))

    # Scenario D: Payment snapshot summary masked (keeping total_payment_value missing via pipeline imputer)
    X_pay = X_base.copy()
    pay_cols = ["total_payment_value", "payment_count", "n_distinct_payment_types", "max_payment_installments", "has_voucher", "is_multi_payment_type", "primary_payment_type"]
    for c in ["total_payment_value", "payment_count", "n_distinct_payment_types", "max_payment_installments"]:
        if c in X_pay:
            X_pay[c] = np.nan
    for c in ["has_voucher", "is_multi_payment_type"]:
        if c in X_pay:
            X_pay[c] = 0
    if "primary_payment_type" in X_pay:
        X_pay["primary_payment_type"] = "__MISSING__"
    sens_rows.append(_eval_scenario("SNAP_04_PAYMENT_DETAIL_UNAVAILABLE", "Mask Payment Detail Snapshot -> Imputer Fallback", X_pay, pay_cols, "Fixed-model OOD masking; NOT equivalent to retraining without payment features"))

    sens_df = pd.DataFrame(sens_rows)
    resolve_project_path("artifacts/sensitivity").mkdir(parents=True, exist_ok=True)
    audit_df.to_csv(resolve_project_path("artifacts/sensitivity/snapshot_assumption_audit.csv"), index=False, encoding="utf-8")
    sens_df.to_csv(resolve_project_path("artifacts/sensitivity/snapshot_sensitivity_results.csv"), index=False, encoding="utf-8")
    return {"audit": audit_df, "results": sens_df}
