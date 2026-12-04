"""Global TreeSHAP Analysis, Raw/Group Summaries & Dependence Diagnostics (TASK 10.7-10.8)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from src.explainability.explainability_config import load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.explainability.shap_aggregation import aggregate_shap_matrices
from src.explainability.shap_engine import LockedMainModelShapEngine
from src.explainability.shap_sampling import build_global_shap_sampling_plan
from src.explainability.shap_validation import compute_additivity_and_conservation
from src.utils.paths import resolve_project_path


def _summarize_transformed(shap_563: np.ndarray, tmap_df: pd.DataFrame, pop_label: str, ep_status: str) -> pd.DataFrame:
    tmap_s = tmap_df.sort_values("Transformed_Feature_Index").reset_index(drop=True)
    abs_s = np.abs(shap_563)
    df = pd.DataFrame(
        {
            "Population": pop_label,
            "Epistemic_Status": ep_status,
            "N_Orders": int(shap_563.shape[0]),
            "Transformed_Feature_Index": tmap_s["Transformed_Feature_Index"],
            "Transformed_Feature_Name": tmap_s["Transformed_Feature_Name"],
            "Raw_Feature_Name": tmap_s["Raw_Feature_Name"],
            "Feature_Group": tmap_s["Feature_Group"],
            "Mean_Abs_SHAP": np.mean(abs_s, axis=0),
            "Mean_Signed_SHAP": np.mean(shap_563, axis=0),
            "Median_Abs_SHAP": np.median(abs_s, axis=0),
            "Std_SHAP": np.std(shap_563, axis=0),
            "P90_Abs_SHAP": np.quantile(abs_s, 0.90, axis=0),
            "Positive_Contrib_Rate": np.mean(shap_563 > 0.0, axis=0),
            "Negative_Contrib_Rate": np.mean(shap_563 < 0.0, axis=0),
        }
    )
    df["Rank_Mean_Abs_SHAP"] = df["Mean_Abs_SHAP"].rank(ascending=False, method="min").astype("int64")
    return df.sort_values("Rank_Mean_Abs_SHAP").reset_index(drop=True)


def _summarize_raw_and_group(
    agg: dict[str, Any],
    vi_df: pd.DataFrame,
    raw_df: pd.DataFrame,
    pop_label: str,
    ep_status: str,
    model_sha: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    shap_66 = agg["shap_66"]
    gross_66 = agg["gross_66"]
    raw_names = agg["raw_names"]
    vi_idx = vi_df.set_index("Raw_Feature_Name")
    rmap_idx = raw_df.set_index("Raw_Feature_Name")

    net_abs = np.mean(np.abs(shap_66), axis=0)
    raw_rows = []
    for i, rname in enumerate(raw_names):
        col_s = shap_66[:, i]
        raw_rows.append(
            {
                "Population": pop_label,
                "Epistemic_Status": ep_status,
                "Sample_Size": int(shap_66.shape[0]),
                "Raw_Feature_Name": rname,
                "Vietnamese_Label": str(vi_idx.loc[rname, "Vietnamese_Label"]),
                "Feature_Group_ID": str(rmap_idx.loc[rname, "Feature_Group_ID"]),
                "Feature_Group": str(rmap_idx.loc[rname, "Feature_Group"]),
                "Transformed_Col_Count": int(rmap_idx.loc[rname, "Transformed_Column_Count"]),
                "Net_Raw_Mean_Abs_SHAP": float(net_abs[i]),
                "Gross_Component_Mean_Abs_SHAP": float(gross_66[i]),
                "Mean_Signed_SHAP": float(np.mean(col_s)),
                "Median_Abs_SHAP": float(np.median(np.abs(col_s))),
                "Std_SHAP": float(np.std(col_s)),
                "P90_Abs_SHAP": float(np.quantile(np.abs(col_s), 0.90)),
                "Positive_Contrib_Rate": float(np.mean(col_s > 0.0)),
                "Negative_Contrib_Rate": float(np.mean(col_s < 0.0)),
                "Model_SHA256": model_sha,
            }
        )
    r_df = pd.DataFrame(raw_rows)
    r_df["Rank_Net_Raw_SHAP"] = r_df["Net_Raw_Mean_Abs_SHAP"].rank(ascending=False, method="min").astype("int64")
    total_net = float(r_df["Net_Raw_Mean_Abs_SHAP"].sum())
    r_df["Relative_Share_Of_Net_Sum"] = r_df["Net_Raw_Mean_Abs_SHAP"] / max(total_net, 1e-12)
    r_df = r_df.sort_values("Rank_Net_Raw_SHAP").reset_index(drop=True)

    # Group summary
    shap_8 = agg["shap_8"]
    net_g = np.mean(np.abs(shap_8), axis=0)
    total_net_g = float(np.sum(net_g))
    grp_rows = []
    for gi, gid in enumerate(agg["group_ids"]):
        g_raw_sub = r_df[r_df["Feature_Group_ID"] == gid]
        col_g = shap_8[:, gi]
        grp_rows.append(
            {
                "Population": pop_label,
                "Epistemic_Status": ep_status,
                "Sample_Size": int(shap_8.shape[0]),
                "Feature_Group_ID": gid,
                "Feature_Group": agg["group_names"][gi],
                "N_Raw_Features": int(len(g_raw_sub)),
                "N_Transformed_Features": int(g_raw_sub["Transformed_Col_Count"].sum()),
                "Net_Group_Mean_Abs_SHAP": float(net_g[gi]),
                "Sum_Raw_Net_SHAP": float(agg["gross_8_from_66"][gi]),
                "Gross_Transformed_Mean_Abs_SHAP": float(agg["gross_8_from_563"][gi]),
                "Relative_Share_Of_Net_Group_Sum": float(net_g[gi] / max(total_net_g, 1e-12)),
                "Mean_Signed_Group_SHAP": float(np.mean(col_g)),
                "Positive_Contrib_Rate": float(np.mean(col_g > 0.0)),
                "Negative_Contrib_Rate": float(np.mean(col_g < 0.0)),
            }
        )
    g_df = pd.DataFrame(grp_rows)
    g_df["Rank_Net_Group_SHAP"] = g_df["Net_Group_Mean_Abs_SHAP"].rank(ascending=False, method="min").astype("int64")
    g_df = g_df.sort_values("Rank_Net_Group_SHAP").reset_index(drop=True)
    return r_df, g_df


def run_global_shap_analysis() -> dict[str, Any]:
    """Execute Global TreeSHAP on Validation, Test, Train-diagnostic & Alt-seed cohorts."""
    cfgs = load_task10_configs()
    model_sha = str(cfgs["main_lock"]["main_model_joblib_sha256"])
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    cache_dir = glob_dir / "cache"
    glob_dir.mkdir(parents=True, exist_ok=True)
    cache_dir.mkdir(parents=True, exist_ok=True)

    maps = build_feature_mapping_registries()
    tmap_df, raw_map_df, vi_df = maps["transformed"], maps["raw"], maps["vietnamese"]
    plan = build_global_shap_sampling_plan()
    engine = LockedMainModelShapEngine()
    batch_size = int(cfgs["shap"]["global_sampling_plan"]["batch_size"])

    cohorts = [
        ("Effective_Validation", "PRE_REGISTERED_DESCRIPTIVE", plan["val_df"], cache_dir / "val_1000_shap.npz"),
        ("Nominal_Test", "POST_HOC_EXPLORATORY", plan["test_df"], cache_dir / "test_1000_shap.npz"),
        ("Effective_Train_Diag", "POST_HOC_EXPLORATORY", plan["train_df"], cache_dir / "train_300_shap.npz"),
        ("Nominal_Test_AltSeed123", "POST_HOC_EXPLORATORY", plan["test_alt_df"], cache_dir / "test_alt123_500_shap.npz"),
    ]

    trans_parts, raw_parts, grp_parts, add_rows, dep_parts = [], [], [], [], []
    cohort_aggs: dict[str, dict[str, Any]] = {}

    for pop_lbl, ep_st, df_s, cpath in cohorts:
        oids = df_s["order_id"].astype(str).tolist()
        res = engine.explain_batched_resumable(df_s, oids, cache_npz_path=cpath, batch_size=batch_size)
        agg = aggregate_shap_matrices(res["shap_563"], tmap_df, engine.raw_cols)
        cohort_aggs[pop_lbl] = {"res": res, "agg": agg, "df": df_s}

        add_rows.append(
            compute_additivity_and_conservation(
                res["base_value"], res["probs"], res["shap_563"], agg["shap_66"], agg["shap_8"], pop_lbl,
                tolerance=float(cfgs["shap"]["additivity_tolerance"]),
            )
        )
        trans_parts.append(_summarize_transformed(res["shap_563"], tmap_df, pop_lbl, ep_st))
        r_df, g_df = _summarize_raw_and_group(agg, vi_df, raw_map_df, pop_lbl, ep_st, model_sha)
        raw_parts.append(r_df)
        grp_parts.append(g_df)

        if pop_lbl in ("Effective_Validation", "Nominal_Test"):
            out_block = pd.DataFrame(
                {
                    "order_id": oids,
                    "Population": pop_lbl,
                    "Epistemic_Status": ep_st,
                    "y_true": df_s["target_low_review"].to_numpy(dtype="int64"),
                    "Base_Value": res["base_value"],
                    "Prob_Class1": res["probs"],
                }
            )
            for j, c in enumerate(engine.raw_cols):
                out_block[f"val__{c}"] = df_s[c].to_numpy()
                out_block[f"shap__{c}"] = agg["shap_66"][:, j]
            dep_parts.append(out_block)

    trans_all = pd.concat(trans_parts, ignore_index=True)
    raw_all = pd.concat(raw_parts, ignore_index=True)
    grp_all = pd.concat(grp_parts, ignore_index=True)
    add_df = pd.DataFrame(add_rows)
    dep_df = pd.concat(dep_parts, ignore_index=True)

    # Signed summary & directional dependence stats on Validation + Test
    dir_rows = []
    for pop_lbl in ("Effective_Validation", "Nominal_Test"):
        df_s = cohort_aggs[pop_lbl]["df"]
        shap_66 = cohort_aggs[pop_lbl]["agg"]["shap_66"]
        for j, c in enumerate(engine.raw_cols):
            s_vec = shap_66[:, j]
            v_ser = df_s[c]
            rho = np.nan
            q25_s = np.nan
            q75_s = np.nan
            if pd.api.types.is_numeric_dtype(v_ser):
                v_num = pd.to_numeric(v_ser, errors="coerce")
                valid = v_num.notna()
                if valid.sum() >= 30 and v_num[valid].nunique() > 1:
                    rho = float(spearmanr(v_num[valid], s_vec[valid]).statistic)
                    q_lo, q_hi = v_num[valid].quantile([0.25, 0.75])
                    q25_s = float(np.mean(s_vec[valid & (v_num <= q_lo)])) if (valid & (v_num <= q_lo)).any() else np.nan
                    q75_s = float(np.mean(s_vec[valid & (v_num >= q_hi)])) if (valid & (v_num >= q_hi)).any() else np.nan
            dir_rows.append(
                {
                    "Population": pop_lbl,
                    "Raw_Feature_Name": c,
                    "Spearman_Value_vs_SHAP": rho,
                    "Mean_SHAP_Bottom_Quartile": q25_s,
                    "Mean_SHAP_Top_Quartile": q75_s,
                    "Mean_Signed_SHAP": float(np.mean(s_vec)),
                    "Mean_Abs_SHAP": float(np.mean(np.abs(s_vec))),
                    "NonCausal_Note": "Reflects model attribution direction only; NOT causal effect.",
                }
            )
    dir_df = pd.DataFrame(dir_rows)

    trans_all.to_csv(glob_dir / "global_shap_transformed_importance.csv", index=False, encoding="utf-8")
    raw_all.to_csv(glob_dir / "global_shap_raw_importance.csv", index=False, encoding="utf-8")
    grp_all.to_csv(glob_dir / "global_shap_group_importance.csv", index=False, encoding="utf-8")
    dir_df.to_csv(glob_dir / "global_shap_signed_summary.csv", index=False, encoding="utf-8")
    add_df.to_csv(glob_dir / "shap_additivity_verification.csv", index=False, encoding="utf-8")
    dep_df.to_parquet(glob_dir / "shap_dependence_data.parquet", index=False)

    # Compact raw SHAP matrix parquet for Streamlit & downstream diagnostics
    compact_cols = ["order_id", "Population", "Epistemic_Status", "y_true", "Base_Value", "Prob_Class1"] + [f"shap__{c}" for c in engine.raw_cols]
    dep_df[compact_cols].to_parquet(glob_dir / "global_shap_values.parquet", index=False)

    if not (add_df["Status"] == "PASS").all():
        raise RuntimeError(f"SHAP additivity verification failed:\n{add_df.to_string(index=False)}")
    return {"transformed": trans_all, "raw": raw_all, "group": grp_all, "signed": dir_df, "additivity": add_df, "dependence": dep_df, "cohort_aggs": cohort_aggs}
