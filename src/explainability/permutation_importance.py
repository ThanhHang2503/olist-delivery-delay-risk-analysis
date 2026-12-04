"""Raw-Feature & Grouped Permutation Importance (scoring=average_precision) (TASK 10.10)."""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.evaluation.metric_definitions import extract_positive_proba
from src.explainability.explainability_config import load_locked_main_pipeline, load_task10_configs
from src.explainability.feature_mapping import build_feature_mapping_registries
from src.preprocessing.feature_schema import prepare_X_for_sklearn
from src.utils.paths import resolve_project_path


def _perm_eval_population(
    pipe,
    X_raw_base: pd.DataFrame,
    y_true: np.ndarray,
    raw_cols: list[str],
    group_map: dict[str, list[str]],
    group_names: dict[str, str],
    pop_label: str,
    ep_status: str,
    n_repeats: int,
    seed: int,
    perm_cols: list[str] | None = None,
) -> tuple[float, pd.DataFrame, pd.DataFrame]:
    t_pop0 = time.perf_counter()
    X_in_base = prepare_X_for_sklearn(X_raw_base, raw_cols)
    base_probs = extract_positive_proba(pipe, X_in_base, positive_label=1)
    baseline_ap = float(average_precision_score(y_true, base_probs))
    rng = np.random.default_rng(seed)
    n_rows = len(X_in_base)

    # 1. Per-raw-feature permutation (preserves categorical integrity cleanly pre-preprocessor)
    rep_rows: list[dict[str, Any]] = []
    for feat in (raw_cols if perm_cols is None else perm_cols):
        orig_col = X_in_base[feat].to_numpy(copy=True)
        for rep in range(n_repeats):
            perm_idx = rng.permutation(n_rows)
            X_in_base[feat] = orig_col[perm_idx]
            p_perm = extract_positive_proba(pipe, X_in_base, positive_label=1)
            perm_ap = float(average_precision_score(y_true, p_perm))
            rep_rows.append(
                {
                    "Population": pop_label,
                    "Epistemic_Status": ep_status,
                    "Level": "RAW_FEATURE",
                    "Feature_Or_Group_ID": feat,
                    "Repeat_ID": rep + 1,
                    "Baseline_AP": baseline_ap,
                    "Permuted_AP": perm_ap,
                    "Delta_AP_Importance": baseline_ap - perm_ap,
                    "Random_Seed": seed,
                }
            )
        X_in_base[feat] = orig_col

    # 2. Grouped permutation (identical row permutation across all columns in each group)
    for gid, g_cols in group_map.items():
        orig_block = {c: X_in_base[c].to_numpy(copy=True) for c in g_cols}
        for rep in range(n_repeats):
            perm_idx = rng.permutation(n_rows)
            for c in g_cols:
                X_in_base[c] = orig_block[c][perm_idx]
            p_perm = extract_positive_proba(pipe, X_in_base, positive_label=1)
            perm_ap = float(average_precision_score(y_true, p_perm))
            rep_rows.append(
                {
                    "Population": pop_label,
                    "Epistemic_Status": ep_status,
                    "Level": "FEATURE_GROUP",
                    "Feature_Or_Group_ID": gid,
                    "Repeat_ID": rep + 1,
                    "Baseline_AP": baseline_ap,
                    "Permuted_AP": perm_ap,
                    "Delta_AP_Importance": baseline_ap - perm_ap,
                    "Random_Seed": seed,
                }
            )
        for c, arr in orig_block.items():
            X_in_base[c] = arr

    rep_df = pd.DataFrame(rep_rows)
    elapsed = float(time.perf_counter() - t_pop0)

    raw_sum = (
        rep_df[rep_df["Level"] == "RAW_FEATURE"]
        .groupby("Feature_Or_Group_ID", as_index=False)
        .agg(
            Baseline_AP=("Baseline_AP", "first"),
            Mean_Permuted_AP=("Permuted_AP", "mean"),
            Mean_Delta_AP=("Delta_AP_Importance", "mean"),
            Std_Delta_AP=("Delta_AP_Importance", "std"),
            Median_Delta_AP=("Delta_AP_Importance", "median"),
            Min_Delta_AP=("Delta_AP_Importance", "min"),
            Max_Delta_AP=("Delta_AP_Importance", "max"),
            N_Repeats=("Repeat_ID", "count"),
        )
        .rename(columns={"Feature_Or_Group_ID": "Raw_Feature_Name"})
    )
    raw_sum["Population"] = pop_label
    raw_sum["Epistemic_Status"] = ep_status
    raw_sum["Runtime_Sec"] = elapsed
    raw_sum["Rank_Permutation_AP"] = raw_sum["Mean_Delta_AP"].rank(ascending=False, method="min").astype("int64")
    raw_sum = raw_sum.sort_values("Rank_Permutation_AP").reset_index(drop=True)

    grp_sum = (
        rep_df[rep_df["Level"] == "FEATURE_GROUP"]
        .groupby("Feature_Or_Group_ID", as_index=False)
        .agg(
            Baseline_AP=("Baseline_AP", "first"),
            Mean_Permuted_AP=("Permuted_AP", "mean"),
            Mean_Delta_AP=("Delta_AP_Importance", "mean"),
            Std_Delta_AP=("Delta_AP_Importance", "std"),
            Median_Delta_AP=("Delta_AP_Importance", "median"),
            Min_Delta_AP=("Delta_AP_Importance", "min"),
            Max_Delta_AP=("Delta_AP_Importance", "max"),
            N_Repeats=("Repeat_ID", "count"),
        )
        .rename(columns={"Feature_Or_Group_ID": "Feature_Group_ID"})
    )
    grp_sum["Feature_Group"] = grp_sum["Feature_Group_ID"].map(group_names)
    grp_sum["N_Raw_Features"] = grp_sum["Feature_Group_ID"].map({k: len(v) for k, v in group_map.items()})
    grp_sum["Population"] = pop_label
    grp_sum["Epistemic_Status"] = ep_status
    grp_sum["Rank_Group_Permutation_AP"] = grp_sum["Mean_Delta_AP"].rank(ascending=False, method="min").astype("int64")
    grp_sum = grp_sum.sort_values("Rank_Group_Permutation_AP").reset_index(drop=True)
    return baseline_ap, rep_df, (raw_sum, grp_sum)


def run_permutation_importance_analysis() -> dict[str, Any]:
    """Run deterministic AP-based Raw & Grouped Permutation Importance on Validation and Test."""
    cfgs = load_task10_configs()
    pcfg = cfgs["permutation"]
    out_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["permutation_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    pipe = load_locked_main_pipeline()
    raw_cols = list(cfgs["feature_schema"]["input_features"])
    maps = build_feature_mapping_registries()
    raw_map_df = maps["raw"]
    group_map = raw_map_df.groupby("Feature_Group_ID")["Raw_Feature_Name"].apply(list).to_dict()
    group_names = raw_map_df.drop_duplicates("Feature_Group_ID").set_index("Feature_Group_ID")["Feature_Group"].to_dict()

    sr = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    fa = pd.read_parquet(resolve_project_path("data/processed/feature_set_a.parquet"))
    full = sr.merge(tgts[["order_id", "target_low_review"]], on="order_id", how="left", validate="one_to_one").merge(
        fa, on="order_id", how="left", validate="one_to_one"
    )

    val_df = full[full["Eligible_For_Validation_Selection"] == True].sort_values("order_id").reset_index(drop=True)
    test_df = full[full["nominal_split"] == "Test"].sort_values("order_id").reset_index(drop=True)

    n_rep = int(pcfg["n_repeats"])
    seed = int(pcfg["random_seed"])
    b_val, rep_val, (raw_val, grp_val) = _perm_eval_population(
        pipe, val_df, val_df["target_low_review"].to_numpy(dtype="int64"),
        raw_cols, group_map, group_names, "Effective_Validation", "PRE_REGISTERED_DESCRIPTIVE", n_rep, seed
    )
    b_tst, rep_tst, (raw_tst, grp_tst) = _perm_eval_population(
        pipe, test_df, test_df["target_low_review"].to_numpy(dtype="int64"),
        raw_cols, group_map, group_names, "Nominal_Test", "POST_HOC_EXPLORATORY", n_rep, seed
    )

    rep_all = pd.concat([rep_val, rep_tst], ignore_index=True)
    raw_all = pd.concat([raw_val, raw_tst], ignore_index=True)
    grp_all = pd.concat([grp_val, grp_tst], ignore_index=True)

    # Reproducibility replay check on first 5 features on Effective_Validation
    replay_n = int(pcfg["replay_check_features"])
    _, rep_chk, _ = _perm_eval_population(
        pipe, val_df, val_df["target_low_review"].to_numpy(dtype="int64"),
        raw_cols, {}, {}, "Effective_Validation", "TECHNICAL_VERIFICATION", n_rep, seed, perm_cols=raw_cols[:replay_n]
    )
    orig_sub = rep_val[(rep_val["Level"] == "RAW_FEATURE") & (rep_val["Feature_Or_Group_ID"].isin(raw_cols[:replay_n]))].sort_values(["Feature_Or_Group_ID", "Repeat_ID"])
    chk_sub = rep_chk[rep_chk["Level"] == "RAW_FEATURE"].sort_values(["Feature_Or_Group_ID", "Repeat_ID"])
    max_replay_diff = float(np.max(np.abs(orig_sub["Delta_AP_Importance"].to_numpy() - chk_sub["Delta_AP_Importance"].to_numpy())))
    repro_df = pd.DataFrame(
        [
            {
                "Check": f"Permutation_Replay_First_{replay_n}_Features_Val",
                "Seed": seed,
                "Repeats": n_rep,
                "Max_Abs_Delta_AP_Diff": max_replay_diff,
                "Status": "PASS" if max_replay_diff < 1e-12 else "FAIL",
            }
        ]
    )

    cfg_out = {
        "scoring": "average_precision",
        "random_seed": seed,
        "n_repeats": n_rep,
        "negative_importance_preserved": True,
        "validation_n": int(len(val_df)),
        "validation_order_hash": hashlib.sha256(",".join(val_df["order_id"].astype(str)).encode()).hexdigest(),
        "validation_baseline_ap": b_val,
        "test_n": int(len(test_df)),
        "test_order_hash": hashlib.sha256(",".join(test_df["order_id"].astype(str)).encode()).hexdigest(),
        "test_baseline_ap": b_tst,
        "feature_count_raw": len(raw_cols),
        "group_count": len(group_map),
    }
    (out_dir / "permutation_config.json").write_text(json.dumps(cfg_out, indent=2), encoding="utf-8")
    rep_all.to_csv(out_dir / "permutation_repeat_results.csv", index=False, encoding="utf-8")
    raw_all.to_csv(out_dir / "permutation_raw_importance.csv", index=False, encoding="utf-8")
    grp_all.to_csv(out_dir / "permutation_group_importance.csv", index=False, encoding="utf-8")
    repro_df.to_csv(out_dir / "permutation_reproducibility.csv", index=False, encoding="utf-8")
    return {"config": cfg_out, "repeats": rep_all, "raw": raw_all, "group": grp_all, "reproducibility": repro_df}
