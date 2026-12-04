"""TreeSHAP Engine, Pilot Resource Benchmark & Atomic Batched Execution (TASK 10.3-10.4)."""

from __future__ import annotations

import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import psutil
import shap

from src.evaluation.metric_definitions import extract_positive_proba
from src.explainability.explainability_config import load_locked_main_pipeline, load_task10_configs
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


class LockedMainModelShapEngine:
    """TreeExplainer wrapper strictly bound to immutable Main Model (probability space)."""

    def __init__(self) -> None:
        self.cfgs = load_task10_configs()
        self.pipe = load_locked_main_pipeline()
        self.prep = self.pipe.named_steps["preprocessor"]
        self.clf = self.pipe.named_steps["classifier"]
        self.raw_cols: list[str] = list(self.cfgs["feature_schema"]["input_features"])
        classes = list(self.clf.classes_)
        if 1 not in classes:
            raise RuntimeError(f"Positive class 1 missing in clf.classes_: {classes}")
        self.pos_idx = classes.index(1)

        t0 = time.perf_counter()
        self.explainer = shap.TreeExplainer(
            self.clf,
            feature_perturbation=str(self.cfgs["shap"]["feature_perturbation"]),
        )
        self.init_seconds = float(time.perf_counter() - t0)
        ev = np.asarray(self.explainer.expected_value, dtype="float64")
        self.base_value = float(ev[self.pos_idx]) if ev.ndim >= 1 and ev.size > 1 else float(ev)

    def transform_raw(self, X_raw: pd.DataFrame) -> tuple[np.ndarray, float]:
        """Validate/align 66 raw columns and transform into dense (N, 563) matrix."""
        t0 = time.perf_counter()
        X_in = prepare_X_for_sklearn(X_raw, self.raw_cols)
        Xt = self.prep.transform(X_in)
        X_dense = Xt.toarray() if hasattr(Xt, "toarray") else np.asarray(Xt)
        X_dense = np.asarray(X_dense, dtype="float64")
        return X_dense, float(time.perf_counter() - t0)

    def predict_pos_proba(self, X_raw: pd.DataFrame) -> np.ndarray:
        X_in = prepare_X_for_sklearn(X_raw, self.raw_cols)
        return extract_positive_proba(self.pipe, X_in, positive_label=1)

    def explain_dense_rows(self, X_dense: np.ndarray, check_additivity: bool = True) -> np.ndarray:
        """Compute exact Class-1 TreeSHAP values (N, 563) in probability space."""
        sv = self.explainer.shap_values(X_dense, check_additivity=check_additivity)
        arr = np.asarray(sv, dtype="float64")
        if arr.ndim == 3:
            return arr[:, :, self.pos_idx]
        if isinstance(sv, list) and len(sv) > self.pos_idx:
            return np.asarray(sv[self.pos_idx], dtype="float64")
        return arr

    def explain_batched_resumable(
        self,
        df_raw: pd.DataFrame,
        order_ids: list[str],
        cache_npz_path: Path | None = None,
        batch_size: int = 100,
    ) -> dict[str, Any]:
        """Compute TreeSHAP in atomic resumable batches, returning base_value, probs, shap_563."""
        n = len(df_raw)
        X_dense, transform_sec = self.transform_raw(df_raw)
        probs = self.clf.predict_proba(X_dense)[:, self.pos_idx].astype("float64")

        shap_mat = np.zeros((n, X_dense.shape[1]), dtype="float64")
        done_mask = np.zeros(n, dtype=bool)
        expected_sha = str(self.cfgs["main_lock"]["main_model_joblib_sha256"])

        if cache_npz_path is not None and cache_npz_path.exists():
            try:
                loaded = np.load(cache_npz_path, allow_pickle=False)
                if (
                    str(loaded["model_sha256"]) == expected_sha
                    and len(loaded["order_ids"]) == n
                    and list(loaded["order_ids"].astype(str)) == list(map(str, order_ids))
                ):
                    shap_mat = loaded["shap_563"].astype("float64")
                    done_mask = loaded["done_mask"].astype(bool)
            except Exception:
                pass

        t0 = time.perf_counter()
        if cache_npz_path is not None:
            cache_npz_path.parent.mkdir(parents=True, exist_ok=True)
        for start in range(0, n, batch_size):
            end = min(n, start + batch_size)
            if done_mask[start:end].all():
                continue
            batch_shap = self.explain_dense_rows(X_dense[start:end], check_additivity=True)
            shap_mat[start:end] = batch_shap
            done_mask[start:end] = True
            if cache_npz_path is not None:
                tmp_p = cache_npz_path.with_suffix(".tmp.npz")
                np.savez(
                    tmp_p,
                    model_sha256=np.array(expected_sha),
                    order_ids=np.array(order_ids, dtype="U64"),
                    shap_563=shap_mat,
                    probs=probs,
                    base_value=np.array(self.base_value, dtype="float64"),
                    done_mask=done_mask,
                )
                os.replace(tmp_p, cache_npz_path)

        calc_sec = float(time.perf_counter() - t0)
        return {
            "order_ids": order_ids,
            "base_value": self.base_value,
            "probs": probs,
            "shap_563": shap_mat,
            "transform_sec": transform_sec,
            "calc_sec": calc_sec,
            "x_dense_bytes": int(X_dense.nbytes),
        }


def run_shap_pilot_benchmark() -> pd.DataFrame:
    """Benchmark TreeSHAP across escalating sample sizes [32, 128, 512] on Effective Validation."""
    cfgs = load_task10_configs()
    sizes = [int(s) for s in cfgs["shap"]["benchmark_sizes"]]
    sr = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    val_ids = sr.loc[sr["Eligible_For_Validation_Selection"] == True, "order_id"].astype(str)
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    val_df = fa[fa["order_id"].isin(val_ids)].sort_values("order_id").reset_index(drop=True)

    engine = LockedMainModelShapEngine()
    proc = psutil.Process()
    rows = []
    for sz in sizes:
        sub = val_df.head(sz).reset_index(drop=True)
        X_dense, trans_sec = engine.transform_raw(sub)
        probs = engine.clf.predict_proba(X_dense)[:, engine.pos_idx].astype("float64")
        t0 = time.perf_counter()
        s_563 = engine.explain_dense_rows(X_dense, check_additivity=True)
        calc_sec = float(time.perf_counter() - t0)
        add_err = np.abs(engine.base_value + s_563.sum(axis=1) - probs)
        rss_mb = float(proc.memory_info().rss / (1024**2))
        rows.append(
            {
                "Sample_Size": sz,
                "Explainer_Init_Sec": engine.init_seconds,
                "Transform_Dense_Sec": trans_sec,
                "SHAP_Calc_Sec": calc_sec,
                "Rows_Per_Sec": sz / max(calc_sec, 1e-9),
                "Transformed_Cols": int(X_dense.shape[1]),
                "Dense_Matrix_MB": float(X_dense.nbytes / (1024**2)),
                "SHAP_Matrix_MB": float(s_563.nbytes / (1024**2)),
                "Max_Additivity_Error": float(np.max(add_err)),
                "Mean_Additivity_Error": float(np.mean(add_err)),
                "Peak_RSS_MB": rss_mb,
                "Method": "TreeExplainer(tree_path_dependent)",
            }
        )
    df = pd.DataFrame(rows)
    out_p = resolve_project_path(cfgs["explainability"]["output_dirs"]["config_dir"]) / "shap_resource_benchmark.csv"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_p, index=False, encoding="utf-8")
    return df
