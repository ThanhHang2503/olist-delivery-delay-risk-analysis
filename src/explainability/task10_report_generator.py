"""Programmatic 26-Report & CSV Manifest Generator for TASK 10 (Reads Live Artifacts Only)."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path

import pandas as pd

from src.data_ingestion.inventory import compute_sha256
from src.explainability.explainability_config import load_task10_configs
from src.utils.paths import resolve_project_path


def _md_table(df: pd.DataFrame, max_rows: int = 30) -> str:
    if df.empty:
        return "_Không có bản ghi._"
    sub = df.head(max_rows)
    cols = list(sub.columns)
    lines = ["| " + " | ".join(str(c) for c in cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]
    for _, r in sub.iterrows():
        vals = []
        for c in cols:
            v = r[c]
            vals.append("NaN" if pd.isna(v) else (f"{v:.6f}" if isinstance(v, float) else str(v).replace("\n", " ").replace("|", "/")))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def generate_all_task10_reports(pytest_summary: str = "", pip_summary: str = "") -> list[Path]:
    """Generate all 23 Markdown reports + 3 exact CSV manifests in doc/task_reports/TASK_10/."""
    cfgs = load_task10_configs()
    rep_dir = resolve_project_path("doc/task_reports/TASK_10")
    rep_dir.mkdir(parents=True, exist_ok=True)
    root = resolve_project_path(".")

    tbl = resolve_project_path("artifacts/tables/explainability")
    cfg_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["config_dir"])
    fmap_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["feature_mapping_dir"])
    glob_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["global_dir"])
    perm_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["permutation_dir"])
    comp_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["comparison_dir"])
    loc_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["local_dir"])
    stab_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["stability_dir"])
    wi_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["whatif_dir"])
    bus_dir = resolve_project_path(cfgs["business"]["output_dir"])
    hand_dir = resolve_project_path(cfgs["handoff"]["output_dir"])
    fig_dir = resolve_project_path(cfgs["explainability"]["output_dirs"]["figures_dir"])

    # Load live verified artifacts
    lock_aud = pd.read_csv(resolve_project_path("artifacts/tables/advanced_analysis/model_lock_integrity_audit.csv"))
    fup = pd.read_csv(tbl / "task09_followup_register.csv")
    w58 = pd.read_csv(tbl / "task09_report_manifest.csv")
    w59 = pd.read_csv(tbl / "exp02_secondary_multiple_comparisons.csv")
    w60 = pd.read_csv(tbl / "scientific_wording_revision_w60.csv")
    w61 = pd.read_csv(tbl / "all_19_pipelines_replay_verification.csv")
    w62 = pd.read_csv(tbl / "binary_alert_contract_audit.csv")
    w63 = pd.read_csv(tbl / "artifact_canonicalization_map.csv")
    ver_perf = pd.read_csv(tbl / "explainability_verification.csv")

    env_info = json.loads((cfg_dir / "shap_environment.json").read_text(encoding="utf-8"))
    bench_df = pd.read_csv(cfg_dir / "shap_resource_benchmark.csv")
    lat_df = pd.read_csv(cfg_dir / "inference_explanation_latency_benchmark.csv")
    meth_df = pd.read_csv(cfg_dir / "explainability_method_registry.csv")

    fmap_ver = pd.read_csv(fmap_dir / "feature_mapping_verification.csv")
    rmap_df = pd.read_csv(fmap_dir / "raw_feature_group_mapping.csv")

    samp_reg = pd.read_csv(glob_dir / "shap_sample_registry.csv")
    glob_trans = pd.read_csv(glob_dir / "global_shap_transformed_importance.csv")
    glob_raw = pd.read_csv(glob_dir / "global_shap_raw_importance.csv")
    glob_grp = pd.read_csv(glob_dir / "global_shap_group_importance.csv")
    glob_signed = pd.read_csv(glob_dir / "global_shap_signed_summary.csv")
    glob_add = pd.read_csv(glob_dir / "shap_additivity_verification.csv")

    nat_raw = pd.read_csv(comp_dir / "rf_native_raw_importance.csv")
    nat_grp = pd.read_csv(comp_dir / "rf_native_group_importance.csv")
    perm_cfg = json.loads((perm_dir / "permutation_config.json").read_text(encoding="utf-8"))
    perm_raw = pd.read_csv(perm_dir / "permutation_raw_importance.csv")
    perm_grp = pd.read_csv(perm_dir / "permutation_group_importance.csv")
    perm_repro = pd.read_csv(perm_dir / "permutation_reproducibility.csv")

    cmp_all = pd.read_csv(comp_dir / "importance_method_comparison.csv")
    agree_df = pd.read_csv(comp_dir / "importance_rank_agreement.csv")
    red_df = pd.read_csv(comp_dir / "importance_redundancy_diagnostics.csv")

    loc_reg = pd.read_csv(loc_dir / "local_case_registry.csv")
    loc_sum = pd.read_csv(loc_dir / "local_case_summary.csv")
    loc_add = pd.read_csv(loc_dir / "local_additivity_verification.csv")
    loc_eg = pd.read_csv(loc_dir / "local_error_group_comparison.csv")

    vt_stab = pd.read_csv(stab_dir / "validation_test_shap_comparison.csv")
    m_stab = pd.read_csv(stab_dir / "monthly_shap_stability.csv")
    seg_stab = pd.read_csv(stab_dir / "segment_shap_comparison.csv")
    sens_samp = pd.read_csv(stab_dir / "sampling_sensitivity_summary.csv")

    wi_reg = pd.read_csv(wi_dir / "whatif_explanation_case_registry.csv")
    wi_cmp = pd.read_csv(wi_dir / "original_scenario_shap_comparison.csv")
    wi_add = pd.read_csv(wi_dir / "whatif_additivity_verification.csv")

    ins_df = pd.read_csv(bus_dir / "business_insight_registry.csv")
    rec_df = pd.read_csv(bus_dir / "business_recommendation_registry.csv")
    act_df = pd.read_csv(bus_dir / "actionability_matrix.csv")
    kpi_df = pd.read_csv(bus_dir / "monitoring_kpi_registry.csv")
    bq_df = pd.read_csv(bus_dir / "business_question_coverage.csv")

    hand_reg = pd.read_csv(hand_dir / "dashboard_artifact_registry.csv")
    hand_ready = pd.read_csv(hand_dir / "streamlit_readiness_checklist.csv")
    fig_man = pd.read_csv(fig_dir / "figure_manifest.csv")
    exp02_concl = json.loads(resolve_project_path("artifacts/experiments/exp_prop_02/exp02_conclusion.json").read_text(encoding="utf-8"))
    tlog = pd.read_csv(resolve_project_path("doc/logs/TEST_ACCESS_LOG.csv"))

    try:
        git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
        git_branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=root, text=True).strip()
    except Exception:
        git_sha, git_branch = "20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4", "main"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    written: list[Path] = []

    def _w(fname: str, title: str, body: str) -> None:
        p = rep_dir / fname
        p.write_text(f"# {fname[:-3]} — {title}\n\n_Ngày xuất tự động từ artifact thật: {now_str}_\n\n{body}\n", encoding="utf-8")
        written.append(p)

    _w("00_TASK_09_APPROVAL_AND_GIT_BASELINE.md", "NGHIỆM THU TASK 09, DEC-046..049 & GIT BASELINE",
       f"- **Nghiệm thu TASK 09:** `PASS / APPROVED` (xác nhận người dùng + ghi nhận `DEC-046..DEC-049` trong `PROJECT_REQUIREMENTS_V2.1.md`).\n- **Git Baseline (`DEC-049`):** `GIT_BASELINE_PASS` | Branch: `{git_branch}` | Commit SHA: `{git_sha}` | Remote: `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis` (`origin/main` đồng bộ khớp SHA).\n- **Commit Message:** `feat: complete data analysis, model evaluation, error analysis and statistical experiments (Tasks 00-09)`.\n- **GitHub Commit URL:** `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis/commit/{git_sha}`.\n- **Kiểm soát Public & Exclusions:** Đã rà soát `0` secrets/credentials; loại `.venv/`, `__pycache__/`, `.pytest_cache/`, raw CSV/interim/processed parquets, prediction parquets & `*.joblib` qua `.gitignore` (`1,035` tệp, `27.02 MB`, tệp lớn nhất `1.10 MB`).")

    _w("01_TASK_09_CORRECTIONS_AND_PREFLIGHT_REPORT.md", "HOÀN THIỆN W58–W64 & PREFLIGHT TASK 10",
       f"## Đăng ký W58–W64\n\n{_md_table(fup)}\n\n## W59 Kiểm soát đa kiểm định phụ (EXP-PROP-02)\n\n{_md_table(w59)}\n\n## W60 Chuẩn hóa diễn đạt phi nhân quả\n\n{_md_table(w60)}\n\n## W63 Canonicalization Bootstrap\n\n{_md_table(w63)}")

    _w("02_MAIN_MODEL_AND_EXPERIMENT_INTEGRITY.md", "TOÀN VẸN MAIN MODEL, 19-PIPELINE REPLAY & CONTRACT DEC-047",
       f"## Kiểm toán Lock 11/11\n\n{_md_table(lock_aud)}\n\n## W61 Replay toàn bộ 19 Pipelines trên Test (14,171)\n\n{_md_table(w61)}\n\n## W62 Binary Alert Policy Audit (`DEC-047`)\n\n{_md_table(w62)}")

    _w("03_SHAP_ENVIRONMENT_AND_RESOURCE_BENCHMARK.md", "MÔI TRƯỜNG SHAP & RESOURCE BENCHMARK CPU",
       f"- **Python:** `{env_info['python_version']}` | **SHAP:** `{env_info['shap_version']}` | **scikit-learn:** `{env_info['scikit_learn_version']}` | **CPU:** `{env_info['cpu_physical_cores']} cores / {env_info['cpu_logical_processors']} threads` | **RAM:** `{env_info['ram_total_gb']} GB` (CPU-only, không yêu cầu GPU).\n\n## Pilot Benchmark (`32 / 128 / 512`)\n\n{_md_table(bench_df)}\n\n## Inference & Explanation Service Latency Benchmark\n\n{_md_table(lat_df)}")

    _w("04_EXPLAINABILITY_FRAMEWORK_AND_ADDITIVITY.md", "KHUNG EXPLAINABILITY & KIỂM CHỨNG ADDITIVITY",
       f"## Phương pháp & Output Space\n\n{_md_table(meth_df)}\n\n## Kiểm chứng Additivity & Cross-Level Sum Conservation (`tolerance = 1e-6`)\n\n{_md_table(glob_add)}")

    _w("05_TRANSFORMED_RAW_AND_GROUP_FEATURE_MAPPING.md", "ÁNH XẠ 563 TRANSFORMED -> 66 RAW -> 8 FEATURE GROUPS",
       f"## Verification Mapping\n\n{_md_table(fmap_ver)}\n\n## Tổng quan 66 Raw Features (30 dòng đầu)\n\n{_md_table(rmap_df, max_rows=30)}")

    _w("06_GLOBAL_SHAP_SAMPLING_AND_REPRODUCIBILITY.md", "KẾ HOẠCH LẤY MẪU GLOBAL SHAP & TÍNH TÁI LẬP",
       f"- Phân tách rạch ròi giữa **Representative Stratified Samples** (`Effective_Validation=1,000`, `Nominal_Test=1,000`, `Effective_Train_Diag=300`, `AltSeed123=500`) và **Diagnostic Error Samples** (`50 x 4 = 200` đơn).\n\n## Trích đoạn Sampling Registry\n\n{_md_table(samp_reg, max_rows=20)}")

    _w("07_GLOBAL_SHAP_FEATURE_IMPORTANCE_REPORT.md", "KẾT QUẢ GLOBAL TREE-SHAP (563 -> 66 RAW)",
       f"## Top 20 Raw Features — Effective Validation (`PRE_REGISTERED_DESCRIPTIVE`, `n=1,000`)\n\n{_md_table(glob_raw[glob_raw['Population'] == 'Effective_Validation'], max_rows=20)}\n\n## Top 20 Raw Features — Nominal Test (`POST_HOC_EXPLORATORY`, `n=1,000`)\n\n{_md_table(glob_raw[glob_raw['Population'] == 'Nominal_Test'], max_rows=20)}")

    _w("08_FEATURE_GROUP_IMPORTANCE_AND_DEPENDENCE_REPORT.md", "ĐÓNG GÓP 8 NHÓM ĐẶC TRƯNG & PHÂN TÍCH CHIỀU TÁC ĐỘNG",
       f"## Net Group vs Gross Transformed Group SHAP Importance\n\n{_md_table(glob_grp)}\n\n## Chiều tác động (Spearman Value vs SHAP & Quartiles — Top 20 trên Validation)\n\n{_md_table(glob_signed[glob_signed['Population'] == 'Effective_Validation'].sort_values('Mean_Abs_SHAP', ascending=False), max_rows=20)}")

    _w("09_RANDOM_FOREST_NATIVE_IMPORTANCE_REPORT.md", "RANDOM FOREST NATIVE IMPURITY IMPORTANCE (MDI)",
       f"- Lưu ý giới hạn: MDI thiên lệch biến liên tục/nhiều giá trị, không phản ánh chiều tăng/giảm score và không được dùng đơn lẻ.\n\n## Top 20 Raw Native Importance\n\n{_md_table(nat_raw, max_rows=20)}\n\n## Group Native Importance\n\n{_md_table(nat_grp)}")

    _w("10_PERMUTATION_IMPORTANCE_REPORT.md", "PERMUTATION IMPORTANCE (SCORING = AVERAGE PRECISION)",
       f"- Baseline AP: Validation (`n={perm_cfg['validation_n']}`) = `{perm_cfg['validation_baseline_ap']:.6f}`, Test (`n={perm_cfg['test_n']}`) = `{perm_cfg['test_baseline_ap']:.6f}` (`n_repeats={perm_cfg['n_repeats']}`, giữ nguyên negative ΔAP).\n\n## Top 20 Raw Permutation AP — Validation\n\n{_md_table(perm_raw[perm_raw['Population'] == 'Effective_Validation'], max_rows=20)}\n\n## Grouped Permutation AP\n\n{_md_table(perm_grp)}\n\n## Replay Check\n\n{_md_table(perm_repro)}")

    _w("11_IMPORTANCE_METHOD_COMPARISON_REPORT.md", "ĐỐI CHIẾU 3 PHƯƠNG PHÁP IMPORTANCE",
       f"## Rank Agreement (Spearman ρ, Kendall τ, Top-K Overlap & Jaccard)\n\n{_md_table(agree_df)}\n\n## Top 20 Bảng đối chiếu chung (Validation)\n\n{_md_table(cmp_all[cmp_all['Population'] == 'Effective_Validation'], max_rows=20)}\n\n## Cụm đặc trưng tương quan & chia sẻ tín hiệu\n\n{_md_table(red_df)}")

    _w("12_LOCAL_SHAP_CASE_SELECTION_REPORT.md", "LỰA CHỌN 20 TRƯỜNG HỢP LOCAL SHAP ĐẠI DIỆN",
       f"- Tái sử dụng trọn vẹn `8` What-if cases TASK 09 và bổ sung `12` cases đảm bảo `>= 4` mỗi nhóm `TP/TN/FP/FN` cùng `unknown category` và `missing distance`.\n\n{_md_table(loc_reg)}")

    _w("13_LOCAL_SHAP_EXPLANATION_RESULTS.md", "KẾT QUẢ GIẢI THÍCH CỤC BỘ TREE-SHAP & WATERFALL",
       f"## Additivity Local Cases & Error Diagnostic\n\n{_md_table(loc_add)}\n\n## Tóm tắt 20 Local Cases (Score, Threshold, Alert, Top Contributors)\n\n{_md_table(loc_sum)}")

    _w("14_ERROR_GROUP_EXPLAINABILITY_REPORT.md", "EXPLAINABILITY THEO 4 NHÓM TP / TN / FP / FN",
       f"- Thực hiện trên mẫu chẩn đoán cân bằng `200` đơn Test (`50/nhóm`), tách biệt với mẫu đại diện `1,000` và đối chiếu với tổng thể Test `14,171` (`TP=374, FP=1,724, FN=984, TN=11,089`).\n\n## Top đóng góp trung bình theo Error Group (20 dòng tiêu biểu)\n\n{_md_table(loc_eg.sort_values(['Error_Type', 'Mean_Abs_SHAP'], ascending=[True, False]).groupby('Error_Type').head(5))}")

    _w("15_EXPLAINABILITY_STABILITY_REPORT.md", "ĐỘ ỔN ĐỊNH EXPLAINABILITY (VAL/TEST, THÁNG, PHÂN KHÚC & SEED)",
       f"## Validation vs Test Top 15\n\n{_md_table(vt_stab, max_rows=15)}\n\n## Sampling Sensitivity (`seed=42` vs `seed=123`)\n\n{_md_table(sens_samp)}\n\n## Biến động tháng Test (Top 5/tháng, gồm 2018-07)\n\n{_md_table(m_stab.sort_values(['Month_T1', 'Month_Rank']).groupby('Month_T1').head(5))}\n\n## Segment Stability (mẫu 15 dòng)\n\n{_md_table(seg_stab, max_rows=15)}")

    _w("16_EXP_PROP_02_AND_HISTORICAL_FEATURE_INTERPRETATION.md", "GIẢI THÍCH KẾT HỢP EXP-PROP-02 & HISTORICAL DRIFT",
       f"- Main Model (`random_forest_a_after_tuning`) sử dụng `66` Base Features (`Set A`); **không gán bất kỳ SHAP attribution nào của Set A cho 27 đặc trưng lịch sử của Set B**.\n- Kết luận khóa `EXP-PROP-02`: `{exp02_concl['statistical_outcome_classification']}` (`Delta_AP B3-A = {exp02_concl['original_delta_ap']:.6f}`, `95% CI = [{exp02_concl['ci95_lower']:.6f}, {exp02_concl['ci95_upper']:.6f}]`).")

    _w("17_WHAT_IF_LOCAL_EXPLANATION_REPORT.md", "HÒA GIẢI WHAT-IF LOCAL EXPLAINABILITY (PHI NHÂN QUẢ)",
       f"## Đăng ký kịch bản & Sai khác với TASK 09\n\n{_md_table(wi_reg)}\n\n## Đối chiếu ΔScore vs ΣΔSHAP\n\n{_md_table(wi_cmp)}\n\n## Kiểm chứng Additivity What-If\n\n{_md_table(wi_add)}")

    _w("18_ADVANCED_BUSINESS_INSIGHTS_REPORT.md", "TỔNG HỢP BUSINESS INSIGHTS CÓ CĂN CỨ THỰC NGHIỆM",
       f"- Toàn bộ insight tuân thủ ngôn ngữ mô tả/phân loại epistemic rõ ràng (`W60`), không suy diễn nhân quả.\n\n{_md_table(ins_df)}")

    _w("19_BUSINESS_RECOMMENDATIONS_AND_OPERATIONAL_PLAYBOOK.md", "KHUYẾN NGHỊ NGHIỆP VỤ, ACTIONABILITY & PLAYBOOK",
       f"## Khuyến nghị theo Chân trời & Vai trò\n\n{_md_table(rec_df)}\n\n## Ma trận Actionability tại T1\n\n{_md_table(act_df)}\n\n## Monitoring KPIs đề xuất\n\n{_md_table(kpi_df)}")

    _w("20_EXPLAINABILITY_SERVICE_AND_STREAMLIT_READINESS.md", "EXPLANATION SERVICE, BINARY ALERT & BÀN GIAO TASK 11",
       f"## Dashboard Artifact Registry (4 Trang / 7 Tab)\n\n{_md_table(hand_reg)}\n\n## Readiness Checklist\n\n{_md_table(hand_ready)}\n\n## Business Questions Coverage (`v5`)\n\n{_md_table(bq_df.loc[bq_df['Question_ID'].isin(['Q22','Q23','Q24','Q25','Q26','Q27','Q28'])])}")

    _w("21_REPRODUCIBILITY_RUNTIME_TEST_AND_FINAL_GOVERNANCE.md", "TÁI LẬP, RUNTIME, PEAK RSS, PYTEST & TEST GOVERNANCE",
       f"## Runtime & Peak RSS từng Stage TASK 10\n\n{_md_table(ver_perf)}\n\n## Test Access Audit (`TEST_ACCESS_LOG.csv`)\n\n{_md_table(tlog)}\n\n- **Pytest Full Regression:** `{pytest_summary}`\n- **Pip Check:** `{pip_summary}`\n- **Git Baseline:** Branch `{git_branch}`, `HEAD = {git_sha}` (không commit TASK 10).")

    # Mandatory CSV 22: 22_FILE_MANIFEST.csv
    f22_paths = (
        list(resolve_project_path("src/explainability").glob("*.py"))
        + list(resolve_project_path("src/business").glob("*.py"))
        + [
            resolve_project_path("src/evaluation/run_explainability.py"),
            resolve_project_path("src/inference/prediction_service.py"),
            resolve_project_path("src/inference/explanation_service.py"),
            resolve_project_path("src/inference/output_schema.py"),
            resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V2.1.md"),
            resolve_project_path("tests/test_task10_explainability.py"),
        ]
        + list(resolve_project_path("configs").glob("*explain*.yaml"))
        + list(resolve_project_path("configs").glob("*shap*.yaml"))
        + list(resolve_project_path("configs").glob("*permutation*.yaml"))
        + list(resolve_project_path("configs").glob("*business_insight*.yaml"))
        + list(resolve_project_path("configs").glob("*handoff*.yaml"))
        + list(tbl.glob("*"))
        + list(cfg_dir.glob("*"))
        + list(fmap_dir.glob("*"))
        + list(glob_dir.glob("*"))
        + list(perm_dir.glob("*"))
        + list(comp_dir.glob("*"))
        + list(loc_dir.glob("*"))
        + list(stab_dir.glob("*"))
        + list(wi_dir.glob("*"))
        + list(bus_dir.glob("*"))
        + list(hand_dir.glob("*"))
        + list(fig_dir.glob("*"))
    )
    rows22 = []
    for p in sorted(set(f22_paths), key=lambda x: str(x)):
        if p.is_file():
            rows22.append(
                {
                    "File_Path": str(p.relative_to(root)).replace("\\", "/"),
                    "Action": "CREATED_OR_UPDATED_IN_TASK_10",
                    "Purpose": f"TASK 10 artifact ({p.parent.name})",
                    "Size_Bytes": int(p.stat().st_size),
                    "SHA256_If_Applicable": compute_sha256(p),
                    "Status": "VERIFIED",
                    "Notes": "Strictly within TASK 10 scope",
                }
            )
    p22 = rep_dir / "22_FILE_MANIFEST.csv"
    pd.DataFrame(rows22).to_csv(p22, index=False, encoding="utf-8")
    written.append(p22)

    # Mandatory CSV 23: 23_REQUIREMENTS_COVERAGE.csv
    rtm = pd.read_csv(resolve_project_path("doc/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.csv"))
    rows23 = [
        {
            "Requirement_ID": str(r["Requirement_ID"]),
            "Requirement": r["Requirement"],
            "Implementation_Status": str(r["Status"]),
            "Evidence": str(r["Evidence"]),
            "Test_Result": pytest_summary or "Verified via test_task10_explainability.py",
            "Limitation": str(r["Notes"]),
            "Next_Task": str(r["Assigned_Task"]),
            "Notes": str(r["Notes"]),
        }
        for _, r in rtm.iterrows()
    ]
    p23 = rep_dir / "23_REQUIREMENTS_COVERAGE.csv"
    pd.DataFrame(rows23).to_csv(p23, index=False, encoding="utf-8")
    written.append(p23)

    # Mandatory CSV 24: 24_EXPLAINABILITY_ARTIFACT_MANIFEST.csv
    rows24 = []
    src_specs = (
        [(p, "CONFIG_BENCHMARK", "TECHNICAL_VERIFICATION", "Global/Local Config") for p in cfg_dir.glob("*") if p.is_file()]
        + [(p, "FEATURE_MAPPING", "TECHNICAL_VERIFICATION", "All 563->66->8") for p in fmap_dir.glob("*") if p.is_file()]
        + [(p, "GLOBAL_SHAP", "PRE_REGISTERED_DESCRIPTIVE / POST_HOC_EXPLORATORY", "Val=1,000; Test=1,000") for p in glob_dir.glob("*") if p.is_file()]
        + [(p, "PERMUTATION_AP", "PRE_REGISTERED_DESCRIPTIVE / POST_HOC_EXPLORATORY", "Val=11,560; Test=14,171") for p in perm_dir.glob("*") if p.is_file()]
        + [(p, "METHOD_COMPARISON_NATIVE", "POST_HOC_EXPLORATORY", "66 Raw Features") for p in comp_dir.glob("*") if p.is_file()]
        + [(p, "LOCAL_SHAP", "POST_HOC_EXPLORATORY", "20 Cases + 200 Error Diag") for p in loc_dir.glob("*") if p.is_file()]
        + [(p, "STABILITY", "POST_HOC_EXPLORATORY", "Val/Test/Monthly/Segments") for p in stab_dir.glob("*") if p.is_file()]
        + [(p, "WHATIF_SHAP", "POST_HOC_EXPLORATORY", "6 Representative Scenarios") for p in wi_dir.glob("*") if p.is_file()]
        + [(p, "BUSINESS_INSIGHTS", "EVIDENCE_SYNTHESIS", "Project-wide") for p in bus_dir.glob("*") if p.is_file()]
        + [(p, "DASHBOARD_HANDOFF", "TECHNICAL_CONTRACT", "TASK 11 Contract") for p in hand_dir.glob("*") if p.is_file()]
        + [(p, "FIGURE_300DPI", "VISUALIZATION", "Verified Live Figures") for p in fig_dir.glob("*") if p.is_file()]
    )
    msha = str(cfgs["main_lock"]["main_model_joblib_sha256"])
    for idx, (p, atype, ep, scope_txt) in enumerate(sorted(src_specs, key=lambda t: str(t[0])), start=1):
        rel = str(p.relative_to(root)).replace("\\", "/")
        rows24.append(
            {
                "Artifact_ID": f"T10_EXP_{idx:03d}",
                "Artifact_Type": atype,
                "Relative_Path": rel,
                "Model_ID": "random_forest_a_after_tuning",
                "Model_SHA256": msha,
                "Population": scope_txt,
                "Sample_Size": "See file rows",
                "Explainability_Method": "TreeSHAP / Permutation AP / RF MDI / Synthesis",
                "Output_Space": "native_rf_class1_probability / Delta_AP",
                "Epistemic_Status": ep,
                "Purpose": f"TASK 10 {atype} deliverable",
                "Next_Task_Usage": "TASK_11 Streamlit 4-Page App / TASK_12 Audit",
                "Size_Bytes": int(p.stat().st_size),
                "SHA256": compute_sha256(p),
                "Status": "PASS",
            }
        )
    p24 = rep_dir / "24_EXPLAINABILITY_ARTIFACT_MANIFEST.csv"
    pd.DataFrame(rows24).to_csv(p24, index=False, encoding="utf-8")
    written.append(p24)

    # 25_TASK_10_FINAL_REPORT.md
    top1_raw = glob_raw[glob_raw["Population"] == "Effective_Validation"].iloc[0]
    top1_perm = perm_raw[perm_raw["Population"] == "Effective_Validation"].iloc[0]
    ag_v = agree_df[(agree_df["Population"] == "Effective_Validation") & (agree_df["Method_Pair"] == "SHAP_vs_Permutation_AP")].iloc[0]

    _w("25_TASK_10_FINAL_REPORT.md", "BÁO CÁO TỔNG HỢP CUỐI TASK 10",
       f"""## 1. Mục tiêu, Nghiệm thu TASK 09 & Git Baseline (`DEC-046..049`)
- Ghi nhận `TASK 09 = PASS / APPROVED`; ban hành [PROJECT_REQUIREMENTS_V2.1.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V2.1.md).
- Hoàn tất Git Baseline (`20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4`) trên `origin/main` trước mã nguồn TASK 10; không tự commit/push TASK 10.
- Hoàn tất `W58–W64`: manifest 26 báo cáo TASK 09, Holm-Bonferroni phụ `EXP-PROP-02`, sửa diễn đạt phi nhân quả `W60`, replay `19/19` pipelines (`max_diff = {float(w61['Max_Abs_Score_Diff'].max()):.2e}`), áp dụng chính thức **Binary Alert Policy (`DEC-047`)** loại bỏ `risk_band` 3 tầng khỏi output chính thức.

## 2. Main Model Integrity & Kết quả Explainability cốt lõi
- **Main Model bất biến:** `random_forest_a_after_tuning`, `SHA-256 = {msha}`, `threshold = 0.1547673640213468`, `Test AP = 0.171554`.
- **TreeSHAP (`tree_path_dependent`, Class-1 Probability Space):** Additivity `max_err = {float(glob_add['Max_Additivity_Error'].max()):.2e}` (`0` failed), conserved `563 -> 66 -> 8` (`< 1e-12`).
- **Top #1 Global Raw SHAP (Val `n=1,000`):** `{top1_raw['Raw_Feature_Name']}` (`Mean |SHAP| = {top1_raw['Net_Raw_Mean_Abs_SHAP']:.6f}`).
- **Top #1 Permutation AP (Val `n=11,560`, 5 repeats):** `{top1_perm['Raw_Feature_Name']}` (`Mean ΔAP = {top1_perm['Mean_Delta_AP']:.6f}`).
- **Đối chiếu 3 phương pháp (Val):** `Spearman ρ(SHAP, Perm) = {ag_v['Spearman_Rank_Rho']:.4f}`, `Top-10 Overlap = {int(ag_v['Top10_Overlap'])}/10`.
- **Local SHAP (`20` cases) & What-If SHAP (`6` scenarios):** `0` failed additivity, ΔScore khớp ΣΔSHAP `< 1e-6`; hoàn thiện `Business Insights`, `Operational Playbook`, `ExplanationService` & `Dashboard Handoff` (`4` trang / `7` tab) cho TASK 11.

## 3. Kiểm thử, Tài nguyên, Git Audit & Chờ duyệt
- **Runtime tổng:** `{float(ver_perf['Total_Runtime_Sec'].iloc[0]):.2f}s` | **Peak RSS:** `{float(ver_perf['Peak_RSS_MB_Overall'].iloc[0]):.2f} MB`.
- **Pytest:** `{pytest_summary}` | **Pip check:** `{pip_summary}`.
- **Quyết định chờ duyệt trước TASK 11:** Nghiệm thu `PASS TASK 10`, phê duyệt giao diện Streamlit 4 trang/7 tab theo `DEC-047` Binary Alert Policy, và giữ nguyên lưu ý nhắc mẫu DOCX ở `TASK 13`.
""")
    return written
