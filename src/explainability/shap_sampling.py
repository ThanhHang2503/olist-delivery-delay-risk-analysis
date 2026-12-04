"""Deterministic Representative & Diagnostic SHAP Sampling Registry (TASK 10.6)."""

from __future__ import annotations

import hashlib
from typing import Any

import numpy as np
import pandas as pd

from src.explainability.explainability_config import load_task10_configs
from src.utils.paths import resolve_project_path


def _stratified_sample(df: pd.DataFrame, n_target: int, seed: int) -> pd.DataFrame:
    """Stratify deterministically by (target_low_review, purchase_month, multi_seller) preserving rates."""
    if n_target >= len(df):
        out = df.copy()
        out["Sampling_Weight"] = 1.0
        return out

    work = df.copy()
    work["_strata"] = (
        work["target_low_review"].astype(str)
        + "_"
        + work["purchase_month"].astype(str)
        + "_"
        + work["is_multi_seller"].astype(str)
    )
    counts = work["_strata"].value_counts()
    # Merge strata < 5 rows into coarse target strata cleanly
    rare = set(counts[counts < 5].index)
    work["_strata_clean"] = np.where(work["_strata"].isin(rare), "RARE_" + work["target_low_review"].astype(str), work["_strata"])

    rng = np.random.default_rng(seed)
    total_n = len(work)
    stratum_counts = work["_strata_clean"].value_counts().sort_index()
    alloc = {}
    fracs = []
    for k, cnt in stratum_counts.items():
        exact = n_target * (cnt / total_n)
        base = int(np.floor(exact))
        alloc[k] = min(int(cnt), base)
        fracs.append((exact - base, k, int(cnt)))
    rem = n_target - sum(alloc.values())
    for _, k, cnt in sorted(fracs, reverse=True):
        if rem <= 0:
            break
        if alloc[k] < cnt:
            alloc[k] += 1
            rem -= 1

    parts = []
    for k, take_n in alloc.items():
        if take_n <= 0:
            continue
        grp = work[work["_strata_clean"] == k].sort_values("order_id")
        idx = rng.choice(len(grp), size=take_n, replace=False)
        chosen = grp.iloc[idx].copy()
        chosen["Sampling_Weight"] = float(len(grp) / take_n)
        parts.append(chosen)
    res = pd.concat(parts, ignore_index=True).sort_values(["prediction_timestamp", "order_id"]).reset_index(drop=True)
    return res.drop(columns=["_strata", "_strata_clean"], errors="ignore")


def build_global_shap_sampling_plan() -> dict[str, Any]:
    """Create locked representative Validation/Test/Train + alt-seed samples & manifest."""
    cfgs = load_task10_configs()
    scfg = cfgs["shap"]["global_sampling_plan"]
    model_sha = str(cfgs["main_lock"]["main_model_joblib_sha256"])

    sr = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))

    base = sr.merge(tgts[["order_id", "target_low_review"]], on="order_id", how="left", validate="one_to_one").merge(
        fa, on="order_id", how="left", validate="one_to_one"
    )

    val_pop = base[base["Eligible_For_Validation_Selection"] == True].copy()
    test_pop = base[base["nominal_split"] == "Test"].copy()
    train_pop = base[base["Eligible_For_Train_Fit"] == True].copy()

    val_samp = _stratified_sample(val_pop, int(scfg["validation_sample_size"]), seed=42)
    test_samp = _stratified_sample(test_pop, int(scfg["test_sample_size"]), seed=42)
    train_samp = _stratified_sample(train_pop, int(scfg["train_diagnostic_sample_size"]), seed=42)
    test_alt = _stratified_sample(test_pop, int(scfg["sensitivity_sample_size"]), seed=int(scfg["sensitivity_alt_seed"]))

    # Diagnostic subgroup slices (explicitly separate from representative samples)
    err_pop = pd.read_parquet(resolve_project_path("artifacts/error_analysis/main_model_test_error_population.parquet"))
    diag_parts = []
    for et in ["TP", "TN", "FP", "FN"]:
        sub_ids = err_pop[err_pop["Error_Type_OptF1"] == et].sort_values(["Y_Score_Main", "order_id"], ascending=[False, True]).head(50)["order_id"]
        sub_df = test_pop[test_pop["order_id"].isin(sub_ids)].copy()
        sub_df["Sampling_Weight"] = 1.0
        sub_df["_diag_purpose"] = f"Error_Group_Diagnostic_{et}"
        diag_parts.append(sub_df)
    diag_df = pd.concat(diag_parts, ignore_index=True)

    specs = [
        ("VAL_REP", val_samp, "Effective_Validation", "Stratified(target, month, multi_seller)", 42, "Representative Global SHAP (Validation)", "PRE_REGISTERED_DESCRIPTIVE"),
        ("TEST_REP", test_samp, "Nominal_Test", "Stratified(target, month, multi_seller)", 42, "Representative Global SHAP (Test)", "POST_HOC_EXPLORATORY"),
        ("TRAIN_DIAG", train_samp, "Effective_Train", "Stratified(target, month, multi_seller)", 42, "Train Reference Diagnostic Global SHAP", "POST_HOC_EXPLORATORY"),
        ("TEST_ALT123", test_alt, "Nominal_Test", "Stratified(target, month, multi_seller)", int(scfg["sensitivity_alt_seed"]), "Sampling Sensitivity Check (Alt Seed 123)", "POST_HOC_EXPLORATORY"),
    ]

    reg_rows = []
    for prefix, df_s, pop_lbl, method, seed, purpose, ep in specs:
        for i, r in df_s.iterrows():
            reg_rows.append(
                {
                    "Sample_ID": f"{prefix}_{i+1:04d}",
                    "Order_ID": str(r["order_id"]),
                    "Population": pop_lbl,
                    "Sampling_Method": method,
                    "Random_Seed": seed,
                    "Sampling_Weight": float(r["Sampling_Weight"]),
                    "Prediction_Timestamp": str(r["prediction_timestamp"]),
                    "Sample_Purpose": purpose,
                    "Epistemic_Status": ep,
                    "Model_SHA256": model_sha,
                }
            )
    for i, r in diag_df.iterrows():
        reg_rows.append(
            {
                "Sample_ID": f"TEST_ERR_DIAG_{i+1:04d}",
                "Order_ID": str(r["order_id"]),
                "Population": "Nominal_Test",
                "Sampling_Method": "Stratified_Error_Group_Top50",
                "Random_Seed": 42,
                "Sampling_Weight": 1.0,
                "Prediction_Timestamp": str(r["prediction_timestamp"]),
                "Sample_Purpose": str(r["_diag_purpose"]),
                "Epistemic_Status": "POST_HOC_EXPLORATORY",
                "Model_SHA256": model_sha,
            }
        )

    reg_df = pd.DataFrame(reg_rows)
    samp_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["sampling_dir"])
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    samp_dir.mkdir(parents=True, exist_ok=True)
    glob_dir.mkdir(parents=True, exist_ok=True)
    reg_df.to_csv(samp_dir / "shap_sample_registry.csv", index=False, encoding="utf-8")
    reg_df.to_csv(glob_dir / "shap_sample_registry.csv", index=False, encoding="utf-8")

    return {
        "registry": reg_df,
        "val_df": val_samp,
        "test_df": test_samp,
        "train_df": train_samp,
        "test_alt_df": test_alt,
        "diag_df": diag_df,
        "val_hash": hashlib.sha256(",".join(val_samp["order_id"].astype(str)).encode()).hexdigest(),
        "test_hash": hashlib.sha256(",".join(test_samp["order_id"].astype(str)).encode()).hexdigest(),
    }
