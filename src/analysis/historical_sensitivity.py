"""Rolling As-of History vs Frozen History Sensitivity Analysis (TASK 09.16)."""

from __future__ import annotations

import json
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.feature_engineering.historical_events import build_historical_event_store
from src.feature_engineering.point_in_time import compute_point_in_time_historical_features
from src.preprocessing.feature_schema import get_feature_columns_for_set, prepare_X_for_sklearn
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def run_rolling_vs_frozen_history_sensitivity() -> dict[str, pd.DataFrame]:
    """Compare Rolling As-of vs Frozen History (events <= end of Effective Validation) cleanly on Test."""
    sens_cfg = load_yaml_config("configs/sensitivity_config.yaml")["sensitivity"]
    freeze_cutoff = pd.Timestamp(sens_cfg["historical_freeze_sensitivity"]["freeze_cutoff_timestamp"])
    abl_lock = json.loads(resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8"))

    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    seller_bridge = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    fb_roll = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))

    test_ids = split_reg.loc[split_reg["nominal_split"] == "Test", "order_id"].astype(str).tolist()
    test_orders = clean_orders[clean_orders["order_id"].isin(test_ids)].copy()
    test_base = (
        split_reg[split_reg["nominal_split"] == "Test"][["order_id", "prediction_timestamp"]]
        .merge(tgts[["order_id", "target_low_review"]], on="order_id", how="left", validate="one_to_one")
        .merge(fb_roll, on="order_id", how="left", validate="one_to_one")
    )
    all_b_cols = [c for c in fb_roll.columns if c != "order_id"]

    # Build strict frozen event store (< freeze_cutoff = max Validation.prediction_timestamp = 2018-06-19 08:36:58)
    raw_store = build_historical_event_store(clean_orders, seller_bridge)
    frozen_store = {k: ev[pd.to_datetime(ev["Available_At"]) <= freeze_cutoff].copy() for k, ev in raw_store.items()}
    pit_frozen = compute_point_in_time_historical_features(test_orders, seller_bridge, frozen_store, low_history_threshold=5)

    sh_f = pit_frozen["seller_features"].set_index("order_id")
    rh_f = pit_frozen["route_features"].set_index("order_id")

    test_frozen_b = test_base.copy()
    for c in sh_f.columns:
        if c in test_frozen_b.columns:
            test_frozen_b[c] = test_frozen_b["order_id"].map(sh_f[c])
    for c in rh_f.columns:
        if c in test_frozen_b.columns:
            test_frozen_b[c] = test_frozen_b["order_id"].map(rh_f[c])

    # Quantify historical coverage degradation under Frozen History
    roll_scols = float((test_base["seller_cold_start_flag"] == 1).mean())
    froz_scols = float((test_frozen_b["seller_cold_start_flag"] == 1).mean())
    roll_rcols = float((test_base["route_cold_start_flag"] == 1).mean())
    froz_rcols = float((test_frozen_b["route_cold_start_flag"] == 1).mean())

    yt = test_base["target_low_review"].to_numpy(dtype="int64")
    sens_pred_dir = resolve_project_path("artifacts/sensitivity/frozen_history_predictions")
    sens_pred_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    man_rows = []
    for var in ["A", "B1", "B2", "B3"]:
        v_info = abl_lock["variants"][var]
        mid = v_info["Model_ID"]
        thr = float(v_info["Locked_Opt_Threshold"])
        pipe = joblib.load(resolve_project_path(v_info["Pipeline_Path"]))
        cols = get_feature_columns_for_set(all_b_cols, var)

        # Rolling prediction (read-only canonical TASK 08 parquet)
        canon_df = pd.read_parquet(resolve_project_path(f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet"))
        s_roll = canon_df["Y_Score"].to_numpy(dtype="float64")
        p_roll = canon_df["Y_Pred_OptF1"].to_numpy(dtype="int64")
        pm_roll = compute_probability_metrics(yt, s_roll)
        tm_roll = compute_threshold_metrics(yt, s_roll, threshold=thr)

        # Frozen History prediction (strictly separate sensitivity artifact)
        X_froz = prepare_X_for_sklearn(test_frozen_b, cols)
        s_froz = extract_positive_proba(pipe, X_froz, positive_label=1)
        p_froz = (s_froz >= thr).astype("int64")
        pm_froz = compute_probability_metrics(yt, s_froz)
        tm_froz = compute_threshold_metrics(yt, s_froz, threshold=thr)

        sens_out = pd.DataFrame(
            {
                "order_id": test_base["order_id"].astype(str),
                "prediction_timestamp": test_base["prediction_timestamp"],
                "y_true": yt,
                "Y_Score_Rolling": s_roll,
                "Y_Score_Frozen_History": s_froz,
                "Delta_Score": s_froz - s_roll,
                "Y_Pred_Rolling": p_roll,
                "Y_Pred_Frozen_History": p_froz,
            }
        )
        out_pq = sens_pred_dir / f"{mid}_frozen_history_sensitivity.parquet"
        sens_out.to_parquet(out_pq, index=False)

        man_rows.append(
            {
                "Sensitivity_Artifact_ID": f"HIST_FROZEN_{var}",
                "Model_ID": mid,
                "Relative_Path": f"artifacts/sensitivity/frozen_history_predictions/{out_pq.name}",
                "Freeze_Cutoff": str(freeze_cutoff),
                "SHA256": compute_sha256(out_pq),
                "Size_Bytes": int(out_pq.stat().st_size),
                "Notes": "Separate sensitivity prediction; canonical predictions untouched",
            }
        )

        rows.append(
            {
                "Ablation_Variant": var,
                "Model_ID": mid,
                "Freeze_Cutoff": str(freeze_cutoff),
                "Rolling_Seller_ColdStart_Rate": roll_scols,
                "Frozen_Seller_ColdStart_Rate": froz_scols,
                "Rolling_Route_ColdStart_Rate": roll_rcols,
                "Frozen_Route_ColdStart_Rate": froz_rcols,
                "AP_Rolling": float(pm_roll["average_precision"]),
                "AP_Frozen_History": float(pm_froz["average_precision"]),
                "Delta_AP_Frozen_Minus_Rolling": float(pm_froz["average_precision"] - pm_roll["average_precision"]),
                "ROC_Rolling": float(pm_roll["roc_auc"]),
                "ROC_Frozen_History": float(pm_froz["roc_auc"]),
                "Brier_Rolling": float(pm_roll["brier_score"]),
                "Brier_Frozen_History": float(pm_froz["brier_score"]),
                "F1_Rolling": float(tm_roll["f1_positive"]),
                "F1_Frozen_History": float(tm_froz["f1_positive"]),
                "Alert_Rate_Rolling": float(p_roll.mean()),
                "Alert_Rate_Frozen": float(p_froz.mean()),
                "Max_Abs_Score_Diff": float(np.max(np.abs(s_froz - s_roll))),
                "Alert_Flip_Rate": float(np.mean(p_froz != p_roll)),
                "Epistemic_Status": "PRE_REGISTERED_DESCRIPTIVE",
                "Note": "Negative-control: Variant A ignores historical features -> Max_Abs_Score_Diff < 1e-12" if var == "A" else "History frozen at end of Validation",
            }
        )

    pol_df = pd.DataFrame(rows)
    man_df = pd.DataFrame(man_rows)
    pol_df.to_csv(resolve_project_path("artifacts/sensitivity/history_policy_sensitivity.csv"), index=False, encoding="utf-8")
    man_df.to_csv(resolve_project_path("artifacts/sensitivity/sensitivity_prediction_manifest.csv"), index=False, encoding="utf-8")
    return {"policy": pol_df, "manifest": man_df}
