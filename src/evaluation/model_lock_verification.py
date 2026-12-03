"""Main Model & Controlled Ablation Lock Integrity Verification (TASK 09.2 / DEC-042)."""

from __future__ import annotations

import json
from typing import Any

import joblib
import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


EXPECTED_MAIN_SHA256 = "8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c"
EXPECTED_THRESHOLD = 0.1547673640213468
EXPECTED_MAIN_BYTES = 21_739_115


def verify_main_model_and_ablation_locks() -> pd.DataFrame:
    """Verify immutable SHA-256 locks, threshold, feature schema, and hyperparameters before analysis."""
    adv_cfg = load_yaml_config("configs/advanced_analysis_config.yaml")["advanced_analysis"]
    main_dir = resolve_project_path("models/main_model")
    main_pipe_p = main_dir / "main_model.joblib"
    lock_obj = json.loads((main_dir / "main_model_lock.json").read_text(encoding="utf-8"))
    thr_obj = json.loads((main_dir / "threshold_config.json").read_text(encoding="utf-8"))
    schema_obj = json.loads((main_dir / "feature_schema.json").read_text(encoding="utf-8"))
    abl_lock = json.loads(
        resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8")
    )
    pre_man_p = resolve_project_path("doc/experiments/PRE_TEST_LOCK_MANIFEST.json")
    pre_sha_p = resolve_project_path("doc/experiments/PRE_TEST_LOCK_MANIFEST.sha256")
    mc = load_yaml_config("configs/model_config.yaml")
    ec = load_yaml_config("configs/evaluation_config.yaml")["evaluation"]

    actual_sha = compute_sha256(main_pipe_p)
    actual_bytes = int(main_pipe_p.stat().st_size)
    pipe = joblib.load(main_pipe_p)
    clf_params = pipe.named_steps["classifier"].get_params()
    exp_man_sha = pre_sha_p.read_text(encoding="utf-8").strip().split()[0]
    act_man_sha = compute_sha256(pre_man_p)

    # Verify identical controlled hyperparameters across A, B1, B2, B3
    fixed_hp = abl_lock["fixed_hyperparameters"]
    abl_hp_ok = True
    abl_sha_ok = True
    for var in ["A", "B1", "B2", "B3"]:
        v_info = abl_lock["variants"][var]
        vp = resolve_project_path(v_info["Pipeline_Path"])
        abl_sha_ok = abl_sha_ok and (compute_sha256(vp) == v_info["Pipeline_SHA256"])
        v_clf = joblib.load(vp).named_steps["classifier"].get_params()
        for k, val in fixed_hp.items():
            if v_clf.get(k) != val:
                abl_hp_ok = False

    checks: list[dict[str, Any]] = [
        ("LOCK_01_MAIN_MODEL_SHA256", EXPECTED_MAIN_SHA256, actual_sha, actual_sha == EXPECTED_MAIN_SHA256),
        ("LOCK_02_MAIN_MODEL_BYTES", str(EXPECTED_MAIN_BYTES), str(actual_bytes), actual_bytes == EXPECTED_MAIN_BYTES),
        ("LOCK_03_LOCKED_THRESHOLD", f"{EXPECTED_THRESHOLD:.16f}", f"{float(thr_obj['deployed_threshold']):.16f}", abs(float(thr_obj["deployed_threshold"]) - EXPECTED_THRESHOLD) < 1e-15),
        ("LOCK_04_CONFIG_MODEL_ID", "random_forest_a_after_tuning", str(mc["selection"]["selected_main_model"]), mc["selection"]["selected_main_model"] == "random_forest_a_after_tuning"),
        ("LOCK_05_CONFIG_THRESHOLD", f"{EXPECTED_THRESHOLD:.16f}", f"{float(ec['threshold_protocol']['selected_threshold']):.16f}", abs(float(ec["threshold_protocol"]["selected_threshold"]) - EXPECTED_THRESHOLD) < 1e-15),
        ("LOCK_06_FEATURE_COUNT_SET_A", "66", str(schema_obj["n_input_features"]), int(schema_obj["n_input_features"]) == 66),
        ("LOCK_07_NO_CALIBRATION", "False", str(lock_obj["calibration_applied"]), bool(lock_obj["calibration_applied"]) is False),
        ("LOCK_08_RF_HYPERPARAMETERS", "n_estimators=300,max_depth=16,min_samples_leaf=20,min_samples_split=10,max_features=sqrt,class_weight=None,random_state=42", f"n_estimators={clf_params['n_estimators']},max_depth={clf_params['max_depth']},min_samples_leaf={clf_params['min_samples_leaf']},min_samples_split={clf_params['min_samples_split']},max_features={clf_params['max_features']},class_weight={clf_params['class_weight']},random_state={clf_params['random_state']}", all(clf_params.get(k) == val for k, val in fixed_hp.items())),
        ("LOCK_09_PRE_TEST_MANIFEST_SHA", exp_man_sha, act_man_sha, exp_man_sha == act_man_sha),
        ("LOCK_10_ABLATION_SHAS_MATCH", "4/4 exact match", str(abl_sha_ok), abl_sha_ok),
        ("LOCK_11_ABLATION_HP_EQUALITY", "A=B1=B2=B3 exact match", str(abl_hp_ok), abl_hp_ok),
    ]

    df = pd.DataFrame(
        [
            {
                "Audit_ID": aid,
                "Expected": exp,
                "Observed": obs,
                "Status": "PASS" if ok else "FAIL",
                "Notes": f"Verified at TASK {adv_cfg['task_id']}",
            }
            for aid, exp, obs, ok in checks
        ]
    )
    out_p = resolve_project_path("artifacts/tables/advanced_analysis/model_lock_integrity_audit.csv")
    out_p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_p, index=False, encoding="utf-8")
    if not (df["Status"] == "PASS").all():
        raise RuntimeError(f"Model lock verification failed:\n{df[df['Status'] != 'PASS'].to_string(index=False)}")
    return df
