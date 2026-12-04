"""Comprehensive Verification Suite for TASK 09 (Groups A-N)."""

from __future__ import annotations

import ast
import json

import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import average_precision_score

from src.data_ingestion.inventory import compute_sha256
from src.experiments.paired_bootstrap import (
    generate_day_cluster_sampling_plan,
    weighted_average_precision,
)
from src.inference.prediction_service import PredictionService
from src.utils.paths import resolve_project_path


# ==============================================================================
# GROUP A & B — GOVERNANCE, W50-W57 & FROZEN INTEGRITY
# ==============================================================================

def test_group_ab_governance_locks_and_frozen_integrity():
    assert resolve_project_path("doc/requirements/PROJECT_REQUIREMENTS_V2.0.md").exists()
    dec_txt = resolve_project_path("doc/logs/DECISION_LOG.md").read_text(encoding="utf-8")
    for dec in ["DEC-042", "DEC-043", "DEC-044", "DEC-045"]:
        assert dec in dec_txt

    ps = pd.read_csv(resolve_project_path("doc/requirements/PROJECT_STATUS.csv")).set_index("Task_ID")
    assert ps.loc["TASK_08", "Status"] == "PASS"
    assert ps.loc["TASK_08", "Approval_Status"] == "APPROVED"
    from src.utils.config_loader import load_all_configs
    proj_st = load_all_configs()["project"]["project"]["status"]
    pending_list = ["TASK_11", "TASK_12", "TASK_13", "TASK_14"] if proj_st.startswith("TASK_1") else ["TASK_10", "TASK_11", "TASK_12", "TASK_13", "TASK_14"]
    for tid in pending_list:
        assert ps.loc[tid, "Status"] == "PENDING"

    followup = pd.read_csv(resolve_project_path("artifacts/tables/advanced_analysis/task08_followup_register.csv"))
    assert len(followup) == 8
    assert not (followup["Status"].isin(["FAIL", "BLOCKED"])).any()

    lock_aud = pd.read_csv(resolve_project_path("artifacts/tables/advanced_analysis/model_lock_integrity_audit.csv"))
    assert (lock_aud["Status"] == "PASS").all()

    froz_man = pd.read_csv(resolve_project_path("artifacts/tables/advanced_analysis/frozen_prediction_integrity_manifest.csv"))
    assert len(froz_man) == 22  # 19 model parquets + 3 derived
    assert not (froz_man["Status"] == "FAIL").any()
    assert (froz_man["Row_Count"] == 14_171).all()


# ==============================================================================
# GROUP C, D, E, F & G — ERROR, SEGMENT, THRESHOLD, COST & DRIFT ANALYSIS
# ==============================================================================

def test_group_cdefg_error_segment_threshold_cost_drift():
    err_pop = pd.read_csv(resolve_project_path("artifacts/error_analysis/advanced/error_population_summary.csv")).set_index("Error_Type")
    assert int(err_pop.loc["TP", "Sample_Size"]) == 374
    assert int(err_pop.loc["FP", "Sample_Size"]) == 1_724
    assert int(err_pop.loc["FN", "Sample_Size"]) == 984
    assert int(err_pop.loc["TN", "Sample_Size"]) == 11_089
    assert int(err_pop["Sample_Size"].sum()) == 14_171

    seg_c = pd.read_csv(resolve_project_path("artifacts/error_analysis/advanced/segment_error_contributions.csv"))
    for st, grp in seg_c.groupby("Segment_Type"):
        if st not in ("Geography_Route_Top20", "Category_Top20"):
            assert abs(float(grp["FN_Contribution"].sum()) - 1.0) < 1e-6

    # Threshold invariants
    thr_t = pd.read_csv(resolve_project_path("artifacts/sensitivity/threshold_sensitivity_test.csv"))
    assert thr_t["Invariant_AP"].nunique() == 1
    assert thr_t["Invariant_ROC_AUC"].nunique() == 1
    assert (np.diff(thr_t["TP"].to_numpy()) <= 0).all()
    assert (np.diff(thr_t["FP"].to_numpy()) <= 0).all()
    assert (np.diff(thr_t["FN"].to_numpy()) >= 0).all()
    assert (np.diff(thr_t["TN"].to_numpy()) >= 0).all()
    assert (thr_t["ANALYSIS_ONLY_FLAG"] == "ANALYSIS_ONLY_NOT_FOR_THRESHOLD_SELECTION").all()

    thr_aud = pd.read_csv(resolve_project_path("artifacts/sensitivity/threshold_lock_integrity_audit.csv"))
    assert (thr_aud["Status"] == "PASS").all()

    # Business cost & break-even
    cost_be = pd.read_csv(resolve_project_path("artifacts/business/cost_analysis/business_cost_break_even.csv"))
    be_no = float(cost_be.iloc[0]["Break_Even_Ratio_r"])
    assert abs(be_no - (1724.0 / 374.0)) < 1e-9

    # Drift & monthly counts reconcile 14,171
    month_df = pd.read_csv(resolve_project_path("artifacts/drift/monthly_performance_diagnostics.csv"))
    m_only = month_df[month_df["Granularity"] == "Monthly"]
    assert int(m_only["N_Orders"].sum()) == 14_171


# ==============================================================================
# GROUP H & I — CONTROLLED ABLATION, 2,000-REP BOOTSTRAP & UNIT FIXTURES
# ==============================================================================

def test_group_hi_controlled_ablation_and_bootstrap_with_fixtures():
    exp_dir = resolve_project_path("artifacts/experiments/exp_prop_02")
    pe = pd.read_csv(exp_dir / "controlled_ablation_point_estimates.csv").set_index("Ablation_Variant")
    assert set(pe.index) == {"A", "B1", "B2", "B3"}
    assert (pe["Hyperparameters_Fixed_RAND_A_19"] == True).all()

    ci = pd.read_csv(exp_dir / "bootstrap_ci_summary.csv")
    prim = ci[ci["Contrast_ID"] == "B3_minus_A"].iloc[0]
    assert int(prim["Requested_Replicates"]) == 2000
    assert int(prim["Valid_Replicates"]) == 2000
    assert abs(float(prim["Original_Point_Estimate"]) - (float(pe.loc["B3", "Test_AP"]) - float(pe.loc["A", "Test_AP"]))) < 1e-12
    assert float(prim["CI95_Lower"]) <= float(prim["Bootstrap_Mean"]) <= float(prim["CI95_Upper"])

    boot_rep = pd.read_csv(exp_dir / "bootstrap_reproducibility.csv")
    assert (boot_rep["Status"] == "PASS").all()

    # Required unit-test fixtures for Bootstrap edge cases (NEVER inserted into research outputs!)
    yt_f = np.array([0, 1, 0, 1, 0, 1])
    dates_f = np.array(["2018-07-01", "2018-07-01", "2018-07-02", "2018-07-02", "2018-07-03", "2018-07-03"])
    sc1 = np.array([0.1, 0.8, 0.2, 0.2, 0.3, 0.9])  # score ties at 0.2
    sc2 = np.array([0.4, 0.5, 0.4, 0.4, 0.5, 0.6])
    # Day repeated twice (multiplicity 2 on day 0) + zero weight on day 1
    w_f = np.array([2, 2, 0, 0, 1, 1], dtype="int64")
    ap_w = weighted_average_precision(yt_f, sc1, w_f)
    idx_dup = np.repeat(np.arange(len(yt_f)), w_f)
    ap_e = float(average_precision_score(yt_f[idx_dup], sc1[idx_dup]))
    assert abs(ap_w - ap_e) < 1e-12
    # Identical score vectors -> Delta AP == 0
    assert abs(weighted_average_precision(yt_f, sc1, w_f) - weighted_average_precision(yt_f, sc1, w_f)) == 0.0
    # Single-class invalid replicate returns NaN cleanly
    w_single_class = np.array([1, 0, 1, 0, 0, 0], dtype="int64")
    assert np.isnan(weighted_average_precision(yt_f, sc2, w_single_class))
    # Day-cluster plan determinism
    _, dc1 = generate_day_cluster_sampling_plan(dates_f, n_replicates=10, seed=42)
    _, dc2 = generate_day_cluster_sampling_plan(dates_f, n_replicates=10, seed=42)
    assert np.array_equal(dc1, dc2)


# ==============================================================================
# GROUP J, K & L — COLD-START, SNAPSHOT, ROLLING HISTORY & WHAT-IF
# ==============================================================================

def test_group_jkl_coldstart_snapshot_history_and_whatif():
    cs = pd.read_csv(resolve_project_path("artifacts/experiments/exp_prop_02/cold_start_segment_metrics.csv"))
    assert int(cs.loc[cs["Dimension"] == "Seller_History", "N_Orders"].sum()) == 14_171
    assert int(cs.loc[cs["Dimension"] == "Route_History", "N_Orders"].sum()) == 14_171

    hist_pol = pd.read_csv(resolve_project_path("artifacts/sensitivity/history_policy_sensitivity.csv")).set_index("Ablation_Variant")
    # Negative-control check: Main Model A ignores history -> exact zero sensitivity change
    assert float(hist_pol.loc["A", "Max_Abs_Score_Diff"]) < 1e-12
    assert float(hist_pol.loc["A", "Alert_Flip_Rate"]) == 0.0

    snap_res = pd.read_csv(resolve_project_path("artifacts/sensitivity/snapshot_sensitivity_results.csv"))
    assert len(snap_res) == 4
    assert (snap_res["Methodology"].str.contains("NO_RETRAIN")).all()

    wi_val = pd.read_csv(resolve_project_path("artifacts/whatif/whatif_input_validation.csv"))
    assert "REJECTED_INVALID_INPUT" in set(wi_val["Validation_Status"])
    wi_preds = pd.read_parquet(resolve_project_path("artifacts/whatif/whatif_scenario_predictions.parquet"))
    assert (wi_preds["Scenario_Score"] >= 0.0).all() and (wi_preds["Scenario_Score"] <= 1.0).all()


# ==============================================================================
# GROUP M & N — REPRODUCIBILITY, REPORTS (26/26) & STRICT SCOPE BOUNDARIES
# ==============================================================================

def test_group_mn_reproducibility_reports_and_scope():
    fman = pd.read_csv(resolve_project_path("artifacts/figures/advanced_analysis/figure_manifest.csv"))
    assert len(fman) >= 8
    for rel in fman["Relative_Path"]:
        p = resolve_project_path(rel)
        assert p.exists() and p.stat().st_size > 10_000

    # 26 mandatory files (23 MD + 3 exact CSVs)
    rep_dir = resolve_project_path("doc/task_reports/TASK_09")
    all_files = sorted([p.name for p in rep_dir.iterdir() if p.is_file()])
    assert len(all_files) == 26
    for exact_csv in ["22_FILE_MANIFEST.csv", "23_REQUIREMENTS_COVERAGE.csv", "24_ADVANCED_ANALYSIS_ARTIFACT_MANIFEST.csv"]:
        assert (rep_dir / exact_csv).exists()
    df22 = pd.read_csv(rep_dir / "22_FILE_MANIFEST.csv")
    df23 = pd.read_csv(rep_dir / "23_REQUIREMENTS_COVERAGE.csv")
    df24 = pd.read_csv(rep_dir / "24_ADVANCED_ANALYSIS_ARTIFACT_MANIFEST.csv")
    assert not df22.empty and not df23.empty and not df24.empty

    # PredictionService risk band governance check
    svc = PredictionService()
    assert abs(svc.default_threshold - 0.1547673640213468) < 1e-15

    # App still empty; no SHAP or Streamlit in src/analysis, src/experiments, src/evaluation
    app_files = [f for f in resolve_project_path("app").rglob("*") if f.is_file() and f.name != ".gitkeep"]
    assert len(app_files) == 0
    for pkg in ["src/analysis", "src/experiments", "src/evaluation", "src/training"]:
        for py_file in resolve_project_path(pkg).glob("*.py"):
            tree = ast.parse(py_file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        assert not any(k in alias.name for k in ["shap", "streamlit"])
                elif isinstance(node, ast.ImportFrom):
                    assert not any(k in (node.module or "") for k in ["shap", "streamlit"])
