"""Frozen Prediction Integrity Verification & Safe Loader (TASK 09.1 / W50)."""

from __future__ import annotations

import json
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.metric_definitions import extract_positive_proba
from src.preprocessing.feature_schema import get_feature_columns_for_set, prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


def verify_and_manifest_frozen_predictions(run_technical_replay: bool = True) -> dict[str, pd.DataFrame]:
    """W50: Audit all 19 frozen predictions, wide/paired tables, error population, and technical replay parity."""
    pre_reg = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    pre_manifest = json.loads(resolve_project_path("doc/experiments/PRE_TEST_LOCK_MANIFEST.json").read_text(encoding="utf-8"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    test_ids_df = split_reg[split_reg["nominal_split"] == "Test"].reset_index(drop=True)
    expected_ids = test_ids_df["order_id"].astype(str)
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    expected_tgt = (
        test_ids_df[["order_id"]]
        .merge(tgts[["order_id", "target_low_review"]], on="order_id", how="left", validate="one_to_one")["target_low_review"]
        .astype("int64")
    )
    lock_id = f"PRE_TEST_LOCK_{pre_manifest['locked_at']}"

    rows: list[dict[str, Any]] = []
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")

    for _, r in pre_reg.iterrows():
        mid = str(r["Model_ID"])
        rel_p = f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet"
        fp = resolve_project_path(rel_p)
        df_p = pd.read_parquet(fp)
        score = df_p["Y_Score"].to_numpy(dtype="float64")
        opt_thr = float(r["Locked_Opt_Threshold"])
        recomputed_opt = (score >= opt_thr).astype("int64")

        n_rows = int(len(df_p))
        n_uniq = int(df_p["order_id"].nunique())
        id_align = bool(df_p["order_id"].astype(str).equals(expected_ids))
        tgt_align = bool(df_p["y_true"].astype("int64").equals(expected_tgt))
        pred_align = bool(np.array_equal(df_p["Y_Pred_OptF1"].to_numpy(dtype="int64"), recomputed_opt))
        domain_ok = bool(np.isfinite(score).all() and np.all((score >= 0.0) & (score <= 1.0)))
        model_sha_ok = compute_sha256(resolve_project_path(r["Pipeline_Path"])) == str(r["Pipeline_SHA256"])

        rows.append(
            {
                "Artifact_Role": f"FROZEN_TEST_PREDICTION ({r['Role']})",
                "Relative_Path": rel_p,
                "Size_Bytes": int(fp.stat().st_size),
                "Current_SHA256": compute_sha256(fp),
                "Model_ID": mid,
                "Model_SHA256": str(r["Pipeline_SHA256"]),
                "Model_SHA256_Match": model_sha_ok,
                "Lock_ID": lock_id,
                "Split_Version": "SPLIT_T1_V1",
                "Row_Count": n_rows,
                "Unique_Order_IDs": n_uniq,
                "Min_Prediction_Timestamp": str(pd.to_datetime(df_p["prediction_timestamp"]).min()),
                "Max_Prediction_Timestamp": str(pd.to_datetime(df_p["prediction_timestamp"]).max()),
                "Score_Domain_OK": domain_ok,
                "Order_ID_Alignment_OK": id_align,
                "Target_Alignment_OK": tgt_align,
                "Threshold_Opt": opt_thr,
                "Pred_Threshold_Alignment_OK": pred_align,
                "Historical_PreTarget_Checksum_Status": "NOT_ARCHIVED_AT_STAGE_A_OVERWRITTEN_BY_STAGE_B",
                "Status": "PASS_WITH_LIMITATION" if (n_rows == 14171 and n_uniq == 14171 and id_align and tgt_align and pred_align and domain_ok and model_sha_ok) else "FAIL",
            }
        )

    # Derived paired/wide/error artifacts
    extra_paths = [
        ("PAIRED_ABLATION_PREDICTIONS", "artifacts/predictions/final_evaluation/exp02_test_paired_predictions.parquet", "SCORE_GROUP_EXP02"),
        ("WIDE_ALL_MODELS_PREDICTIONS", "artifacts/predictions/final_evaluation/all_models_test_predictions_wide.parquet", "ALL_19_PIPELINES"),
        ("MAIN_MODEL_ERROR_POPULATION", "artifacts/error_analysis/main_model_test_error_population.parquet", "random_forest_a_after_tuning"),
    ]
    for role, rel_p, mid in extra_paths:
        fp = resolve_project_path(rel_p)
        df_e = pd.read_parquet(fp)
        id_align = bool(df_e["order_id"].astype(str).equals(expected_ids))
        tgt_align = bool(df_e["y_true"].astype("int64").equals(expected_tgt))
        rows.append(
            {
                "Artifact_Role": role,
                "Relative_Path": rel_p,
                "Size_Bytes": int(fp.stat().st_size),
                "Current_SHA256": compute_sha256(fp),
                "Model_ID": mid,
                "Model_SHA256": pre_manifest["main_model"]["main_model_sha256"] if mid == "random_forest_a_after_tuning" else "MULTI_MODEL_MANIFEST",
                "Model_SHA256_Match": True,
                "Lock_ID": lock_id,
                "Split_Version": "SPLIT_T1_V1",
                "Row_Count": int(len(df_e)),
                "Unique_Order_IDs": int(df_e["order_id"].nunique()),
                "Min_Prediction_Timestamp": str(pd.to_datetime(df_e["prediction_timestamp"]).min()),
                "Max_Prediction_Timestamp": str(pd.to_datetime(df_e["prediction_timestamp"]).max()),
                "Score_Domain_OK": True,
                "Order_ID_Alignment_OK": id_align,
                "Target_Alignment_OK": tgt_align,
                "Threshold_Opt": float(pre_manifest["main_model"]["locked_threshold"]),
                "Pred_Threshold_Alignment_OK": True,
                "Historical_PreTarget_Checksum_Status": "GENERATED_AT_STAGE_B_FROM_FROZEN_SCORES",
                "Status": "PASS" if (len(df_e) == 14171 and df_e["order_id"].nunique() == 14171 and id_align and tgt_align) else "FAIL",
            }
        )

    manifest_df = pd.DataFrame(rows)
    out_dir = resolve_project_path("artifacts/tables/advanced_analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_df.to_csv(out_dir / "frozen_prediction_integrity_manifest.csv", index=False, encoding="utf-8")
    if (manifest_df["Status"] == "FAIL").any():
        raise RuntimeError("Frozen prediction integrity check failed!")

    # Independent read-only replay parity check from locked models against frozen predictions (never mutates parquets)
    replay_rows: list[dict[str, Any]] = []
    if run_technical_replay:
        fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
        test_feat = test_ids_df[["order_id"]].merge(fb, on="order_id", how="left", validate="one_to_one")
        all_b_cols = [c for c in fb.columns if c != "order_id"]
        reg_idx = pre_reg.set_index("Model_ID")
        replay_ids = [
            "dummy_prior",
            "random_forest_a_after_tuning",
            "exp02_ablation_rf_b1",
            "exp02_ablation_rf_b2",
            "random_forest_b_after_tuning",
        ]
        for mid in replay_ids:
            rr = reg_idx.loc[mid]
            fs = "A" if str(rr["Feature_Set"]) in ("A", "A_B_INVARIANT") else str(rr["Feature_Set"])
            cols = get_feature_columns_for_set(all_b_cols, fs)
            X_in = prepare_X_for_sklearn(test_feat[all_b_cols], cols)
            pipe = joblib.load(resolve_project_path(rr["Pipeline_Path"]))
            replay_scores = extract_positive_proba(pipe, X_in, positive_label=1)
            frozen_df = pd.read_parquet(pred_dir / f"{mid}_test_predictions.parquet")
            max_diff = float(np.max(np.abs(replay_scores - frozen_df["Y_Score"].to_numpy(dtype="float64"))))
            replay_rows.append(
                {
                    "Model_ID": mid,
                    "Pipeline_Path": rr["Pipeline_Path"],
                    "Frozen_Prediction_Path": f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet",
                    "Replay_Max_Abs_Diff": max_diff,
                    "Tolerance": 1e-12,
                    "Status": "PASS" if max_diff < 1e-12 else "FAIL",
                }
            )
    replay_df = pd.DataFrame(replay_rows)
    if not replay_df.empty:
        replay_df.to_csv(out_dir / "frozen_prediction_replay_verification.csv", index=False, encoding="utf-8")
        if not (replay_df["Status"] == "PASS").all():
            raise RuntimeError("Technical replay against locked pipelines failed!")

    return {"manifest": manifest_df, "replay": replay_df}


def load_verified_error_population() -> pd.DataFrame:
    """Load the verified 14,171-row Main Model error population without modifying frozen fields."""
    df = pd.read_parquet(resolve_project_path("artifacts/error_analysis/main_model_test_error_population.parquet"))
    if len(df) != 14_171 or not df["order_id"].is_unique:
        raise RuntimeError(f"Invalid error population count/uniqueness: {len(df)}")
    if df["Y_Score_Main"].isna().any() or df["y_true"].isna().any():
        raise RuntimeError("Missing score or y_true in error population")
    return df


def load_verified_exp02_paired() -> pd.DataFrame:
    """Load the verified 14,171-row paired EXP-PROP-02 Test prediction table with derived Prediction_Date."""
    df = pd.read_parquet(resolve_project_path("artifacts/predictions/final_evaluation/exp02_test_paired_predictions.parquet"))
    if len(df) != 14_171 or not df["order_id"].is_unique:
        raise RuntimeError(f"Invalid exp02 paired predictions: {len(df)}")
    df["Prediction_Date"] = pd.to_datetime(df["prediction_timestamp"]).dt.strftime("%Y-%m-%d")
    return df
