"""Feature Covariate Drift, Prevalence Shift, Score Drift & Calibration Shift (TASK 09.10 / W57)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.spatial.distance import jensenshannon
from scipy.stats import ks_2samp

from src.evaluation.probability_evaluation import build_calibration_data, compute_probability_metrics
from src.preprocessing.feature_schema import BINARY_FEATURES, CATEGORICAL_FEATURES
from src.utils.paths import resolve_project_path


def _fixed_ref_psi(ref_vals: np.ndarray, cmp_vals: np.ndarray, n_bins: int = 10) -> tuple[float, int]:
    """Compute PSI strictly using reference-only quantile edges and symmetric smoothing."""
    if len(ref_vals) == 0 or len(cmp_vals) == 0:
        return (np.nan, 0)
    edges = np.quantile(ref_vals, np.linspace(0.0, 1.0, n_bins + 1))
    edges[0] = -np.inf
    edges[-1] = np.inf
    edges = np.unique(edges)
    if len(edges) < 3:
        return (0.0, 1)
    ref_cnt, _ = np.histogram(ref_vals, bins=edges)
    cmp_cnt, _ = np.histogram(cmp_vals, bins=edges)
    ref_pct = np.clip(ref_cnt / len(ref_vals), 1e-6, None)
    cmp_pct = np.clip(cmp_cnt / len(cmp_vals), 1e-6, None)
    return (float(np.sum((cmp_pct - ref_pct) * np.log(cmp_pct / ref_pct))), len(edges) - 1)


def _psi_band(psi: float) -> str:
    if pd.isna(psi):
        return "UNDEFINED"
    if psi < 0.10:
        return "STABLE (<0.10 heuristic)"
    if psi < 0.25:
        return "MODERATE (0.10-0.25 heuristic)"
    return "HIGH (>=0.25 heuristic)"


def _ece(y_true: np.ndarray, y_score: np.ndarray) -> float:
    cal = build_calibration_data(y_true, y_score, n_bins=10)
    tot = float(cal["Sample_Count"].sum())
    return float((cal["Sample_Count"] / tot * cal["Abs_Gap"]).sum()) if tot > 0 else np.nan


def run_drift_analysis() -> dict[str, pd.DataFrame]:
    """Analyze prevalence shift, numeric/categorical feature drift, score drift, and calibration shift."""
    out_dir = resolve_project_path("artifacts/drift")
    out_dir.mkdir(parents=True, exist_ok=True)

    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))

    merged = (
        split_reg.merge(tgts[["order_id", "target_low_review"]], on="order_id", how="left", validate="one_to_one")
        .merge(fb, on="order_id", how="left", validate="one_to_one")
    )
    df_tr = merged[merged["Eligible_For_Train_Fit"] == True].copy()
    df_va = merged[merged["Eligible_For_Validation_Selection"] == True].copy()
    df_te = merged[merged["nominal_split"] == "Test"].copy()

    # 1. Prevalence shift
    pops = [("Effective_Train", df_tr), ("Effective_Validation", df_va), ("Nominal_Test", df_te)]
    prev_df = pd.DataFrame(
        [
            {
                "Population": name,
                "N_Orders": len(sub),
                "Positive_Count": int(sub["target_low_review"].sum()),
                "Negative_Count": int((sub["target_low_review"] == 0).sum()),
                "Positive_Prevalence": float(sub["target_low_review"].mean()),
                "Min_T1": str(pd.to_datetime(sub["prediction_timestamp"]).min()),
                "Max_T1": str(pd.to_datetime(sub["prediction_timestamp"]).max()),
            }
            for name, sub in pops
        ]
    )
    prev_df.to_csv(out_dir / "prevalence_shift.csv", index=False, encoding="utf-8")

    # Pairs: Train->Val, Train->Test, Val->Test
    pairs = [
        ("Train_to_Val", df_tr, df_va),
        ("Train_to_Test", df_tr, df_te),
        ("Val_to_Test", df_va, df_te),
    ]

    # 2. Numerical & Missing Drift over all Set B numeric features (marking Set A vs Set B history)
    set_a_cols = {c for c in fa.columns if c != "order_id"}
    all_b_cols = [c for c in fb.columns if c != "order_id"]
    num_cols = [c for c in all_b_cols if c not in CATEGORICAL_FEATURES]

    num_rows = []
    miss_rows = []
    for pair_name, ref_df, cmp_df in pairs:
        for col in num_cols:
            r_s = pd.to_numeric(ref_df[col], errors="coerce")
            c_s = pd.to_numeric(cmp_df[col], errors="coerce")
            r_miss = float(r_s.isna().mean())
            c_miss = float(c_s.isna().mean())
            miss_rows.append(
                {
                    "Pair": pair_name,
                    "Feature": col,
                    "Feature_Set_Scope": "Set_A_Base" if col in set_a_cols else "Set_B_History_Only",
                    "Ref_Missing_Rate": r_miss,
                    "Cmp_Missing_Rate": c_miss,
                    "Missing_Rate_Shift": c_miss - r_miss,
                }
            )
            r_v = r_s.dropna().to_numpy(dtype="float64")
            c_v = c_s.dropna().to_numpy(dtype="float64")
            psi_val, used_bins = _fixed_ref_psi(r_v, c_v, n_bins=10)
            ks_stat, ks_p = ks_2samp(r_v, c_v) if (len(r_v) > 0 and len(c_v) > 0) else (np.nan, np.nan)
            smd = float((np.mean(c_v) - np.mean(r_v)) / (np.std(r_v, ddof=1) + 1e-12)) if (len(r_v) > 1 and len(c_v) > 0) else np.nan
            num_rows.append(
                {
                    "Pair": pair_name,
                    "Feature": col,
                    "Feature_Set_Scope": "Set_A_Base" if col in set_a_cols else "Set_B_History_Only",
                    "Is_Binary": col in BINARY_FEATURES,
                    "Ref_N_Valid": len(r_v),
                    "Cmp_N_Valid": len(c_v),
                    "Ref_Mean": float(np.mean(r_v)) if len(r_v) else np.nan,
                    "Cmp_Mean": float(np.mean(c_v)) if len(c_v) else np.nan,
                    "Ref_Median": float(np.median(r_v)) if len(r_v) else np.nan,
                    "Cmp_Median": float(np.median(c_v)) if len(c_v) else np.nan,
                    "SMD_Vs_Ref": smd,
                    "KS_Stat": float(ks_stat),
                    "KS_P_Value": float(ks_p),
                    "PSI_Fixed_Ref_Bins": psi_val,
                    "PSI_Bins_Used": used_bins,
                    "PSI_Heuristic_Band": _psi_band(psi_val),
                    "W57_Caution": "Heuristic PSI convention only; NOT proof of concept drift",
                }
            )
    num_drift_df = pd.DataFrame(num_rows).sort_values(["Pair", "PSI_Fixed_Ref_Bins"], ascending=[True, False])
    num_drift_df.to_csv(out_dir / "numerical_feature_drift.csv", index=False, encoding="utf-8")
    pd.DataFrame(miss_rows).to_csv(out_dir / "missing_rate_drift.csv", index=False, encoding="utf-8")

    # 3. Categorical feature drift + Unseen categories
    cat_rows = []
    unseen_rows = []
    for pair_name, ref_df, cmp_df in pairs:
        for col in CATEGORICAL_FEATURES:
            r_str = ref_df[col].astype("string").fillna("__MISSING__")
            c_str = cmp_df[col].astype("string").fillna("__MISSING__")
            r_vc = r_str.value_counts(normalize=True)
            c_vc = c_str.value_counts(normalize=True)
            cats = sorted(set(r_vc.index) | set(c_vc.index))
            p_vec = np.array([float(r_vc.get(k, 0.0)) for k in cats])
            q_vec = np.array([float(c_vc.get(k, 0.0)) for k in cats])
            jsd = float(jensenshannon(p_vec, q_vec) ** 2)  # JS divergence base-e squared distance

            unseen_cats = sorted(set(c_vc.index) - set(r_vc.index))
            unseen_order_rate = float(c_str.isin(unseen_cats).mean()) if unseen_cats else 0.0
            r_miss_rate = float((r_str == "__MISSING__").mean())
            c_miss_rate = float((c_str == "__MISSING__").mean())

            cat_rows.append(
                {
                    "Pair": pair_name,
                    "Feature": col,
                    "Ref_Unique_Categories": len(r_vc),
                    "Cmp_Unique_Categories": len(c_vc),
                    "JS_Divergence": jsd,
                    "Ref_Missing_Rate": r_miss_rate,
                    "Cmp_Missing_Rate": c_miss_rate,
                    "Unseen_Category_Count": len(unseen_cats),
                    "Unseen_Category_Order_Rate": unseen_order_rate,
                }
            )
            unseen_rows.append(
                {
                    "Pair": pair_name,
                    "Feature": col,
                    "Unseen_Category_Count": len(unseen_cats),
                    "Unseen_Category_Order_Rate": unseen_order_rate,
                    "Unseen_Categories_Sample": "; ".join(unseen_cats[:10]),
                }
            )
    cat_drift_df = pd.DataFrame(cat_rows)
    cat_drift_df.to_csv(out_dir / "categorical_feature_drift.csv", index=False, encoding="utf-8")
    pd.DataFrame(unseen_rows).to_csv(out_dir / "unseen_category_drift.csv", index=False, encoding="utf-8")

    # 4. Score Drift & Calibration Shift across Val -> Test for Main Model and Key Candidates
    models_check = [
        ("dummy_prior", "artifacts/predictions/baseline/baseline_validation_predictions.parquet", "y_score_prior", 0.135745523031251),
        ("random_forest_a_after_tuning", "artifacts/predictions/trained/random_forest_a_after_tuning_val_predictions.parquet", "Y_Score", 0.1547673640213468),
        ("random_forest_b_after_tuning", "artifacts/predictions/trained/random_forest_b_after_tuning_val_predictions.parquet", "Y_Score", 0.2004172577580538),
        ("lightgbm_a_after_tuning", "artifacts/predictions/trained/lightgbm_a_after_tuning_val_predictions.parquet", "Y_Score", 0.1374491896916239),
        ("lightgbm_b_after_tuning", "artifacts/predictions/trained/lightgbm_b_after_tuning_val_predictions.parquet", "Y_Score", 0.5031585293511454),
        ("logistic_regression_a_after_tuning", "artifacts/predictions/trained/logistic_regression_a_after_tuning_val_predictions.parquet", "Y_Score", 0.1512479822974165),
        ("exp02_ablation_rf_b1", "artifacts/predictions/experiments/exp02_ablation_rf_b1_val_predictions.parquet", "Y_Score", 0.18313834750837987),
        ("exp02_ablation_rf_b2", "artifacts/predictions/experiments/exp02_ablation_rf_b2_val_predictions.parquet", "Y_Score", 0.19403584579459932),
    ]
    score_rows = []
    cal_rows = []
    for mid, val_rel, val_score_col, opt_thr in models_check:
        vp = pd.read_parquet(resolve_project_path(val_rel))
        tp = pd.read_parquet(resolve_project_path(f"artifacts/predictions/final_evaluation/{mid}_test_predictions.parquet"))
        y_v_true = vp["y_true" if "y_true" in vp.columns else "Y_True"].to_numpy(dtype="int64")
        y_v_score = vp[val_score_col].to_numpy(dtype="float64")
        y_t_true = tp["y_true"].to_numpy(dtype="int64")
        y_t_score = tp["Y_Score"].to_numpy(dtype="float64")

        psi_s, _ = _fixed_ref_psi(y_v_score, y_t_score, n_bins=10)
        pm_v = compute_probability_metrics(y_v_true, y_v_score)
        pm_t = compute_probability_metrics(y_t_true, y_t_score)
        ece_v = _ece(y_v_true, y_v_score)
        ece_t = _ece(y_t_true, y_t_score)

        score_rows.append(
            {
                "Model_ID": mid,
                "Val_Score_Mean": float(np.mean(y_v_score)),
                "Test_Score_Mean": float(np.mean(y_t_score)),
                "Val_Score_Median": float(np.median(y_v_score)),
                "Test_Score_Median": float(np.median(y_t_score)),
                "Val_Score_P90": float(np.quantile(y_v_score, 0.90)),
                "Test_Score_P90": float(np.quantile(y_t_score, 0.90)),
                "Val_Alert_Rate": float((y_v_score >= opt_thr).mean()),
                "Test_Alert_Rate": float((y_t_score >= opt_thr).mean()),
                "Alert_Rate_Shift": float((y_t_score >= opt_thr).mean() - (y_v_score >= opt_thr).mean()),
                "Score_PSI_Val_to_Test": psi_s,
                "PSI_Heuristic_Band": _psi_band(psi_s),
                "W57_Disclaimer": "Low score PSI does NOT prove absence of concept drift",
            }
        )
        cal_rows.append(
            {
                "Model_ID": mid,
                "Val_Prevalence": float(y_v_true.mean()),
                "Test_Prevalence": float(y_t_true.mean()),
                "Val_Mean_Pred": float(np.mean(y_v_score)),
                "Test_Mean_Pred": float(np.mean(y_t_score)),
                "Val_Abs_Cal_Gap": float(pm_v["abs_calibration_gap"]),
                "Test_Abs_Cal_Gap": float(pm_t["abs_calibration_gap"]),
                "Val_Brier": float(pm_v["brier_score"]),
                "Test_Brier": float(pm_t["brier_score"]),
                "Val_LogLoss": float(pm_v["log_loss"]),
                "Test_LogLoss": float(pm_t["log_loss"]),
                "Val_ECE_10Bin": ece_v,
                "Test_ECE_10Bin": ece_t,
                "Calibration_Note": "Uncalibrated per DEC-041",
            }
        )
    pd.DataFrame(score_rows).to_csv(out_dir / "score_drift_analysis.csv", index=False, encoding="utf-8")
    pd.DataFrame(cal_rows).to_csv(out_dir / "calibration_shift_analysis.csv", index=False, encoding="utf-8")

    return {
        "prevalence": prev_df,
        "numeric_drift": num_drift_df,
        "categorical_drift": cat_drift_df,
        "score_drift": pd.DataFrame(score_rows),
        "calibration_shift": pd.DataFrame(cal_rows),
    }
