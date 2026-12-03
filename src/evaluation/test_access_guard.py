"""Immutable Pre-Test Lock, Manifest Generator, and Test Access Guard (TASK 08.6-08.8 / DEC-039..041)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any

import pandas as pd
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.training.dataset_loader import load_experimental_data, log_test_access
from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


def write_exp02_and_task09_pre_test_docs(ablation_lock: dict[str, Any]) -> None:
    """Finalize EXP_02_FINAL_PRE_TEST_PROTOCOL.md and TASK_09_ANALYSIS_PRE_TEST_PLAN.md BEFORE Test."""
    vars_info = ablation_lock["variants"]
    rows_md = []
    for k in ["A", "B1", "B2", "B3"]:
        v = vars_info[k]
        rows_md.append(
            f"| `{k}` | `{v['Model_ID']}` | {v['N_Input_Features']} | {v['N_Transformed_Features']} | "
            f"{v['Locked_Opt_Threshold']:.8f} | {v['Val_AP']:.6f} | `{v['Source_Mode']}` | `{v['Pipeline_SHA256'][:16]}...` |"
        )
    exp02_md = f"""# GIAO THỨC EXP-PROP-02 CHÍNH THỨC TRƯỚC KHI MỞ TEST (`EXP_02_FINAL_PRE_TEST_PROTOCOL`)

- **Trạng thái:** `LOCKED_BEFORE_TEST_UNLOCK` (`DEC-040`)
- **Cấu trúc so sánh chính:** `Feature Set B (93)` vs `Feature Set A (66)` trên cùng họ mô hình (`Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM`) và **Controlled Ablation A / B1 / B2 / B3** dùng cố định siêu tham số `RAND_A_19_4a7180`.
- **Siêu tham số cố định cho Ablation (`RAND_A_19`):** `n_estimators=300, max_depth=16, min_samples_leaf=20, min_samples_split=10, max_features='sqrt', class_weight=None, n_jobs=4, random_state=42`.
- **Metric chính:** `Average Precision (AP)` với ngưỡng có ý nghĩa thực tế `ΔAP >= 0.005` (`DEC-025`).
- **Kiểm định thống kê ở TASK 09:** `Paired Block Bootstrap` `2,000` lần lặp theo ngày (`seed=42`, `CI 95%`) + `Holm-Bonferroni` (`alpha=0.05`).
- **7 phân khúc lịch sử phân tích tại TASK 09:** Seller Cold-Start (`0`), Seller Thin (`1–4`), Seller Sufficient (`>=5`), Route Cold-Start (`0`), Route Thin (`1–4`), Route Sufficient (`>=5`), Mixed Cold-Start (`>=1` đầu cold-start).

## Bảng cấu hình Controlled Ablation đã khóa trước Test

| Variant | Model_ID | Features | Transformed | Locked Threshold | Val AP | Nguồn | SHA-256 Prefix |
|---|---|---:|---:|---:|---:|---|---|
{chr(10).join(rows_md)}
"""
    resolve_project_path("doc/experiments/EXP_02_FINAL_PRE_TEST_PROTOCOL.md").write_text(exp02_md, encoding="utf-8")

    task09_md = """# KẾ HOẠCH PHÂN TÍCH TASK 09 ĐÃ KHÓA TRƯỚC KHI MỞ TEST

1. **Nguyên tắc chống p-hacking & sửa giả thuyết:** Mọi thống kê bootstrap `2,000` lần (`EXP-PROP-02`), Error Analysis, Độ nhạy Threshold (`cost-sensitive`), Độ nhạy `96` đơn xung đột review và phân tích Cold-start/Rolling-vs-Frozen History đều dùng trực tiếp frozen Test predictions (`exp02_test_paired_predictions.parquet` & `main_model_test_error_population.parquet`) sinh từ TASK 08.
2. **Bắt buộc giữ nguyên Main Model (`random_forest_a_after_tuning`) và ngưỡng `0.1547673640213468`:** Tuyệt đối không chọn lại mô hình hay chỉnh threshold sau khi mở Test.
3. **Danh mục phân tích khóa sẵn:**
   - Error Analysis: FP/FN taxonomy theo bang, tuyến, mùa vụ, độ trễ ước lượng, multi-seller, missing distance/weight.
   - Controlled Ablation A -> B1 -> B2 -> B3 Paired Bootstrap CI 95% & 7 historical segments.
   - Calibration & Cost-Sensitive Threshold Sensitivity (`FN:FP = 2:1, 3:1, 5:1`).
   - Review Conflict Sensitivity (`96` đơn xung đột) & Frozen-vs-Rolling History Sensitivity.
"""
    resolve_project_path("doc/experiments/TASK_09_ANALYSIS_PRE_TEST_PLAN.md").write_text(task09_md, encoding="utf-8")


def build_pre_test_registry_and_manifest() -> dict[str, Any]:
    """Create pre_test_model_registry.csv (19 pipelines), update lock configs, and emit SHA-256 sealed manifest."""
    fe_cfg = load_yaml_config("configs/final_evaluation_config.yaml")["final_evaluation"]
    mc_cfg = load_yaml_config("configs/main_model_config.yaml")["main_model"]
    main_lock = json.loads(resolve_project_path("models/main_model/main_model_lock.json").read_text(encoding="utf-8"))
    abl_lock = json.loads(resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").read_text(encoding="utf-8"))
    serial_df = pd.read_csv(resolve_project_path("artifacts/metrics/trained/serialization_reload_validation.csv"))
    thr_reg = pd.read_csv(resolve_project_path("artifacts/metrics/candidate_threshold_registry.csv")).set_index("Model_ID")
    dummy_meta = pd.read_csv(resolve_project_path("artifacts/metrics/model_comparison_registry.csv"))
    dummy_opt_thr = float(
        dummy_meta.loc[
            (dummy_meta["Model_ID"] == "dummy_prior")
            & (dummy_meta["Threshold_Protocol"] == "BASELINE_THRESHOLD_ONLY_MAX_F1"),
            "Threshold",
        ].iloc[0]
    )

    registry_rows = [
        {
            "Registry_Order": 1,
            "Model_ID": "dummy_prior",
            "Model_Family": "DUMMY_BASELINE",
            "Feature_Set": "A_B_INVARIANT",
            "Training_Stage": "BASELINE",
            "Role": "OFFICIAL_BASELINE",
            "Pipeline_Path": "models/baseline/dummy_prior.joblib",
            "Pipeline_SHA256": compute_sha256(resolve_project_path("models/baseline/dummy_prior.joblib")),
            "N_Input_Features": 66,
            "Reference_Threshold": 0.50,
            "Locked_Opt_Threshold": dummy_opt_thr,
            "Include_In_17_Official_Eval": True,
            "Include_In_EXP_PROP_02": False,
        }
    ]

    rank_meta = pd.read_csv(resolve_project_path("artifacts/metrics/trained/provisional_candidate_ranking.csv")).set_index("Model_ID")
    order_idx = 2
    for _, r in serial_df.iterrows():
        mid = str(r["model_id"])
        rm = rank_meta.loc[mid]
        is_main = mid == mc_cfg["model_id"]
        in_abl = mid in ("random_forest_a_after_tuning", "random_forest_b_after_tuning")
        role = "LOCKED_MAIN_MODEL" if is_main else "CANDIDATE_EVAL_ONLY"
        registry_rows.append(
            {
                "Registry_Order": order_idx,
                "Model_ID": mid,
                "Model_Family": str(rm["Model_Family"]),
                "Feature_Set": str(rm["Feature_Set"]),
                "Training_Stage": str(rm["Training_Stage"]),
                "Role": role,
                "Pipeline_Path": str(r["pipeline_rel_path"]),
                "Pipeline_SHA256": compute_sha256(resolve_project_path(r["pipeline_rel_path"])),
                "N_Input_Features": 66 if str(rm["Feature_Set"]) == "A" else 93,
                "Reference_Threshold": 0.50,
                "Locked_Opt_Threshold": float(thr_reg.loc[mid, "Optimized_Threshold"]),
                "Include_In_17_Official_Eval": True,
                "Include_In_EXP_PROP_02": bool(in_abl),
            }
        )
        order_idx += 1

    for var in ["B1", "B2"]:
        v = abl_lock["variants"][var]
        registry_rows.append(
            {
                "Registry_Order": order_idx,
                "Model_ID": v["Model_ID"],
                "Model_Family": "random_forest",
                "Feature_Set": var,
                "Training_Stage": "CONTROLLED_ABLATION",
                "Role": "CONTROLLED_ABLATION_VARIANT",
                "Pipeline_Path": v["Pipeline_Path"],
                "Pipeline_SHA256": v["Pipeline_SHA256"],
                "N_Input_Features": int(v["N_Input_Features"]),
                "Reference_Threshold": 0.50,
                "Locked_Opt_Threshold": float(v["Locked_Opt_Threshold"]),
                "Include_In_17_Official_Eval": False,
                "Include_In_EXP_PROP_02": True,
            }
        )
        order_idx += 1

    reg_df = pd.DataFrame(registry_rows)
    met_dir = resolve_project_path("artifacts/metrics/final_evaluation")
    met_dir.mkdir(parents=True, exist_ok=True)
    reg_path = met_dir / "pre_test_model_registry.csv"
    reg_df.to_csv(reg_path, index=False, encoding="utf-8")

    # Update selection/threshold lock configs ONLY AFTER Main Model & Ablation Locks exist
    mc_p = resolve_project_path("configs/model_config.yaml")
    mc_yaml = yaml.safe_load(mc_p.read_text(encoding="utf-8"))
    mc_yaml["selection"]["selected_main_model"] = mc_cfg["model_id"]
    mc_p.write_text(yaml.safe_dump(mc_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")

    ec_p = resolve_project_path("configs/evaluation_config.yaml")
    ec_yaml = yaml.safe_load(ec_p.read_text(encoding="utf-8"))
    ec_yaml["evaluation"]["threshold_protocol"]["selected_threshold"] = float(mc_cfg["thresholds"]["deployed_default"])
    ec_p.write_text(yaml.safe_dump(ec_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")

    pol_p = resolve_project_path("data/metadata/test_access_policy.yaml")
    pol_yaml = yaml.safe_load(pol_p.read_text(encoding="utf-8"))
    pol_yaml["status"] = "PRE_TEST_LOCKED_READY_FOR_EVALUATION"
    pol_yaml["main_model_locked"] = mc_cfg["model_id"]
    pol_yaml["threshold_locked"] = float(mc_cfg["thresholds"]["deployed_default"])
    pol_p.write_text(yaml.safe_dump(pol_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")

    # Pre-Test Gate verification checks
    followup_df = pd.read_csv(resolve_project_path("artifacts/tables/final_evaluation/task07_followup_register.csv"))
    gate_checks = [
        ("G01_PREFLIGHT_W43_W49", bool((followup_df["Status"] == "PASS").all()), "All W43-W49 follow-ups PASS"),
        ("G02_MAIN_MODEL_SELECTION_DOC", resolve_project_path("doc/experiments/MAIN_MODEL_SELECTION_DECISION.md").exists(), "Decision doc recorded pre-Test"),
        ("G03_MAIN_MODEL_SHA_MATCH", main_lock["main_model_joblib_sha256"] == mc_cfg["source_pipeline_sha256"], "Byte-exact Main Model SHA-256 match"),
        ("G04_VAL_PARITY_LT_1E12", float(main_lock["validation_reload_parity_max_abs_diff"]) < 1e-12, f"Max diff={main_lock['validation_reload_parity_max_abs_diff']}"),
        ("G05_ABLATION_LOCKED", resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json").exists(), "A/B1/B2/B3 locked"),
        ("G06_PRE_TEST_REGISTRY_19", len(reg_df) == 19 and int(reg_df["Include_In_17_Official_Eval"].sum()) == 17, "17 official states + 2 B1/B2 = 19 distinct pipelines"),
        ("G07_NO_PREMATURE_TEST_READ", "AUTHORIZED_TEST_READ" not in set(pd.read_csv(resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv"))["Access_Type"]), "0 prior AUTHORIZED_TEST_READ rows"),
    ]
    gate_df = pd.DataFrame(
        [{"Gate_Check_ID": g, "Passed": bool(p), "Status": "PASS" if p else "FAIL", "Notes": n} for g, p, n in gate_checks]
    )
    gate_df.to_csv(met_dir / "pre_test_gate_results.csv", index=False, encoding="utf-8")
    if not bool(gate_df["Passed"].all()):
        raise RuntimeError(f"Pre-Test Gate failed:\n{gate_df.to_string(index=False)}")

    # Build immutable PRE_TEST_LOCK_MANIFEST.json + .sha256
    manifest = {
        "manifest_version": "1.0",
        "gate_status": "PRE_TEST_GATE_PASS",
        "locked_at": datetime.now().isoformat(timespec="seconds"),
        "dataset_version": fe_cfg["dataset_version"],
        "split_version": fe_cfg["split_version"],
        "cv_version": fe_cfg["cv_version"],
        "main_model": {
            "model_id": mc_cfg["model_id"],
            "main_model_sha256": main_lock["main_model_joblib_sha256"],
            "locked_threshold": float(mc_cfg["thresholds"]["deployed_default"]),
            "feature_schema_sha16": main_lock["feature_schema_sha16"],
        },
        "ablation_lock_sha256": compute_sha256(resolve_project_path("models/experiments/exp_prop_02/controlled_ablation_lock.json")),
        "pre_test_registry_sha256": compute_sha256(reg_path),
        "processed_parquets_sha256": {
            r["Relative_Path"]: r["SHA256"]
            for _, r in pd.read_csv(resolve_project_path("data/metadata/processed_data_manifest.csv")).iterrows()
        },
        "registered_models": reg_df[["Model_ID", "Pipeline_Path", "Pipeline_SHA256", "Locked_Opt_Threshold"]].to_dict(orient="records"),
    }
    man_json_p = resolve_project_path(fe_cfg["pre_test_manifest_path"])
    man_txt = json.dumps(manifest, indent=2)
    man_json_p.write_text(man_txt, encoding="utf-8")
    man_sha = compute_sha256(man_json_p)
    resolve_project_path(fe_cfg["pre_test_manifest_sha256_path"]).write_text(
        f"{man_sha}  PRE_TEST_LOCK_MANIFEST.json\n", encoding="utf-8"
    )
    return manifest


def verify_pre_test_gate_before_test_unlock() -> dict[str, Any]:
    """Hard enforcement guard: verify SHA-256 sealed Pre-Test Lock Manifest and all 19 pipeline hashes before reading Test."""
    fe_cfg = load_yaml_config("configs/final_evaluation_config.yaml")["final_evaluation"]
    man_p = resolve_project_path(fe_cfg["pre_test_manifest_path"])
    sha_p = resolve_project_path(fe_cfg["pre_test_manifest_sha256_path"])
    gate_p = resolve_project_path("artifacts/metrics/final_evaluation/pre_test_gate_results.csv")
    if not (man_p.exists() and sha_p.exists() and gate_p.exists()):
        raise RuntimeError("TEST ACCESS REFUSED: Pre-Test Lock Manifest or Gate results missing.")

    expected_man_sha = sha_p.read_text(encoding="utf-8").strip().split()[0]
    actual_man_sha = compute_sha256(man_p)
    if expected_man_sha != actual_man_sha:
        raise RuntimeError(f"TEST ACCESS REFUSED: PRE_TEST_LOCK_MANIFEST.sha256 mismatch ({expected_man_sha} != {actual_man_sha})")

    manifest = json.loads(man_p.read_text(encoding="utf-8"))
    if manifest.get("gate_status") != "PRE_TEST_GATE_PASS":
        raise RuntimeError("TEST ACCESS REFUSED: Manifest gate_status != PRE_TEST_GATE_PASS.")

    gate_df = pd.read_csv(gate_p)
    if not bool(gate_df["Passed"].all()):
        raise RuntimeError("TEST ACCESS REFUSED: pre_test_gate_results.csv contains failed gates.")

    # Verify all 19 registered model hashes still match disk byte-for-byte
    for entry in manifest["registered_models"]:
        disk_sha = compute_sha256(resolve_project_path(entry["Pipeline_Path"]))
        if disk_sha != entry["Pipeline_SHA256"]:
            raise RuntimeError(f"TEST ACCESS REFUSED: Pipeline hash altered for {entry['Model_ID']}")

    # Verify Main Model SHA matches manifest
    disk_main_sha = compute_sha256(resolve_project_path("models/main_model/main_model.joblib"))
    if disk_main_sha != manifest["main_model"]["main_model_sha256"]:
        raise RuntimeError("TEST ACCESS REFUSED: models/main_model/main_model.joblib hash mismatch.")

    return manifest


def load_locked_test_features_only() -> dict[str, Any]:
    """Stage A Test Read: Load Test feature matrices + order_id/timestamp ONLY (without reading y_true/target metrics)."""
    verify_pre_test_gate_before_test_unlock()
    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    fb = pd.read_parquet(resolve_project_path("data/processed/feature_set_b.parquet"))

    test_split = split_reg[split_reg["nominal_split"] == "Test"].copy().reset_index(drop=True)
    merged = test_split.merge(fb, on="order_id", how="left", validate="one_to_one")
    all_b_cols = [c for c in fb.columns if c != "order_id"]

    ts_now = datetime.now().isoformat(timespec="seconds")
    log_test_access(
        task_id="TASK_08",
        purpose="Stage A Controlled Test Unlock: Read locked Test feature columns ONLY for frozen prediction generation (no y_true read)",
        access_type="AUTHORIZED_TEST_READ",
        authorized_scope="Nominal Test (14,171 orders) features ONLY",
        result="ALLOWED_TEST_UNLOCKED_FEATURES_ONLY",
        notes=f"Pre-Test Gate PASS verified; feature read timestamp={ts_now}",
    )
    return {
        "order_ids": merged["order_id"].astype(str).copy(),
        "prediction_timestamps": pd.to_datetime(merged["prediction_timestamp"]).copy(),
        "X_test_all_b": merged[all_b_cols].copy(),
        "all_b_cols": all_b_cols,
        "test_count": len(merged),
        "feature_read_timestamp": ts_now,
    }


def load_locked_test_target_for_frozen_eval() -> pd.DataFrame:
    """Stage B Test Read: Load Test y_true ONLY AFTER frozen predictions are saved on disk."""
    verify_pre_test_gate_before_test_unlock()
    # Confirm Stage A frozen predictions already exist on disk
    pred_dir = resolve_project_path("artifacts/predictions/final_evaluation")
    reg_df = pd.read_csv(resolve_project_path("artifacts/metrics/final_evaluation/pre_test_model_registry.csv"))
    for _, r in reg_df.iterrows():
        p = pred_dir / f"{r['Model_ID']}_test_predictions.parquet"
        if not p.exists():
            raise RuntimeError(f"Stage B refused: Frozen Stage A prediction missing for {r['Model_ID']}: {p}")

    split_reg = pd.read_parquet(resolve_project_path("data/processed/splits/split_registry.parquet"))
    tgts = pd.read_parquet(resolve_project_path("data/processed/model_targets.parquet"))
    test_tgt = (
        split_reg[split_reg["nominal_split"] == "Test"][["order_id", "prediction_timestamp", "nominal_split"]]
        .merge(
            tgts[["order_id", "target_low_review", "review_score", "has_review_binary_conflict", "label_available_at"]],
            on="order_id",
            how="left",
            validate="one_to_one",
        )
        .reset_index(drop=True)
    )
    ts_now = datetime.now().isoformat(timespec="seconds")
    log_test_access(
        task_id="TASK_08",
        purpose="Stage B Controlled Test Target Read: Join y_true against frozen Test predictions ONLY for locked evaluation metrics",
        access_type="AUTHORIZED_TEST_READ",
        authorized_scope="Nominal Test (14,171 orders) y_true ONLY post-prediction freeze",
        result="ALLOWED_TEST_TARGET_EVALUATION",
        notes=f"All 19 frozen prediction files verified on disk; target read timestamp={ts_now}",
    )
    # Mark test_access_policy status after authorized evaluation
    pol_p = resolve_project_path("data/metadata/test_access_policy.yaml")
    pol_yaml = yaml.safe_load(pol_p.read_text(encoding="utf-8"))
    pol_yaml["status"] = "TEST_UNLOCKED_FOR_LOCKED_EVALUATION"
    pol_yaml["test_unlocked_at"] = ts_now
    pol_p.write_text(yaml.safe_dump(pol_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return test_tgt
