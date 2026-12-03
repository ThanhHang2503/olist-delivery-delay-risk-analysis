"""Deterministic Candidate Generation & Search Space Lock for TASK 07 (DEC-035 & DEC-036)."""

from __future__ import annotations

import hashlib
import itertools
import json
from typing import Any

import numpy as np
import pandas as pd

from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def _param_hash(d: dict[str, Any]) -> str:
    payload = json.dumps(d, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _make_lgbm_note(params: dict[str, Any]) -> str:
    md = int(params.get("max_depth", -1))
    nl = int(params.get("num_leaves", 31))
    notes = []
    if md > 0 and nl > (2 ** md):
        notes.append(f"num_leaves={nl} capped operationally by max_depth={md} (<= {2**md})")
    sub = float(params.get("subsample", 1.0))
    sf = int(params.get("subsample_freq", 0))
    notes.append(f"subsample={sub} active via subsample_freq={sf}")
    return "; ".join(notes)


def generate_locked_search_candidates() -> dict[str, Any]:
    """Generate identical deterministic 16/24/24/24 candidate lists across Feature Set A and B (seed=42)."""
    m_cfg = load_yaml_config("configs/model_config.yaml")
    t_cfg = load_yaml_config("configs/tuning_config.yaml")["tuning"]
    seed = int(t_cfg.get("random_seed", 42))
    ss_version = str(t_cfg.get("search_space_version", "V1.8_LOCKED"))
    n_folds = int(t_cfg.get("n_folds", 5))

    rng = np.random.default_rng(seed)
    cand_lookup = {e["id"]: e for e in m_cfg["models"]["candidates"]}

    per_family_base: dict[str, list[dict[str, Any]]] = {}

    # 1. Logistic Regression: exact 16 = 8 matched pairs (None vs balanced)
    lr_sp = cand_lookup["logistic_regression"]["search_space"]
    lr_base = []
    for c_val, sol in itertools.product(lr_sp["C"], lr_sp["solver"]):
        for cw in lr_sp["class_weight"]:
            lr_base.append(
                {
                    "C": float(c_val),
                    "solver": str(sol),
                    "class_weight": cw,
                    "max_iter": 1000,
                    "random_state": seed,
                }
            )
    assert len(lr_base) == 16
    per_family_base["logistic_regression"] = lr_base

    # 2. Decision Tree: 12 sampled base tuples x 2 weighting modes = 24
    dt_sp = cand_lookup["decision_tree"]["search_space"]
    dt_grid = list(
        itertools.product(
            dt_sp["criterion"],
            dt_sp["max_depth"],
            dt_sp["min_samples_split"],
            dt_sp["min_samples_leaf"],
            dt_sp["ccp_alpha"],
        )
    )
    dt_idx = sorted(rng.choice(len(dt_grid), size=12, replace=False).tolist())
    dt_base = []
    for idx in dt_idx:
        crit, md, mss, msl, ccp = dt_grid[idx]
        for cw in dt_sp["class_weight"]:
            dt_base.append(
                {
                    "criterion": str(crit),
                    "max_depth": md,
                    "min_samples_split": int(mss),
                    "min_samples_leaf": int(msl),
                    "ccp_alpha": float(ccp),
                    "class_weight": cw,
                    "random_state": seed,
                }
            )
    assert len(dt_base) == 24
    per_family_base["decision_tree"] = dt_base

    # 3. Random Forest: 8 sampled base tuples x 3 weighting modes = 24
    rf_sp = cand_lookup["random_forest"]["search_space"]
    rf_grid = list(
        itertools.product(
            rf_sp["n_estimators"],
            rf_sp["max_depth"],
            rf_sp["min_samples_split"],
            rf_sp["min_samples_leaf"],
            rf_sp["max_features"],
        )
    )
    rf_idx = sorted(rng.choice(len(rf_grid), size=8, replace=False).tolist())
    rf_base = []
    for idx in rf_idx:
        nest, md, mss, msl, mf = rf_grid[idx]
        for cw in rf_sp["class_weight"]:
            rf_base.append(
                {
                    "n_estimators": int(nest),
                    "max_depth": md,
                    "min_samples_split": int(mss),
                    "min_samples_leaf": int(msl),
                    "max_features": mf,
                    "class_weight": cw,
                    "n_jobs": 4,
                    "random_state": seed,
                }
            )
    assert len(rf_base) == 24
    per_family_base["random_forest"] = rf_base

    # 4. LightGBM: 12 sampled base tuples x 2 weighting modes = 24 (ensure subsample_freq=1 when subsample<1.0)
    lgb_sp = cand_lookup["lightgbm"]["search_space"]
    lgb_grid = list(
        itertools.product(
            lgb_sp["n_estimators"],
            lgb_sp["learning_rate"],
            lgb_sp["num_leaves"],
            lgb_sp["max_depth"],
            lgb_sp["min_child_samples"],
            lgb_sp["subsample"],
            lgb_sp["colsample_bytree"],
            lgb_sp["reg_alpha"],
            lgb_sp["reg_lambda"],
        )
    )
    lgb_idx = sorted(rng.choice(len(lgb_grid), size=12, replace=False).tolist())
    lgb_base = []
    for idx in lgb_idx:
        nest, lr, nl, md, mcs, sub, col, ra, rl = lgb_grid[idx]
        sub_f = float(sub)
        sub_freq = 1 if sub_f < 1.0 else 0
        for cw in lgb_sp["class_weight"]:
            lgb_base.append(
                {
                    "n_estimators": int(nest),
                    "learning_rate": float(lr),
                    "num_leaves": int(nl),
                    "max_depth": int(md),
                    "min_child_samples": int(mcs),
                    "subsample": sub_f,
                    "subsample_freq": sub_freq,
                    "colsample_bytree": float(col),
                    "reg_alpha": float(ra),
                    "reg_lambda": float(rl),
                    "class_weight": cw,
                    "n_jobs": 4,
                    "random_state": seed,
                    "verbose": -1,
                }
            )
    assert len(lgb_base) == 24
    per_family_base["lightgbm"] = lgb_base

    # Build fair A/B registry (identical hyperparameters across A and B for each family!)
    rows: list[dict[str, Any]] = []
    for fs in ["A", "B"]:
        for fam in ["logistic_regression", "decision_tree", "random_forest", "lightgbm"]:
            seen_hashes: set[str] = set()
            for order_idx, params in enumerate(per_family_base[fam], start=1):
                c_hash = _param_hash(params)
                if c_hash in seen_hashes:
                    raise ValueError(f"Duplicate candidate generated for {fam} set {fs}: {params}")
                seen_hashes.add(c_hash)
                cw = params.get("class_weight")
                w_mode = "unweighted" if cw is None else str(cw)
                cid = f"{fam[:4].upper()}_{fs}_{order_idx:02d}_{c_hash[:6]}"
                row = {
                    "Candidate_ID": cid,
                    "Model_Family": fam,
                    "Feature_Set": fs,
                    "Hyperparameters_JSON": json.dumps(params, sort_keys=True),
                    "Weighting_Mode": w_mode,
                    "Random_Seed": seed,
                    "Search_Space_Version": ss_version,
                    "Candidate_Order": order_idx,
                    "Candidate_Hash": c_hash,
                    "Planned_Folds": n_folds,
                    "Status": "PLANNED",
                }
                if fam == "lightgbm":
                    row["Algorithm_Notes"] = _make_lgbm_note(params)
                else:
                    row["Algorithm_Notes"] = "Valid library configuration"
                rows.append(row)

    reg_df = pd.DataFrame(rows)
    tun_dir = resolve_project_path("artifacts/tuning")
    tun_dir.mkdir(parents=True, exist_ok=True)
    reg_df.to_csv(tun_dir / "search_candidate_registry.csv", index=False, encoding="utf-8")

    lock_payload = {
        "search_space_version": ss_version,
        "random_seed": seed,
        "n_folds": n_folds,
        "total_candidates": int(len(reg_df)),
        "total_planned_cv_fits": int(len(reg_df) * n_folds),
        "total_planned_final_fits": 8,
        "total_planned_fits_all": int(len(reg_df) * n_folds + 8),
        "registry_sha256": hashlib.sha256((tun_dir / "search_candidate_registry.csv").read_bytes()).hexdigest(),
        "per_family_counts_per_set": {k: len(v) for k, v in per_family_base.items()},
    }
    (tun_dir / "search_space_lock.json").write_text(json.dumps(lock_payload, indent=2), encoding="utf-8")
    return {"registry_df": reg_df, "lock_payload": lock_payload}


if __name__ == "__main__":
    out = generate_locked_search_candidates()
    print(json.dumps(out["lock_payload"], indent=2))
