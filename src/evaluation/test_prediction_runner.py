"""Two-Stage Frozen Test Prediction Runner & Error-Analysis Population Export (TASK 08.9 / DEC-039..041)."""

from __future__ import annotations

import json
import time
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.test_access_guard import (
    load_locked_test_features_only,
    load_locked_test_target_for_frozen_eval,
)
from src.preprocessing.feature_schema import get_feature_columns_for_set, prepare_X_for_sklearn
from src.utils.paths import resolve_project_path
from src.utils.resource_monitor import ResourceMonitor


def run_stage_a_frozen_test_predictions() -> dict[str, Any]:
    """Stage A: Load Test features ONLY, generate & freeze Test probabilities for all 19 locked pipelines."""
    test_pkg = load_locked_test_features_only()
    order_ids = test_pkg["order_ids"]
    pred_ts = test_pkg["prediction_timestamps"]
    X_all_b = test_pkg["X_test_all_b"]
    all_b_cols = test_pkg["all_b_cols"]

    reg_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")
    pred_dir.mkdir(parents=True, exist_ok=True)
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    met_dir.mkdir(parents=True, exist_ok=True)

    # Precompute prepared DataFrames per feature set (A, B, B1, B2)
    prepared_cache: dict[str, pd.DataFrame] = {}
    for fs in ["A", "B", "B1", "B2"]:
        cols = get_feature_columns_for_set(all_b_cols, fs)
        prepared_cache[fs] = prepare_X_for_sklearn(X_all_b, cols)

    runtime_rows = []
    frozen_scores: dict[str, np.ndarray] = {}
    for _, r in reg_df.iterrows():
        mid = str(r["Model_ID"])
        fs_raw = str(r["Feature_Set"])
        fs_key = "A" if fs_raw in ("A", "A_B_INVARIANT") else fs_raw
        X_in = prepared_cache[fs_key]
        opt_thr = float(r["Locked_Opt_Threshold"])

        mon = ResourceMonitor(track_tracemalloc=True)
        mon.start()
        t0 = time.perf_counter()
        pipe = joblib.load(resolve_project_path(r["Pipeline_Path"]))
        load_sec = float(time.perf_counter() - t0)
        mon.record_stage("load", load_sec)

        t1 = time.perf_counter()
        y_score = extract_positive_proba(pipe, X_in, positive_label=1)
        inf_sec = float(time.perf_counter() - t1)
        mon.record_stage("predict_test", inf_sec)
        res_rep = mon.finish()

        if np.isnan(y_score).any() or np.any(y_score < 0.0) or np.any(y_score > 1.0):
            raise RuntimeError(f"Invalid probability score range in Stage A for {mid}")

        out_df = pd.DataFrame(
            {
                "order_id": order_ids,
                "prediction_timestamp": pred_ts,
                "Y_Score": y_score.astype("float64"),
                "Y_Pred_Ref050": (y_score >= 0.50).astype("int64"),
                "Y_Pred_OptF1": (y_score >= opt_thr).astype("int64"),
            }
        )
        out_df.to_parquet(pred_dir / f"{mid}_test_predictions.parquet", index=False)
        frozen_scores[mid] = y_score

        runtime_rows.append(
            {
                "Model_ID": mid,
                "Model_Family": r["Model_Family"],
                "Feature_Set": r["Feature_Set"],
                "Training_Stage": r["Training_Stage"],
                "N_Test_Orders": len(out_df),
                "Model_Load_Time_Sec": load_sec,
                "Test_Inference_Time_Sec": inf_sec,
                "Test_Throughput_Orders_Per_Sec": len(out_df) / max(inf_sec, 1e-6),
                "Peak_RSS_MB": float(res_rep["peak_rss_mb"]),
                "Pipeline_Size_Bytes": int(resolve_project_path(r["Pipeline_Path"]).stat().st_size),
            }
        )

    # Direct verification that models/main_model/main_model.joblib matches frozen RF A predictions (< 1e-12)
    main_pipe = joblib.load(resolve_project_path("models/main_model/main_model.joblib"))
    main_scores = extract_positive_proba(main_pipe, prepared_cache["A"], positive_label=1)
    main_max_diff = float(np.max(np.abs(main_scores - frozen_scores["random_forest_a_after_tuning"])))
    if main_max_diff >= 1e-12:
        raise RuntimeError(f"Main model Test reload parity failed: {main_max_diff}")

    rt_df = pd.DataFrame(runtime_rows)
    rt_df.to_csv(met_dir / "test_runtime_metrics.csv", index=False, encoding="utf-8")
    return {
        "n_models_predicted": len(runtime_rows),
        "n_test_orders": int(test_pkg["test_count"]),
        "main_model_test_parity_max_diff": main_max_diff,
        "feature_read_timestamp": test_pkg["feature_read_timestamp"],
    }


def run_stage_b_attach_target_and_export_frozen() -> dict[str, Any]:
    """Stage B: Join y_true onto frozen Stage A predictions and export paired EXP-02 & Error-Analysis tables."""
    test_tgt = load_locked_test_target_for_frozen_eval()
    reg_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")

    wide_df = test_tgt[
        ["order_id", "prediction_timestamp", "target_low_review", "review_score", "has_review_binary_conflict", "label_available_at"]
    ].rename(columns={"target_low_review": "y_true"}).copy()

    exp02_df = wide_df[["order_id", "prediction_timestamp", "y_true", "has_review_binary_conflict"]].copy()
    exp02_models = set(reg_df.loc[reg_df["Include_In_EXP_PROP_02"] == True, "Model_ID"]) | {
        "logistic_regression_a_after_tuning",
        "logistic_regression_b_after_tuning",
        "decision_tree_a_after_tuning",
        "decision_tree_b_after_tuning",
        "lightgbm_a_after_tuning",
        "lightgbm_b_after_tuning",
    }

    for _, r in reg_df.iterrows():
        mid = str(r["Model_ID"])
        p_path = pred_dir / f"{mid}_test_predictions.parquet"
        p_df = pd.read_parquet(p_path)
        if not p_df["order_id"].astype(str).equals(wide_df["order_id"].astype(str)):
            raise RuntimeError(f"Order alignment mismatch in {mid}")
        p_df["y_true"] = wide_df["y_true"].astype("int64")
        p_df.to_parquet(p_path, index=False)

        wide_df[f"score__{mid}"] = p_df["Y_Score"].to_numpy(dtype="float64")
        wide_df[f"pred_opt__{mid}"] = p_df["Y_Pred_OptF1"].to_numpy(dtype="int64")
        if mid in exp02_models:
            exp02_df[f"score__{mid}"] = p_df["Y_Score"].to_numpy(dtype="float64")
            exp02_df[f"pred_ref050__{mid}"] = p_df["Y_Pred_Ref050"].to_numpy(dtype="int64")
            exp02_df[f"pred_opt__{mid}"] = p_df["Y_Pred_OptF1"].to_numpy(dtype="int64")

    wide_df.to_parquet(pred_dir / "all_models_test_predictions_wide.parquet", index=False)
    exp02_df.to_parquet(pred_dir / "exp02_test_paired_predictions.parquet", index=False)

    # Also build TASK 09 frozen error-analysis population strictly for Main Model + context columns
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    feat_b = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    main_pred = pd.read_parquet(pred_dir / "random_forest_a_after_tuning_test_predictions.parquet")

    ctx_cols = [
        "order_id",
        "customer_state_clean",
        "primary_seller_id",
        "primary_seller_state",
        "route_pair",
        "primary_category_english",
        "primary_payment_type",
        "order_status_clean",
        "is_delivered",
        "is_late",
        "delivery_delay_days",
        "is_multi_seller",
        "missing_distance_flag",
        "missing_weight_flag",
    ]
    ctx_avail = [c for c in ctx_cols if c in clean_orders.columns]
    hist_cols = [
        c
        for c in feat_b.columns
        if c == "order_id"
        or c in (
            "seller_hist_completed_delivery_count",
            "seller_cold_start_flag",
            "route_hist_completed_delivery_count",
            "route_cold_start_flag",
            "promised_lead_time_days",
            "seller_customer_distance_km",
            "total_order_value",
            "total_freight_value",
            "freight_ratio",
        )
    ]

    err_df = (
        main_pred.rename(
            columns={
                "Y_Score": "Y_Score_Main",
                "Y_Pred_Ref050": "Y_Pred_Main_Ref050",
                "Y_Pred_OptF1": "Y_Pred_Main_OptF1",
            }
        )
        .merge(
            wide_df[["order_id", "review_score", "has_review_binary_conflict", "label_available_at"]],
            on="order_id",
            how="left",
            validate="one_to_one",
        )
        .merge(clean_orders[ctx_avail], on="order_id", how="left", validate="one_to_one")
        .merge(feat_b[hist_cols], on="order_id", how="left", validate="one_to_one")
    )
    yt = err_df["y_true"].to_numpy()
    yp = err_df["Y_Pred_Main_OptF1"].to_numpy()
    err_df["Error_Type_OptF1"] = np.where(
        (yt == 1) & (yp == 1),
        "TP",
        np.where((yt == 0) & (yp == 1), "FP", np.where((yt == 1) & (yp == 0), "FN", "TN")),
    )
    err_df["Is_Error_OptF1"] = (yt != yp).astype("int64")

    err_dir = resolve_project_path("artifacts/error_analysis")
    err_dir.mkdir(parents=True, exist_ok=True)
    err_df.to_parquet(err_dir / "main_model_test_error_population.parquet", index=False)

    return {
        "n_test_orders": len(wide_df),
        "test_positive_count": int(wide_df["y_true"].sum()),
        "test_positive_rate": float(wide_df["y_true"].mean()),
        "error_population_path": "artifacts/error_analysis/main_model_test_error_population.parquet",
    }
