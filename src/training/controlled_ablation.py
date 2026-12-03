"""Pre-Test Controlled Ablation A/B1/B2/B3 Preparation & Lock for EXP-PROP-02 (TASK 08.5 / DEC-040 / W47)."""

from __future__ import annotations

import hashlib
import json
import shutil
import time
from datetime import datetime
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.model_evaluator import evaluate_binary_classifier
from src.evaluation.threshold_selection import search_optimal_threshold_f1
from src.preprocessing.feature_schema import get_feature_columns_for_set, prepare_X_for_sklearn
from src.preprocessing.pipeline_factory import build_model_pipeline
from src.training.dataset_loader import load_experimental_data
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path
from src.utils.resource_monitor import ResourceMonitor


def prepare_and_lock_controlled_ablation() -> dict[str, Any]:
    """Verify A/B3 reuse parity and fit B1 (82) & B2 (77) strictly on Effective Train BEFORE Test unlock."""
    fe_cfg = load_yaml_config("configs/final_evaluation_config.yaml")["final_evaluation"]
    abl_cfg = fe_cfg["controlled_ablation"]
    fixed_hp = dict(abl_cfg["fixed_hyperparameters"])

    # 1. Verify exact parameter/seed/weighting match for A & B3 reuse (no redundant refit!)
    meta_a = json.loads(
        resolve_project_path("models/trained/random_forest/feature_set_a/after_tuning/model_metadata.json").read_text(encoding="utf-8")
    )
    meta_b3 = json.loads(
        resolve_project_path("models/trained/random_forest/feature_set_b/after_tuning/model_metadata.json").read_text(encoding="utf-8")
    )
    for tag, m in [("A", meta_a), ("B3", meta_b3)]:
        if m["Hyperparameters"] != fixed_hp or m["Weighting_Mode"] != "unweighted" or int(m["Random_Seed"]) != 42:
            raise RuntimeError(f"Hyperparameter parity check failed for reused RF {tag}: {m['Hyperparameters']} != {fixed_hp}")

    # 2. Load Train & Validation ONLY (allow_test=False) and apply exact DEC-023 Label Availability Purging
    data_b = load_experimental_data("B", allow_test=False, task_id="TASK_08")
    X_raw_b = data_b["X"]
    y_all = data_b["y"]
    meta_df = data_b["metadata"]
    all_b_cols = data_b["feature_names"]
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))

    val_cutoff = pd.Timestamp(split_reg.loc[split_reg["nominal_split"] == "Validation", "prediction_timestamp"].max())

    eff_tr_mask = meta_df["Eligible_For_Train_Fit"].astype(bool)
    eff_val_mask = meta_df["Eligible_For_Validation_Selection"].astype(bool)
    if int(eff_tr_mask.sum()) != 62654 or int(eff_val_mask.sum()) != 11560:
        raise RuntimeError(f"Unexpected Effective Train/Val sizes: {eff_tr_mask.sum()}, {eff_val_mask.sum()}")

    # Align order of Effective Validation with frozen predictions
    ref_val_df = pd.read_parquet(
        resolve_project_path("artifacts/predictions/trained/random_forest_a_after_tuning_val_predictions.parquet")
    )
    y_tr_eff = y_all.loc[eff_tr_mask].to_numpy(dtype="int64")
    val_meta_eff = meta_df.loc[eff_val_mask].copy()
    val_order = (
        ref_val_df[["Order_ID"]]
        .merge(val_meta_eff[["order_id"]].rename(columns={"order_id": "Order_ID"}).reset_index(), on="Order_ID", how="left", validate="one_to_one")
    )
    val_idx_ordered = val_order["index"].to_numpy()
    y_val_eff = y_all.loc[val_idx_ordered].to_numpy(dtype="int64")
    if not np.array_equal(y_val_eff, ref_val_df["Y_True"].to_numpy(dtype="int64")):
        raise RuntimeError("Effective Validation target ordering mismatch")

    exp_dir = resolve_project_path("models/experiments/exp_prop_02")
    exp_dir.mkdir(parents=True, exist_ok=True)
    pred_exp_dir = resolve_project_path("artifacts/predictions/experiments")
    pred_exp_dir.mkdir(parents=True, exist_ok=True)
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    met_dir.mkdir(parents=True, exist_ok=True)

    # Copy A & B3 pipelines or record canonical reuse pointers + build B1 & B2 cleanly
    thr_reg = pd.read_csv(resolve_project_path("artifacts/metrics/candidate_threshold_registry.csv")).set_index("Model_ID")
    val_summary_rows = []
    variants_lock: dict[str, Any] = {}

    for variant in ["A", "B1", "B2", "B3"]:
        feat_cols = get_feature_columns_for_set(all_b_cols, variant)
        expected_n = int(abl_cfg["variants"][variant]["feature_count"])
        if len(feat_cols) != expected_n:
            raise RuntimeError(f"Ablation {variant} expected {expected_n} features, got {len(feat_cols)}")

        if variant in ("A", "B3"):
            src_id = "random_forest_a_after_tuning" if variant == "A" else "random_forest_b_after_tuning"
            src_sub = "feature_set_a" if variant == "A" else "feature_set_b"
            pipe_path = resolve_project_path(f"models/trained/random_forest/{src_sub}/after_tuning/pipeline.joblib")
            src_meta = meta_a if variant == "A" else meta_b3
            opt_thr = float(thr_reg.loc[src_id, "Optimized_Threshold"])
            val_df = pd.read_parquet(resolve_project_path(f"artifacts/predictions/trained/{src_id}_val_predictions.parquet"))
            val_scores = val_df["Y_Score"].to_numpy(dtype="float64")
            fit_sec = float(src_meta["Fit_Runtime_Sec"])
            peak_rss = float(pd.read_csv(resolve_project_path("artifacts/metrics/trained/candidate_runtime_metrics.csv")).set_index("Model_ID").loc[src_id, "Peak_RSS_MB"])
            tf_count = 563 if variant == "A" else 590
            size_bytes = int(pipe_path.stat().st_size)
            pipe_sha = compute_sha256(pipe_path)
            reload_diff = float(pd.read_csv(resolve_project_path("artifacts/metrics/trained/serialization_reload_validation.csv")).set_index("model_id").loc[src_id, "reload_max_abs_diff"])
            source_mode = "REUSED_FROM_TASK_07_EXACT_MATCH"
        else:
            model_id = f"exp02_ablation_rf_{variant.lower()}"
            var_dir = exp_dir / f"ablation_{variant.lower()}"
            var_dir.mkdir(parents=True, exist_ok=True)
            pipe_path = var_dir / "pipeline.joblib"

            X_tr = prepare_X_for_sklearn(X_raw_b.loc[eff_tr_mask], feat_cols)
            X_val = prepare_X_for_sklearn(X_raw_b.loc[val_idx_ordered], feat_cols)

            pipe = build_model_pipeline("random_forest", variant, all_b_cols, **fixed_hp)
            mon = ResourceMonitor(track_tracemalloc=True)
            mon.start()
            t0 = time.perf_counter()
            pipe.fit(X_tr, y_tr_eff)
            fit_sec = float(time.perf_counter() - t0)
            mon.record_stage("fit", fit_sec)

            t1 = time.perf_counter()
            val_scores = extract_positive_proba(pipe, X_val, positive_label=1)
            pred_sec = float(time.perf_counter() - t1)
            mon.record_stage("predict_val", pred_sec)
            res_rep = mon.finish()
            peak_rss = float(res_rep["peak_rss_mb"])

            joblib.dump(pipe, pipe_path)
            size_bytes = int(pipe_path.stat().st_size)
            pipe_sha = compute_sha256(pipe_path)

            reloaded = joblib.load(pipe_path)
            reload_scores = extract_positive_proba(reloaded, X_val, positive_label=1)
            reload_diff = float(np.max(np.abs(reload_scores - val_scores)))
            if reload_diff >= 1e-12:
                raise RuntimeError(f"Reload parity failed for {model_id}: {reload_diff}")

            tf_names = reloaded.named_steps["preprocessor"].get_feature_names_out().tolist()
            tf_count = len(tf_names)
            thr_res = search_optimal_threshold_f1(y_val_eff, val_scores)
            opt_thr = float(thr_res["best_threshold"])

            # Persist Effective Validation predictions + metadata for this pre-Test ablation variant
            pd.DataFrame(
                {
                    "order_id": ref_val_df["Order_ID"].astype(str),
                    "y_true": y_val_eff,
                    "Y_Score": val_scores,
                    "Y_Pred_Ref050": (val_scores >= 0.50).astype("int64"),
                    "Y_Pred_OptF1": (val_scores >= opt_thr).astype("int64"),
                }
            ).to_parquet(pred_exp_dir / f"{model_id}_val_predictions.parquet", index=False)

            schema_obj = {
                "variant": variant,
                "n_input_features": len(feat_cols),
                "input_features": feat_cols,
                "n_transformed_features": tf_count,
            }
            (var_dir / "feature_schema.json").write_text(json.dumps(schema_obj, indent=2), encoding="utf-8")
            meta_var = {
                "Model_ID": model_id,
                "Variant": variant,
                "Hyperparameters": fixed_hp,
                "Training_Population": "Effective Train (62,654 orders)",
                "Locked_Threshold": opt_thr,
                "Fit_Runtime_Sec": fit_sec,
                "Peak_RSS_MB": peak_rss,
                "Model_Size_Bytes": size_bytes,
                "SHA256": pipe_sha,
                "Reload_Max_Abs_Diff": reload_diff,
                "Created_At": datetime.now().isoformat(timespec="seconds"),
            }
            (var_dir / "model_metadata.json").write_text(json.dumps(meta_var, indent=2), encoding="utf-8")
            source_mode = "FITTED_IN_TASK_08_BEFORE_TEST_UNLOCK"

        ev_opt = evaluate_binary_classifier(
            y_val_eff,
            val_scores,
            experiment_id=f"EXP02_PRETEST_{variant}_OPT",
            model_id=abl_cfg["variants"][variant]["source_model_id"],
            model_name=f"EXP02 RF {variant}",
            model_family="random_forest",
            feature_set=variant,
            evaluation_population="Effective Validation",
            evaluation_cutoff=str(val_cutoff),
            threshold_protocol="opt_f1_positive",
            threshold=opt_thr,
            fit_time_sec=fit_sec,
            model_size_bytes=size_bytes,
            peak_rss_mb=peak_rss,
            n_input_features=len(feat_cols),
            n_transformed_features=tf_count,
            source_artifact=str(pipe_path.relative_to(resolve_project_path("."))).replace("\\", "/"),
        )["summary"]

        val_summary_rows.append(
            {
                "Ablation_Variant": variant,
                "Model_ID": abl_cfg["variants"][variant]["source_model_id"],
                "Source_Mode": source_mode,
                "N_Input_Features": len(feat_cols),
                "N_Transformed_Features": tf_count,
                "Locked_Opt_Threshold": opt_thr,
                "Val_AP": ev_opt["average_precision"],
                "Val_ROC_AUC": ev_opt["roc_auc"],
                "Val_Brier_Score": ev_opt["brier_score"],
                "Val_Opt_F1_Pos": ev_opt["f1_positive"],
                "Val_Opt_Recall_Pos": ev_opt["recall_positive"],
                "Val_Opt_Precision_Pos": ev_opt["precision_positive"],
                "Fit_Time_Sec": fit_sec,
                "Model_Size_Bytes": size_bytes,
                "Pipeline_Path": str(pipe_path.relative_to(resolve_project_path("."))).replace("\\", "/"),
                "Pipeline_SHA256": pipe_sha,
                "Reload_Max_Abs_Diff": reload_diff,
            }
        )
        variants_lock[variant] = val_summary_rows[-1]

    pd.DataFrame(val_summary_rows).to_csv(met_dir / "controlled_ablation_validation_summary.csv", index=False, encoding="utf-8")

    lock_payload = {
        "protocol_id": "EXP-PROP-02",
        "dec_reference": "DEC-040",
        "lock_status": "LOCKED_BEFORE_TEST_UNLOCK",
        "base_model_id": "random_forest_a_after_tuning",
        "base_candidate_id": "RAND_A_19_4a7180",
        "fixed_hyperparameters": fixed_hp,
        "training_population": "Effective Train (62,654)",
        "threshold_selection_population": "Effective Validation (11,560)",
        "variants": variants_lock,
        "locked_at": datetime.now().isoformat(timespec="seconds"),
    }
    lock_json_p = exp_dir / "controlled_ablation_lock.json"
    lock_json_p.write_text(json.dumps(lock_payload, indent=2), encoding="utf-8")
    return lock_payload
