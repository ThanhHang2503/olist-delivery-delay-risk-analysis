"""TASK 07.3 Hardware Verification & CPU/Memory Resource Benchmark (Fold 3 Representative Size)."""

from __future__ import annotations

import gc
import json
import os
import platform
import time
from typing import Any

import lightgbm
import numpy as np
import pandas as pd
import psutil
import sklearn
from scipy import sparse

from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.preprocessing.model_preprocessing import build_preprocessor
from src.preprocessing.pipeline_factory import MODEL_FAMILY_MAP, instantiate_estimator
from src.training.dataset_loader import load_experimental_data
from src.utils.paths import resolve_project_path


def _current_rss_mb() -> float:
    return psutil.Process(os.getpid()).memory_info().rss / (1024.0 * 1024.0)


def run_resource_benchmark() -> dict[str, Any]:
    """Verify host CPU/RAM and benchmark preprocessing + low/high configs on Fold 3 Effective Train/Val."""
    tbl_dir = resolve_project_path("artifacts/tables/training")
    tbl_dir.mkdir(parents=True, exist_ok=True)

    vm = psutil.virtual_memory()
    hw_profile = {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_physical_cores": psutil.cpu_count(logical=False),
        "cpu_logical_threads": psutil.cpu_count(logical=True),
        "total_ram_gb": round(vm.total / (1024 ** 3), 2),
        "available_ram_gb": round(vm.available / (1024 ** 3), 2),
        "gpu_detected": False,
        "execution_device": "cpu",
        "max_n_jobs_policy": 4,
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "lightgbm_version": lightgbm.__version__,
    }
    (tbl_dir / "hardware_profile.json").write_text(json.dumps(hw_profile, indent=2), encoding="utf-8")

    # Load Fold 3 assignments ONLY from Nominal Train (avg CV size ~35.5k train / 8.6k val)
    cv_assign = pd.read_parquet(resolve_project_path("data/processed/splits/cv_fold_assignments.parquet"))
    f3 = cv_assign[cv_assign["fold_id"] == 3]
    tr_ids = set(f3.loc[f3["role"] == "Fold_Train_Effective", "order_id"].astype(str))
    va_ids = set(f3.loc[f3["role"] == "Fold_Val_Effective", "order_id"].astype(str))

    da = load_experimental_data("A", allow_test=False, task_id="TASK_07")
    db = load_experimental_data("B", allow_test=False, task_id="TASK_07")

    bench_configs: list[tuple[str, str, dict[str, Any]]] = [
        ("logistic_regression", "Low_C0.01_lbfgs", {"C": 0.01, "solver": "lbfgs", "max_iter": 1000, "random_state": 42}),
        ("logistic_regression", "High_C10_saga_balanced", {"C": 10.0, "solver": "saga", "class_weight": "balanced", "max_iter": 1000, "random_state": 42}),
        ("decision_tree", "Low_depth4", {"criterion": "gini", "max_depth": 4, "min_samples_leaf": 50, "random_state": 42}),
        ("decision_tree", "High_depthNone_balanced", {"criterion": "entropy", "max_depth": None, "min_samples_split": 10, "min_samples_leaf": 5, "class_weight": "balanced", "random_state": 42}),
        ("random_forest", "Low_n150_depth8", {"n_estimators": 150, "max_depth": 8, "min_samples_leaf": 20, "max_features": "sqrt", "n_jobs": 4, "random_state": 42}),
        ("random_forest", "High_n300_depthNone_balanced", {"n_estimators": 300, "max_depth": None, "min_samples_split": 10, "min_samples_leaf": 5, "max_features": 0.2, "class_weight": "balanced_subsample", "n_jobs": 4, "random_state": 42}),
        ("lightgbm", "Low_n200_leaves31", {"n_estimators": 200, "learning_rate": 0.05, "num_leaves": 31, "max_depth": 6, "n_jobs": 4, "random_state": 42, "verbose": -1}),
        ("lightgbm", "High_n400_leaves127_balanced", {"n_estimators": 400, "learning_rate": 0.03, "num_leaves": 127, "max_depth": -1, "subsample": 0.8, "subsample_freq": 1, "colsample_bytree": 0.8, "class_weight": "balanced", "n_jobs": 4, "random_state": 42, "verbose": -1}),
    ]

    bench_rows: list[dict[str, Any]] = []
    prep_cache: dict[tuple[str, str], tuple[Any, Any, float, int, float]] = {}

    for fs, d_obj in [("A", da), ("B", db)]:
        meta = d_obj["metadata"]
        tr_m = meta["order_id"].astype(str).isin(tr_ids).to_numpy()
        va_m = meta["order_id"].astype(str).isin(va_ids).to_numpy()
        X_tr_raw = prepare_X_for_sklearn(d_obj["X"].iloc[tr_m], d_obj["feature_names"])
        X_va_raw = prepare_X_for_sklearn(d_obj["X"].iloc[va_m], d_obj["feature_names"])
        y_tr = d_obj["y"].iloc[tr_m].to_numpy(dtype="int64")

        for fam, tier, params in bench_configs:
            prep_fam = MODEL_FAMILY_MAP[fam]
            ckey = (fs, prep_fam)
            if ckey not in prep_cache:
                t_p0 = time.perf_counter()
                prep = build_preprocessor(d_obj["feature_names"], model_family=prep_fam)
                X_tr_tf = prep.fit_transform(X_tr_raw)
                X_va_tf = prep.transform(X_va_raw)
                p_sec = time.perf_counter() - t_p0
                n_cols = int(X_tr_tf.shape[1])
                dense_mb = (len(y_tr) * n_cols * 8) / (1024 ** 2)
                sparse_mb = ((X_tr_tf.data.nbytes + X_tr_tf.indices.nbytes + X_tr_tf.indptr.nbytes) / (1024 ** 2)) if sparse.issparse(X_tr_tf) else dense_mb
                prep_cache[ckey] = (X_tr_tf, X_va_tf, p_sec, n_cols, dense_mb, sparse_mb)

            X_tr_tf, X_va_tf, p_sec, n_cols, dense_mb, sparse_mb = prep_cache[ckey]
            est = instantiate_estimator(fam, **params)
            t_f0 = time.perf_counter()
            est.fit(X_tr_tf, y_tr)
            fit_sec = time.perf_counter() - t_f0

            t_pr0 = time.perf_counter()
            _ = est.predict_proba(X_va_tf)
            pred_sec = time.perf_counter() - t_pr0
            rss_mb = _current_rss_mb()

            bench_rows.append(
                {
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Benchmark_Tier": tier,
                    "Fold_Benchmark": 3,
                    "Train_Rows": int(len(y_tr)),
                    "Val_Rows": int(X_va_tf.shape[0]),
                    "Transformed_Cols": n_cols,
                    "Sparse_Matrix_MB": round(sparse_mb, 2),
                    "Dense_Estimate_MB": round(dense_mb, 2),
                    "Prep_Time_Sec": round(p_sec, 4),
                    "Fit_Time_Sec": round(fit_sec, 4),
                    "Predict_Time_Sec": round(pred_sec, 4),
                    "Process_RSS_MB": round(rss_mb, 2),
                }
            )
            del est
            gc.collect()

    bdf = pd.DataFrame(bench_rows)
    bdf.to_csv(tbl_dir / "resource_benchmark.csv", index=False, encoding="utf-8")

    # Estimate total 888-fit search duration from average Low/High tier benchmark per family & feature set
    est_rows = []
    budget_map = {"logistic_regression": 80, "decision_tree": 120, "random_forest": 120, "lightgbm": 120}
    for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
        for fs in ["A", "B"]:
            sub = bdf[(bdf["Model_Family"] == fam) & (bdf["Feature_Set"] == fs)]
            avg_fit = float(sub["Fit_Time_Sec"].mean())
            avg_pred = float(sub["Predict_Time_Sec"].mean())
            cv_fits = budget_map[fam]
            est_sec = cv_fits * (avg_fit + avg_pred)
            est_rows.append(
                {
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Planned_CV_Fits": cv_fits,
                    "Avg_Benchmark_Fit_Plus_Pred_Sec": round(avg_fit + avg_pred, 4),
                    "Estimated_CV_Workload_Sec": round(est_sec, 2),
                    "Estimated_Type": "ESTIMATED_FROM_FOLD3_BENCHMARK",
                }
            )
    edf = pd.DataFrame(est_rows)
    edf.to_csv(tbl_dir / "tuning_workload_estimate.csv", index=False, encoding="utf-8")

    return {
        "hardware": hw_profile,
        "benchmark_df": bdf,
        "workload_estimate_df": edf,
        "total_estimated_cv_sec": round(float(edf["Estimated_CV_Workload_Sec"].sum()), 2),
        "peak_rss_mb": round(float(bdf["Process_RSS_MB"].max()), 2),
    }


if __name__ == "__main__":
    res = run_resource_benchmark()
    print(json.dumps({
        "hardware": res["hardware"],
        "total_estimated_cv_sec": res["total_estimated_cv_sec"],
        "peak_rss_mb": res["peak_rss_mb"],
    }, indent=2))
