"""Fold Data Preparation, Leakage-Free Preprocessor Caching & Trial Fold Execution (TASK 07.11)."""

from __future__ import annotations

import hashlib
import os
import time
import warnings
from typing import Any

import numpy as np
import pandas as pd
import psutil
from sklearn.exceptions import ConvergenceWarning

from src.evaluation.classification_metrics import compute_threshold_metrics
from src.evaluation.metric_definitions import extract_positive_proba
from src.evaluation.probability_evaluation import compute_probability_metrics
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.preprocessing.model_preprocessing import build_preprocessor
from src.preprocessing.pipeline_factory import MODEL_FAMILY_MAP, instantiate_estimator
from src.training.dataset_loader import load_experimental_data
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _ids_hash(arr: np.ndarray) -> str:
    return hashlib.sha256("\n".join(sorted(map(str, arr))).encode("utf-8")).hexdigest()[:16]


def _rss_mb() -> float:
    return psutil.Process(os.getpid()).memory_info().rss / (1024.0 * 1024.0)


def extract_model_complexity_metrics(estimator: Any, model_family: str) -> dict[str, Any]:
    """Extract algorithm-specific fitted complexity & convergence metadata."""
    if model_family == "logistic_regression":
        coef = getattr(estimator, "coef_", np.empty((1, 0)))
        n_iter = getattr(estimator, "n_iter_", np.array([0]))
        return {
            "n_coefficients": int(coef.size),
            "n_nonzero_coefficients": int(np.sum(np.abs(coef) > 1e-12)),
            "n_iter": int(np.max(n_iter)) if len(n_iter) > 0 else 0,
            "tree_depth": np.nan,
            "n_leaves": np.nan,
            "n_nodes": np.nan,
            "n_trees": np.nan,
        }
    if model_family == "decision_tree":
        return {
            "n_coefficients": np.nan,
            "n_nonzero_coefficients": np.nan,
            "n_iter": np.nan,
            "tree_depth": int(estimator.get_depth()),
            "n_leaves": int(estimator.get_n_leaves()),
            "n_nodes": int(estimator.tree_.node_count),
            "n_trees": 1,
        }
    if model_family == "random_forest":
        depths = [t.get_depth() for t in estimator.estimators_]
        leaves = [t.get_n_leaves() for t in estimator.estimators_]
        nodes = [t.tree_.node_count for t in estimator.estimators_]
        return {
            "n_coefficients": np.nan,
            "n_nonzero_coefficients": np.nan,
            "n_iter": np.nan,
            "tree_depth": float(np.mean(depths)),
            "n_leaves": int(np.sum(leaves)),
            "n_nodes": int(np.sum(nodes)),
            "n_trees": int(len(estimator.estimators_)),
        }
    if model_family == "lightgbm":
        booster = estimator.booster_
        return {
            "n_coefficients": np.nan,
            "n_nonzero_coefficients": np.nan,
            "n_iter": int(estimator.n_estimators_),
            "tree_depth": np.nan,
            "n_leaves": np.nan,
            "n_nodes": np.nan,
            "n_trees": int(booster.num_trees()),
        }
    return {}


class FoldContextManager:
    """Manages strict W36-verified Fold & Outer data + safe per-(feature_set, family, fold) preprocessor caching."""

    def __init__(self) -> None:
        self.cv_assign = pd.read_parquet(resolve_project_path("data/processed/splits/cv_fold_assignments.parquet"))
        self.cv_reg = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/cv_fold_registry.csv"))
        self.cv_purge = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/cv_label_purging_summary.csv"))
        self.dummy_cv = pd.read_csv(resolve_project_path("artifacts/metrics/baseline/baseline_cv_fold_metrics.csv")).set_index("Fold_ID")
        self.b_rep = pd.read_csv(resolve_project_path("artifacts/tables/experimental_setup/split_boundary_report.csv"))
        self.c_val = pd.Timestamp(self.b_rep.loc[0, "Right_Min_Timestamp"])
        self.c_test = pd.Timestamp(self.b_rep.loc[1, "Right_Min_Timestamp"])
        self.prep_cfg_hash = hashlib.sha256(
            resolve_project_path("configs/preprocessing_config.yaml").read_bytes()
        ).hexdigest()[:16]

        self.datasets = {
            "A": load_experimental_data("A", allow_test=False, task_id="TASK_07"),
            "B": load_experimental_data("B", allow_test=False, task_id="TASK_07"),
        }
        self._fold_prep_cache: dict[tuple[str, str, int], dict[str, Any]] = {}
        self._outer_prep_cache: dict[tuple[str, str], dict[str, Any]] = {}

    def get_fold_transformed_data(self, feature_set: str, prep_family: str, fold_id: int) -> dict[str, Any]:
        """Return Fold_Train_Effective & Fold_Val_Effective transformed matrices using Fold-Train-only preprocessor."""
        key = (feature_set, prep_family, int(fold_id))
        if key in self._fold_prep_cache:
            return self._fold_prep_cache[key]

        d_obj = self.datasets[feature_set]
        meta = d_obj["metadata"]
        f_reg = self.cv_reg.loc[self.cv_reg["Fold_ID"] == int(fold_id)].iloc[0]
        f_pur = self.cv_purge.loc[self.cv_purge["Fold_ID"] == int(fold_id)].iloc[0]
        f_tr_cut = pd.Timestamp(f_reg["Fold_Train_Cutoff"])

        f_sub = self.cv_assign[self.cv_assign["fold_id"] == int(fold_id)]
        tr_ids = f_sub.loc[f_sub["role"] == "Fold_Train_Effective", "order_id"].astype(str).to_numpy()
        va_ids = f_sub.loc[f_sub["role"] == "Fold_Val_Effective", "order_id"].astype(str).to_numpy()

        idx_by_oid = meta.reset_index().set_index("order_id")
        tr_pos_idx = idx_by_oid.loc[tr_ids, "index"].to_numpy()
        va_pos_idx = idx_by_oid.loc[va_ids, "index"].to_numpy()

        # W36 Strict '<' verification inside fold before fitting!
        tr_meta = meta.iloc[tr_pos_idx]
        va_meta = meta.iloc[va_pos_idx]
        if not (tr_meta["nominal_split"] == "Train").all() or not (va_meta["nominal_split"] == "Train").all():
            raise ValueError(f"Fold {fold_id} contains non-Train records!")
        if not ((tr_meta["prediction_timestamp"] < f_tr_cut).all() and (tr_meta["label_available_at"] < f_tr_cut).all()):
            raise ValueError(f"Fold {fold_id} Train violates strict W36 (< Fold_Train_Cutoff)!")
        if not ((va_meta["prediction_timestamp"] < self.c_val).all() and (va_meta["label_available_at"] < self.c_val).all()):
            raise ValueError(f"Fold {fold_id} Val violates strict W36 (< C_val)!")

        X_tr_raw = prepare_X_for_sklearn(d_obj["X"].iloc[tr_pos_idx], d_obj["feature_names"])
        X_va_raw = prepare_X_for_sklearn(d_obj["X"].iloc[va_pos_idx], d_obj["feature_names"])
        y_tr = d_obj["y"].iloc[tr_pos_idx].to_numpy(dtype="int64")
        y_va = d_obj["y"].iloc[va_pos_idx].to_numpy(dtype="int64")

        t0 = time.perf_counter()
        prep = build_preprocessor(d_obj["feature_names"], model_family=prep_family)
        X_tr_tf = prep.fit_transform(X_tr_raw)
        X_va_tf = prep.transform(X_va_raw)
        prep_sec = time.perf_counter() - t0

        train_hash = _ids_hash(tr_ids)
        cache_key = f"Olist_v2_FE_v1|SPLIT_T1_V1|fold{fold_id}|fs{feature_set}|{prep_family}|{train_hash}|{self.prep_cfg_hash}"

        bundle = {
            "X_tr_tf": X_tr_tf,
            "X_va_tf": X_va_tf,
            "y_tr": y_tr,
            "y_va": y_va,
            "va_order_ids": va_ids,
            "va_timestamps": va_meta["prediction_timestamp"].to_numpy(),
            "prep_time_sec": float(prep_sec),
            "n_input_features": len(d_obj["feature_names"]),
            "n_transformed_features": int(X_tr_tf.shape[1]),
            "cache_key": cache_key,
            "dummy_fold_ap": float(self.dummy_cv.loc[int(fold_id), "Average_Precision"]),
            "train_start": str(f_reg["Train_Start"]),
            "train_end": str(f_reg["Train_End"]),
            "train_cutoff": str(f_reg["Fold_Train_Cutoff"]),
            "val_start": str(f_reg["Val_Start"]),
            "val_end": str(f_reg["Val_End"]),
            "eval_cutoff": str(f_reg["Fold_Eval_Label_Cutoff"]),
            "train_nominal": int(f_pur["Train_Nominal"]),
            "train_effective": int(len(y_tr)),
            "train_purged": int(f_pur["Train_Purged"]),
            "val_nominal": int(f_pur["Val_Nominal"]),
            "val_effective": int(len(y_va)),
            "val_purged": int(f_pur["Val_Purged"]),
            "val_purged_rate": float(f_pur["Val_Purged_Rate"]),
        }
        self._fold_prep_cache[key] = bundle
        return bundle

    def get_outer_raw_splits(self, feature_set: str) -> dict[str, Any]:
        """Return W36-verified raw Effective Train (62,654) & Effective Validation (11,560)."""
        d_obj = self.datasets[feature_set]
        meta = d_obj["metadata"]
        tr_m = meta["Eligible_For_Train_Fit"].to_numpy(dtype=bool)
        va_m = meta["Eligible_For_Validation_Selection"].to_numpy(dtype=bool)

        tr_meta = meta.iloc[tr_m].reset_index(drop=True)
        va_meta = meta.iloc[va_m].reset_index(drop=True)
        if not ((tr_meta["prediction_timestamp"] < self.c_val).all() and (tr_meta["label_available_at"] < self.c_val).all()):
            raise ValueError("Outer Effective Train violates strict W36 (< C_val)!")
        if not ((va_meta["prediction_timestamp"] < self.c_test).all() and (va_meta["label_available_at"] < self.c_test).all()):
            raise ValueError("Outer Effective Validation violates strict W36 (< C_test)!")

        X_tr = prepare_X_for_sklearn(d_obj["X"].iloc[tr_m], d_obj["feature_names"])
        X_va = prepare_X_for_sklearn(d_obj["X"].iloc[va_m], d_obj["feature_names"])
        y_tr = d_obj["y"].iloc[tr_m].to_numpy(dtype="int64")
        y_va = d_obj["y"].iloc[va_m].to_numpy(dtype="int64")

        return {
            "X_tr": X_tr,
            "X_va": X_va,
            "y_tr": y_tr,
            "y_va": y_va,
            "feature_names": d_obj["feature_names"],
            "tr_order_ids": tr_meta["order_id"].to_numpy(),
            "va_order_ids": va_meta["order_id"].to_numpy(),
            "tr_timestamps": tr_meta["prediction_timestamp"].to_numpy(),
            "va_timestamps": va_meta["prediction_timestamp"].to_numpy(),
            "train_id_hash": _ids_hash(tr_meta["order_id"].to_numpy()),
            "c_val": str(self.c_val),
            "c_test": str(self.c_test),
        }


def run_single_fold_evaluation(
    *,
    ctx: FoldContextManager,
    candidate_id: str,
    model_family: str,
    feature_set: str,
    fold_id: int,
    params: dict[str, Any],
    protocol_hash: str,
    model_cfg: dict[str, Any],
    return_oof: bool = False,
) -> dict[str, Any]:
    """Fit fresh estimator on cached Fold-Train-transformed matrix and evaluate on Fold-Val-Effective."""
    prep_fam = MODEL_FAMILY_MAP[model_family]
    fb = ctx.get_fold_transformed_data(feature_set, prep_fam, fold_id)

    est = instantiate_estimator(model_family, model_cfg=model_cfg, **params)
    t_f0 = time.perf_counter()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        est.fit(fb["X_tr_tf"], fb["y_tr"])
    fit_sec = time.perf_counter() - t_f0

    conv_warns = [str(w.message) for w in caught if issubclass(w.category, ConvergenceWarning)]
    other_warns = [str(w.message) for w in caught if not issubclass(w.category, ConvergenceWarning)]

    t_p0 = time.perf_counter()
    y_score = extract_positive_proba(est, fb["X_va_tf"], positive_label=1)
    pred_sec = time.perf_counter() - t_p0

    pm = compute_probability_metrics(fb["y_va"], y_score, positive_label=1)
    tm = compute_threshold_metrics(fb["y_va"], y_score, threshold=0.50, positive_label=1)
    comp = extract_model_complexity_metrics(est, model_family)
    delta_ap = float(pm["average_precision"] - fb["dummy_fold_ap"])
    rel_gain = float(delta_ap / fb["dummy_fold_ap"]) if fb["dummy_fold_ap"] > 0 else np.nan

    row = {
        "Candidate_ID": candidate_id,
        "Model_Family": model_family,
        "Feature_Set": feature_set,
        "Fold_ID": int(fold_id),
        "Protocol_Hash": protocol_hash,
        "Preprocessor_Cache_Key": fb["cache_key"],
        "Status": "COMPLETED",
        "Train_Start": fb["train_start"],
        "Train_End": fb["train_end"],
        "Train_Cutoff": fb["train_cutoff"],
        "Val_Start": fb["val_start"],
        "Val_End": fb["val_end"],
        "Eval_Cutoff": fb["eval_cutoff"],
        "Train_Nominal_Count": fb["train_nominal"],
        "Train_Effective_Count": fb["train_effective"],
        "Train_Purged_Count": fb["train_purged"],
        "Val_Nominal_Count": fb["val_nominal"],
        "Val_Effective_Count": fb["val_effective"],
        "Val_Purged_Count": fb["val_purged"],
        "Val_Purged_Rate": fb["val_purged_rate"],
        "Val_Positive_Count": int(fb["y_va"].sum()),
        "Val_Negative_Count": int(len(fb["y_va"]) - fb["y_va"].sum()),
        "Val_Positive_Rate": float(fb["y_va"].mean()),
        "Average_Precision": float(pm["average_precision"]),
        "Dummy_Fold_AP": fb["dummy_fold_ap"],
        "Delta_AP_vs_Dummy": delta_ap,
        "Relative_AP_Gain_vs_Dummy": rel_gain,
        "ROC_AUC": float(pm["roc_auc"]),
        "Brier_Score": float(pm["brier_score"]),
        "Log_Loss": float(pm["log_loss"]),
        "Accuracy_Ref05": float(tm["accuracy"]),
        "Precision_Pos_Ref05": float(tm["precision_positive"]) if not np.isnan(tm["precision_positive"]) else np.nan,
        "Recall_Pos_Ref05": float(tm["recall_positive"]),
        "F1_Pos_Ref05": float(tm["f1_positive"]),
        "Prep_Time_Sec": fb["prep_time_sec"],
        "Fit_Time_Sec": float(fit_sec),
        "Inference_Time_Sec": float(pred_sec),
        "Peak_RSS_MB": float(_rss_mb()),
        "N_Input_Features": fb["n_input_features"],
        "N_Transformed_Features": fb["n_transformed_features"],
        "Convergence_Warning_Count": len(conv_warns),
        "Converged": len(conv_warns) == 0,
        "Warning_Summary": "; ".join(conv_warns + other_warns)[:300] if (conv_warns or other_warns) else "NONE",
        **comp,
    }
    res: dict[str, Any] = {"row": row}
    if return_oof:
        res["oof_df"] = pd.DataFrame(
            {
                "Order_ID": fb["va_order_ids"],
                "Fold_ID": int(fold_id),
                "Prediction_Timestamp": fb["va_timestamps"],
                "Y_True": fb["y_va"],
                "Y_Score": y_score,
            }
        )
    return res
