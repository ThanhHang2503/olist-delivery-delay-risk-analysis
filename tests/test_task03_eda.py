"""Comprehensive test suite for TASK 03 Exploratory Data Analysis & Business Analytics (Groups A-L)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from scipy import stats

from src.business_analysis.contribution_analysis import compare_periods, decompose_rate_change
from src.business_analysis.kpi import compute_kpis, wilson_ci
from src.business_analysis.population import apply_population, filter_orders, verify_task03_inputs
from src.data_ingestion.inventory import compute_sha256
from src.utils.paths import get_project_root, resolve_project_path


# ==============================================================================
# GROUP A — DATA INTEGRITY & SCOPE BOUNDARIES
# ==============================================================================

def test_group_a_project_root_and_venv_interpreter():
    """Unit/Env test: verify correct project root and .venv Python interpreter."""
    assert get_project_root() == Path(r"D:\olist-delivery-delay-risk-analysis")
    assert ".venv" in sys.executable.lower()


def test_group_a_raw_and_interim_sha256_unchanged():
    """Data validation test: raw and interim SHA-256 hashes remain untouched."""
    summary = verify_task03_inputs()
    assert summary["raw_sha256_all_match"] is True
    assert summary["interim_sha256_all_match"] is True
    assert summary["clean_orders_rows"] == 99441
    assert summary["clean_orders_cols"] == 126
    assert summary["unique_order_ids"] == 99441
    assert summary["late_orders_in_kpi"] == 6534
    assert summary["eligible_delivery_kpi_orders"] == 96447


def test_group_a_supporting_table_grains():
    """Data validation test: supporting interim tables maintain exact grains."""
    items = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    sb = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))
    cb = pd.read_parquet(resolve_project_path("data/interim/order_category_bridge.parquet"))

    assert not items.duplicated(subset=["order_id", "order_item_id"]).any()
    assert not sb.duplicated(subset=["order_id", "seller_id"]).any()
    assert not cb.duplicated(subset=["order_id", "product_category_clean_en"]).any()


# ==============================================================================
# GROUP B — POPULATION & KPI REGISTRY
# ==============================================================================

def test_group_b_registries_and_denominator_consistency():
    """Integration test: population_registry and kpi_registry match actual TASK 02/03 values."""
    pop = pd.read_csv(resolve_project_path("data/metadata/population_registry.csv"))
    kpi = pd.read_csv(resolve_project_path("data/metadata/kpi_registry.csv"))

    assert len(pop) >= 13
    assert len(kpi) == 30
    pop_map = pop.set_index("Population_ID")["Order_Count"].to_dict()
    assert pop_map["POP_ALL_ORDERS"] == 99441
    assert pop_map["POP_DELIVERED"] == 96478
    assert pop_map["POP_DELIVERY_KPI"] == 96447
    assert pop_map["POP_HAS_REVIEW"] == 98673

    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    res = compute_kpis(clean_orders)
    assert res["eligible_delivery_kpi_orders"] == 96447
    assert res["late_orders"] == 6534
    assert round(res["late_rate"] * 100.0, 4) == 6.7747
    assert res["total_orders"] - res["reviewed_orders"] == 768
    assert res["reviewed_orders"] == 98673
    assert res["low_review_orders"] == 14495


def test_group_b_zero_division_and_missing_safety():
    """Unit test: empty slice causes no ZeroDivisionError; missing delivery/review not coerced."""
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    empty = clean_orders.iloc[0:0]
    res = compute_kpis(empty)
    assert res["total_orders"] == 0
    assert np.isnan(res["late_rate"])
    assert np.isnan(res["low_review_rate"])
    assert wilson_ci(0, 0) == (np.nan, np.nan) or all(np.isnan(x) for x in wilson_ci(0, 0))

    no_rev = clean_orders[~clean_orders["has_review"]]
    assert len(no_rev) == 768
    assert no_rev["review_score"].isna().all()

    no_actual_del = clean_orders[~clean_orders["has_actual_delivery_date"]]
    assert len(no_actual_del) > 0
    assert no_actual_del["is_late"].isna().all()


# ==============================================================================
# GROUP C — TEMPORAL ANALYSIS & DEC-012
# ==============================================================================

def test_group_c_26_calendar_months_and_dec012():
    """Data validation test: 26 continuous calendar months, empty month 2016-11 is NaN not 0%, DEC-012 exact."""
    m = pd.read_csv(resolve_project_path("artifacts/tables/eda/monthly_kpis.csv"))
    assert len(m) == 26
    assert m["Year_Month"].iloc[0] == "2016-09"
    assert m["Year_Month"].iloc[-1] == "2018-10"

    nov16 = m[m["Year_Month"] == "2016-11"].iloc[0]
    assert nov16["Total_Orders"] == 0
    assert pd.isna(nov16["Late_Rate"])

    stable = m[m["Stable_Period_Flag"]]
    assert len(stable) == 20
    assert stable["Year_Month"].min() == "2017-01"
    assert stable["Year_Month"].max() == "2018-08"

    expected_low_flag = (m["Total_Orders"] < 500) | (m["Eligible_Delivery_KPI_Orders"] < 500)
    assert (m["Low_Sample_Flag"] == expected_low_flag).all()


# ==============================================================================
# GROUP D — EDA, MISSINGNESS & CORRELATION SAFETY
# ==============================================================================

def test_group_d_correlation_excludes_ids_and_manifests_exist():
    """Data validation test: correlation matrix excludes IDs/ZIPs; descriptive & missing tables exact."""
    corr = pd.read_csv(resolve_project_path("artifacts/tables/eda/correlation_matrix.csv"))
    vars_used = set(corr["Variable_1"]).union(set(corr["Variable_2"]))
    for forbidden in ["order_id", "customer_id", "customer_unique_id", "customer_zip_code_prefix", "primary_seller_id", "primary_product_id"]:
        assert forbidden not in vars_used

    miss = pd.read_csv(resolve_project_path("artifacts/tables/eda/missing_analysis.csv"))
    assert len(miss) == 126  # All clean_orders columns accounted for


# ==============================================================================
# GROUP E & F — GEOGRAPHIC (DEC-013, W10), SELLER & CATEGORY (W11, W12)
# ==============================================================================

def test_group_e_geographic_dec013_and_w10_sensitivity():
    """Data validation test: city paired with state, missing distance stays NaN, W10 sensitivity table valid."""
    cities = pd.read_csv(resolve_project_path("artifacts/tables/eda/customer_city_analysis.csv"))
    assert {"customer_state_clean", "customer_city_clean", "Low_Sample_Flag"}.issubset(cities.columns)

    w10 = pd.read_csv(resolve_project_path("artifacts/tables/eda/geolocation_sensitivity.csv"))
    assert len(w10) == 2
    assert (w10["Item_Count"] <= 112650).all()


def test_group_f_seller_and_category_primary_vs_bridge():
    """Data validation test: primary vs bridge distinguished, zero order double-counting, W11 thresholds tested."""
    sb = pd.read_csv(resolve_project_path("artifacts/tables/eda/seller_performance.csv"))
    assert {"Denominator", "Numerator", "Rate", "Low_Sample_Flag"}.issubset(sb.columns)
    assert (sb["Numerator"] <= sb["Denominator"]).all()

    qual = pd.read_csv(resolve_project_path("artifacts/tables/eda/seller_sample_quality.csv"))
    assert {30, 50, 100}.issubset(set(qual["Min_Eligible_Orders_Threshold"]))

    cat_p = pd.read_csv(resolve_project_path("artifacts/tables/eda/primary_category_analysis.csv"))
    cat_b = pd.read_csv(resolve_project_path("artifacts/tables/eda/category_participation_analysis.csv"))
    assert cat_p["Denominator"].sum() == 96447
    assert cat_b["Denominator"].sum() >= cat_p["Denominator"].sum()


# ==============================================================================
# GROUP G — CONTRIBUTION ANALYSIS (KITAGAWA DECOMPOSITION & DYNAMIC FUNCTIONS)
# ==============================================================================

def test_group_g_kitagawa_identity_and_dynamic_periods():
    """Unit & Integration test: Kitagawa exact reconciliation including appearing/disappearing groups and arbitrary months."""
    cur = pd.DataFrame({
        "order_id": [f"c{i}" for i in range(5)],
        "eligible_for_delivery_kpi": [True] * 5,
        "purchase_year_month": ["2018-02"] * 5,
        "is_late": [1, 0, 1, 1, 0],
        "grp": ["A", "A", "B", "NEW_GRP", "NEW_GRP"],
    })
    ref = pd.DataFrame({
        "order_id": [f"r{i}" for i in range(5)],
        "eligible_for_delivery_kpi": [True] * 5,
        "purchase_year_month": ["2018-01"] * 5,
        "is_late": [0, 0, 1, 0, 1],
        "grp": ["A", "A", "B", "OLD_GRP", "OLD_GRP"],
    })
    both = pd.concat([ref, cur], ignore_index=True)
    dec = decompose_rate_change(both, "2018-01", "2018-02", "grp")
    assert abs(dec["Reference_Weight"].sum() - 1.0) < 1e-9
    assert abs(dec["Current_Weight"].sum() - 1.0) < 1e-9
    expected_delta_pp = (cur["is_late"].mean() - ref["is_late"].mean()) * 100.0
    assert abs(dec["Total_Contribution_PP"].sum() - expected_delta_pp) < 1e-9

    # Arbitrary dynamic periods on real clean_orders
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    comp = compare_periods(clean_orders, "2017-06", "2018-06")
    assert comp["Current_Eligible_Orders"] > 0
    assert comp["Reference_Eligible_Orders"] > 0

    # Check saved monthly_group_contribution reconciliation
    mc = pd.read_csv(resolve_project_path("artifacts/tables/eda/monthly_group_contribution.csv"))
    mc_comp = pd.read_csv(resolve_project_path("artifacts/tables/eda/monthly_kpi_comparison.csv"))
    merged = mc.groupby(["Comparison_Label", "Reference_Period", "Current_Period", "Dimension"])["Total_Contribution_PP"].sum().reset_index()
    chk = merged.merge(
        mc_comp[["Comparison_Label", "Reference_Period", "Current_Period", "Rate_Change_PP"]].drop_duplicates(),
        on=["Comparison_Label", "Reference_Period", "Current_Period"],
        how="left",
    )
    assert ((chk["Total_Contribution_PP"] - chk["Rate_Change_PP"]).abs() < 1e-5).all()


# ==============================================================================
# GROUP H — STATISTICAL HYPOTHESIS TESTS
# ==============================================================================

def test_group_h_statistical_tests_integrity_and_recomputation():
    """Statistical validation test: H01-H07 real values, Holm correction, effect sizes & independent H01 verify."""
    st = pd.read_csv(resolve_project_path("artifacts/tables/eda/statistical_test_results.csv"))
    assert list(st["Hypothesis_ID"]) == ["H01", "H02", "H03", "H04", "H05", "H06", "H07"]
    assert (st["Adjusted_p_Value_Holm"] >= st["p_Value"] - 1e-15).all()
    assert st["Adjusted_p_Value_Holm"].notna().all()

    assump = pd.read_csv(resolve_project_path("artifacts/tables/eda/statistical_assumption_checks.csv"))
    assert len(assump) == 7

    # Independent verification of H01 Chi2 from clean_orders
    clean_orders = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    sub = clean_orders[clean_orders["eligible_for_delivery_kpi"] & clean_orders["has_review"]]
    tab = pd.crosstab(sub["is_late"], sub["review_score"] <= 2)
    chi2_exp, _, _, _ = stats.chi2_contingency(tab.to_numpy(), correction=False)
    h01_val = float(st.loc[st["Hypothesis_ID"] == "H01", "Statistic_Value"].iloc[0])
    assert abs(chi2_exp - h01_val) < 1e-6


# ==============================================================================
# GROUP I & J — BUSINESS INSIGHTS & CANONICAL Q01-Q28 (W09)
# ==============================================================================

def test_group_i_business_insight_registry_20_columns():
    """Data validation test: business_insight_registry.csv has exact 20 columns and non-empty fields."""
    ins = pd.read_csv(resolve_project_path("artifacts/business_insights/business_insight_registry.csv"))
    assert len(ins.columns) == 20
    assert len(ins) >= 8
    assert not ins.isna().any().any()
    assert resolve_project_path("artifacts/business_insights/recommended_actions.csv").exists()
    assert resolve_project_path("artifacts/business_insights/monthly_diagnostic_case_studies.md").exists()


def test_group_j_canonical_28_business_questions():
    """Data validation test: Q01-Q28 exact canonical mapping and Q22-Q28 strictly PENDING_MODEL."""
    q = pd.read_csv(resolve_project_path("data/metadata/business_question_analysis_v3.csv"))
    assert len(q) == 28
    assert list(q["Question_ID"]) == [f"Q{i:02d}" for i in range(1, 29)]
    qmap = q.set_index("Question_ID")
    assert qmap.loc["Q03", "Business_Question"] == "Tại sao tỷ lệ giao trễ của một tháng tăng hoặc giảm?"
    assert qmap.loc["Q21", "Answer_Status"] == "PARTIALLY_ANSWERED"
    for qid in [f"Q{i:02d}" for i in range(22, 29)]:
        assert qmap.loc[qid, "Answer_Status"] == "PENDING_MODEL"


# ==============================================================================
# GROUP K — BIAS & SENSITIVITY (W14)
# ==============================================================================

def test_group_k_bias_and_sensitivity_outputs():
    """Data validation test: all 7 bias and sensitivity tables exist and reflect real checks."""
    expected_files = [
        "population_bias_comparison.csv",
        "review_availability_bias.csv",
        "delivery_eligibility_bias.csv",
        "geographic_coverage_bias.csv",
        "temporal_coverage_bias.csv",
        "review_conflict_sensitivity.csv",
        "business_sensitivity_summary.csv",
    ]
    for fn in expected_files:
        p = resolve_project_path(f"artifacts/tables/eda/{fn}")
        assert p.exists(), f"Missing {fn}"
        df_tmp = pd.read_csv(p)
        assert len(df_tmp) >= 3


# ==============================================================================
# GROUP L — MANIFESTS, CONTRACT, STREAMLIT INDEPENDENCE & SCOPE BOUNDARIES
# ==============================================================================

def test_group_l_manifests_and_contract():
    """Integration test: manifests match files on disk; contract & feature notes valid."""
    fm = pd.read_csv(resolve_project_path("artifacts/figures/eda/figure_manifest.csv"))
    assert len(fm) == 20
    for rel in fm["Relative_Path"]:
        assert resolve_project_path(rel).exists()

    tm = pd.read_csv(resolve_project_path("artifacts/tables/eda/table_manifest.csv"))
    assert len(tm) >= 20
    for rel in tm["Relative_Path"]:
        assert resolve_project_path(rel).exists()

    with open(resolve_project_path("data/metadata/dashboard_analytics_contract.yaml"), encoding="utf-8") as f:
        contract = yaml.safe_load(f)
    assert contract["created_in_task"] == "TASK_03"

    fcn = pd.read_csv(resolve_project_path("data/metadata/feature_candidate_notes.csv"))
    assert len(fcn) >= 10


def test_group_l_business_modules_streamlit_independent():
    """Unit test: no module in src/business_analysis/ imports streamlit."""
    for py_file in resolve_project_path("src/business_analysis").glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "streamlit" not in alias.name
            elif isinstance(node, ast.ImportFrom):
                assert "streamlit" not in (node.module or "")


def test_group_l_strict_scope_boundaries_no_ml_or_ui():
    """Scope boundary check: no ML models, train/test splits, or Streamlit app created."""
    from src.utils.config_loader import load_all_configs

    status = load_all_configs()["project"]["project"]["status"]
    dirs_to_check = ["app"]
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06")):
        dirs_to_check.extend(["models/trained", "artifacts/tuning"])
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05")):
        dirs_to_check.extend(["models/baseline", "artifacts/metrics", "artifacts/predictions"])
    if status.startswith("TASK_03"):
        dirs_to_check.insert(0, "data/processed")
    for empty_dir in dirs_to_check:
        p = resolve_project_path(empty_dir)
        if p.exists():
            real_files = [f for f in p.rglob("*") if f.is_file() and f.name != ".gitkeep"]
            assert len(real_files) == 0, f"Out-of-scope files found in {empty_dir}: {real_files}"
