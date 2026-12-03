"""Comprehensive verification suite for TASK 02 (covering Sections 25.A-H, 70 checks)."""

from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src.utils.config_loader import load_yaml_config
from src.utils.paths import resolve_project_path


# ---------------------------------------------------------------------------
# Group A — Data Source & Audit Reproducibility
# ---------------------------------------------------------------------------

def test_group_a_raw_revalidation_and_audit_reproducibility() -> None:
    """Verify raw revalidation (W06) and full TASK 01 audit reproducibility (W08)."""
    reval_df = pd.read_csv(resolve_project_path("artifacts/tables/data_integration/raw_data_revalidation.csv"))
    assert len(reval_df) == 9
    assert (reval_df["Status"] == "PASS").all()
    assert (reval_df["SHA256_Match"]).all()
    assert int(reval_df["Observed_Size_Bytes"].sum()) == 126_186_995
    assert int(reval_df["Observed_Row_Count"].sum()) == 1_550_922

    comp_df = pd.read_csv(resolve_project_path("artifacts/tables/data_integration/audit_reproducibility_comparison.csv"))
    assert len(comp_df) == 15
    assert (comp_df["Status"] == "PASS").all()


# ---------------------------------------------------------------------------
# Group B — Geolocation
# ---------------------------------------------------------------------------

def test_group_b_geolocation_cleaning_and_entity_joins() -> None:
    """Verify ZIP normalization, dedup before median, outlier exclusion, and no row multiplication."""
    geo_zip = pd.read_parquet(resolve_project_path("data/interim/geolocation_by_zip.parquet"))
    assert geo_zip["zip_code_prefix"].is_unique
    assert geo_zip["zip_code_prefix"].isna().sum() == 0
    assert geo_zip["zip_code_prefix"].str.match(r"^\d{5}$").all()

    # Check coordinates in valid rows respect Brazil bounding box
    valid_geo = geo_zip[geo_zip["valid_coordinate_count"] > 0]
    assert valid_geo["latitude_median"].between(-34.0, 6.0).all()
    assert valid_geo["longitude_median"].between(-74.5, -28.0).all()

    # Geolocation cleaning summary matches deduplication logic
    geo_sum = pd.read_csv(resolve_project_path("artifacts/tables/data_integration/geolocation_cleaning_summary.csv"))
    geo_map = dict(zip(geo_sum["Metric"], geo_sum["Value"]))
    assert geo_map["Original geolocation rows"] == 1_000_163
    assert geo_map["Exact duplicate rows removed (working table)"] == 261_831
    assert geo_map["Unique ZIP prefixes in geolocation_by_zip"] == 19_015

    # Customers and sellers preserved 1:1 with missing coords not turned into 0
    customers = pd.read_parquet(resolve_project_path("data/interim/customers_enriched.parquet"))
    sellers = pd.read_parquet(resolve_project_path("data/interim/sellers_enriched.parquet"))
    assert len(customers) == 99_441
    assert len(sellers) == 3_095
    assert customers.loc[~customers["customer_has_valid_geo"], "customer_lat"].isna().all()
    assert sellers.loc[~sellers["seller_has_valid_geo"], "seller_lat"].isna().all()


# ---------------------------------------------------------------------------
# Group C — Items, Products & Bridge Tables
# ---------------------------------------------------------------------------

def test_group_c_items_products_and_bridges() -> None:
    """Verify item preservation, representative rule, missing weight/volume handling, and bridge grains."""
    items_enr = pd.read_parquet(resolve_project_path("data/interim/order_items_enriched.parquet"))
    items_agg = pd.read_parquet(resolve_project_path("data/interim/order_items_aggregated.parquet"))
    products = pd.read_parquet(resolve_project_path("data/interim/products_enriched.parquet"))
    seller_bridge = pd.read_parquet(resolve_project_path("data/interim/order_seller_bridge.parquet"))
    cat_bridge = pd.read_parquet(resolve_project_path("data/interim/order_category_bridge.parquet"))

    assert len(items_enr) == 112_650
    assert not items_enr.duplicated(subset=["order_id", "order_item_id"]).any()
    assert len(products) == 32_951
    assert int(products["missing_category"].sum()) == 610
    assert int(products["missing_category_translation"].sum()) == 13
    assert int(products["zero_weight"].sum()) == 4

    # Haversine only computed when valid
    assert items_enr.loc[items_enr["missing_distance_flag"], "seller_customer_distance_km"].isna().all()
    assert (items_enr.loc[items_enr["has_valid_distance"], "seller_customer_distance_km"] >= 0).all()

    # Representative item rule: max(price), tie-break min(order_item_id)
    expected_rep = (
        items_enr.sort_values(["order_id", "price", "order_item_id"], ascending=[True, False, True])
        .groupby("order_id", sort=False)
        .head(1)
        .sort_values("order_id")
        .reset_index(drop=True)
    )
    actual_rep = items_agg.sort_values("order_id").reset_index(drop=True)
    assert (actual_rep["primary_order_item_id"] == expected_rep["order_item_id"]).all()
    assert (actual_rep["primary_seller_id"] == expected_rep["seller_id"]).all()

    # Multi-seller and multi-category flags
    assert int(items_agg["is_multi_seller"].sum()) == 1_278
    assert int(items_agg["is_multi_raw_category"].sum()) == 727

    # All-missing weight/volume must remain NaN, not 0
    no_w = items_agg[items_agg["valid_weight_item_count"] == 0]
    if not no_w.empty:
        assert no_w["total_product_weight_g"].isna().all()
    no_v = items_agg[items_agg["valid_volume_item_count"] == 0]
    if not no_v.empty:
        assert no_v["total_product_volume_cm3"].isna().all()

    # Bridge table grains
    assert not seller_bridge.duplicated(subset=["order_id", "seller_id"]).any()
    assert not cat_bridge.duplicated(subset=["order_id", "product_category_clean_en"]).any()


# ---------------------------------------------------------------------------
# Group D — Payments & Reviews (plus technical edge-case fixture)
# ---------------------------------------------------------------------------

def test_group_d_payments_and_reviews() -> None:
    """Verify payment aggregation, latest review selection, and conflict flags."""
    pay_agg = pd.read_parquet(resolve_project_path("data/interim/order_payments_aggregated.parquet"))
    rev_sel = pd.read_parquet(resolve_project_path("data/interim/order_reviews_selected.parquet"))
    clean = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))

    assert pay_agg["order_id"].is_unique
    assert len(pay_agg) == 99_440
    # 1 order without payment must have total_payment_value as NaN, not 0
    no_pay = clean[~clean["has_payment_record"]]
    assert len(no_pay) == 1
    assert no_pay["total_payment_value"].isna().all()

    # Reviews
    assert rev_sel["order_id"].is_unique
    assert len(rev_sel) == 98_673
    assert int(rev_sel["has_multi_review"].sum()) == 547
    assert int(rev_sel["has_review_score_conflict"].sum()) == 202
    assert int(rev_sel["has_review_binary_conflict"].sum()) == 96

    # Missing review orders keep review_score missing
    no_rev = clean[~clean["has_review"]]
    assert len(no_rev) == 768
    assert no_rev["review_score"].isna().all()
    assert "is_returned" not in clean.columns

    # Technical fixture check for deterministic tie-breaking on review selection
    fixture = pd.DataFrame(
        {
            "order_id": ["o1", "o1", "o2", "o2"],
            "review_creation_date": pd.to_datetime(["2018-01-01", "2018-01-02", "2018-01-01", "2018-01-01"]),
            "review_answer_timestamp": pd.to_datetime(
                ["2018-01-03 00:00", "2018-01-02 10:00", "2018-01-01 08:00", "2018-01-01 09:00"]
            ),
            "review_id": ["r2", "r1", "ra", "rb"],
            "review_score": [1, 5, 2, 4],
        }
    )
    picked = (
        fixture.sort_values(["order_id", "review_creation_date", "review_answer_timestamp", "review_id"])
        .groupby("order_id")
        .tail(1)
        .set_index("order_id")
    )
    assert picked.loc["o1", "review_id"] == "r1"
    assert picked.loc["o2", "review_id"] == "rb"


# ---------------------------------------------------------------------------
# Group E — Integrated Dataset & Numerical Reconciliation
# ---------------------------------------------------------------------------

def test_group_e_integrated_dataset_and_reconciliation() -> None:
    """Verify clean_orders grain, join audits, numerical reconciliation, and Parquet/CSV parity."""
    clean_pq = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))
    clean_csv = pd.read_csv(resolve_project_path("data/interim/clean_orders.csv"), low_memory=False)
    raw_orders = pd.read_csv(resolve_project_path("data/raw_data/olist_orders_dataset.csv"))

    assert len(clean_pq) == 99_441
    assert clean_pq["order_id"].is_unique
    assert clean_pq["order_id"].isna().sum() == 0
    assert set(clean_pq["order_id"]) == set(raw_orders["order_id"])
    assert int(clean_pq["is_canceled"].sum()) == 625
    assert clean_pq["order_status"].value_counts().to_dict() == raw_orders["order_status"].value_counts().to_dict()

    # Parquet vs CSV logical parity
    assert clean_pq.shape == clean_csv.shape
    assert list(clean_pq.columns) == list(clean_csv.columns)
    assert (clean_pq["order_id"].values == clean_csv["order_id"].values).all()

    # Join audit & reconciliation CSVs all PASS
    for fname in ["join_audit.csv", "order_population_reconciliation.csv", "numerical_reconciliation.csv"]:
        df_chk = pd.read_csv(resolve_project_path(f"artifacts/tables/data_integration/{fname}"))
        status_col = "Validation_Status" if "Validation_Status" in df_chk.columns else "Status"
        assert (df_chk[status_col] == "PASS").all(), f"Failed status in {fname}"


# ---------------------------------------------------------------------------
# Group F — Delivery Metrics & Negative Durations
# ---------------------------------------------------------------------------

def test_group_f_delivery_calendar_day_and_durations() -> None:
    """Verify calendar-day delay logic, 1,292 edge-case handling, missing is_late, and W02 negative durations."""
    clean = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))

    # Same-day delivery but later hour must NOT be classified as late
    same_day = clean[
        clean["has_delivery_date_pair"]
        & (clean["order_delivered_customer_date"].dt.normalize() == clean["order_estimated_delivery_date"].dt.normalize())
        & (clean["order_delivered_customer_date"] > clean["order_estimated_delivery_date"])
    ]
    assert len(same_day) == 1_292
    assert (same_day["is_late"] == 0).all()
    assert (same_day["delivery_delay_days"] == 0).all()

    # Early vs late consistency
    valid_del = clean[clean["has_delivery_date_pair"]]
    assert (valid_del.loc[valid_del["delivery_delay_days"] > 0, "is_late"] == 1).all()
    assert (valid_del.loc[valid_del["delivery_delay_days"] <= 0, "is_late"] == 0).all()

    # W03: Missing delivery date keeps is_late missing
    assert clean.loc[~clean["has_delivery_date_pair"], "is_late"].isna().all()
    # Canceled orders never enter eligible_for_delivery_kpi
    assert not clean.loc[clean["is_canceled"], "eligible_for_delivery_kpi"].any()

    # W02: Negative durations set to NaN in valid analysis columns
    for col in ["approval_time_hours", "processing_time_hours", "transit_time_hours", "total_delivery_time_hours"]:
        non_null = clean[col].dropna()
        assert (non_null >= 0).all(), f"Negative duration leaked into {col}"

    # Calendar validation artifact matches Group A counts
    cal_df = pd.read_csv(resolve_project_path("artifacts/tables/data_integration/delivery_calendar_day_validation.csv"))
    grp_a = cal_df.iloc[0]
    assert int(grp_a["Late_By_Raw_Timestamp"]) == 7_827
    assert int(grp_a["Late_By_Calendar_Day"]) == 6_535
    assert int(grp_a["Same_Day_Diff_Hour_Edge_Cases"]) == 1_292


# ---------------------------------------------------------------------------
# Group G — Metadata, Leakage Control, Time Coverage & 28 BQs
# ---------------------------------------------------------------------------

def test_group_g_metadata_leakage_time_and_28_bqs() -> None:
    """Verify Data Dictionary, Lineage, Contract, Leakage Registry, 28 BQs, and continuous time coverage."""
    clean = pd.read_parquet(resolve_project_path("data/interim/clean_orders.parquet"))

    dd = pd.read_csv(resolve_project_path("data/metadata/integrated_data_dictionary.csv"))
    lin = pd.read_csv(resolve_project_path("data/metadata/integrated_data_lineage.csv"))
    reg = pd.read_csv(resolve_project_path("data/metadata/feature_availability_registry.csv"))
    assert list(dd["Column_Name"]) == list(clean.columns)
    assert list(lin["Output_Column"]) == list(clean.columns)
    assert list(reg["Column_Name"]) == list(clean.columns)

    # W07: Review and post-delivery flags must be marked disallowed for early prediction
    reg_idx = reg.set_index("Column_Name")
    for leak_col in [
        "review_score",
        "has_review",
        "has_multi_review",
        "has_review_binary_conflict",
        "order_status",
        "is_late",
        "delivery_delay_days",
        "eligible_for_delivery_kpi",
    ]:
        assert str(reg_idx.loc[leak_col, "Early_Prediction_Allowed"]) == "False"

    # Contract & schema JSON
    contract = yaml.safe_load(resolve_project_path("data/metadata/integrated_data_contract.yaml").read_text(encoding="utf-8"))
    schema_json = json.loads(resolve_project_path("data/metadata/integrated_dataset_schema.json").read_text(encoding="utf-8"))
    assert contract["expected_row_count"] == 99_441
    assert schema_json["row_count"] == 99_441
    assert schema_json["column_count"] == len(clean.columns)

    # 28 Business Questions (Q01-Q28)
    bq2 = pd.read_csv(resolve_project_path("data/metadata/business_question_coverage_v2.csv"))
    assert len(bq2) == 28
    assert list(bq2["Question_ID"]) == [f"Q{i:02d}" for i in range(1, 29)]

    # Continuous monthly coverage (26 calendar months 2016-09..2018-10 including 2016-11=0)
    mcov = pd.read_csv(resolve_project_path("artifacts/tables/data_integration/monthly_data_coverage.csv"))
    assert len(mcov) == 26
    nov16 = mcov[mcov["Year_Month"] == "2016-11"].iloc[0]
    assert int(nov16["Total_Orders"]) == 0
    assert bool(nov16["Low_Sample_Flag"]) is True
    assert bool(nov16["Boundary_Period_Flag"]) is True

    cfg = load_yaml_config("configs/data_integration_config.yaml")
    assert cfg["time_coverage"]["dashboard_default_start_month"] == "2017-01"
    assert cfg["time_coverage"]["dashboard_default_end_month"] == "2018-08"


# ---------------------------------------------------------------------------
# Group H — Scope Boundaries
# ---------------------------------------------------------------------------

def test_group_h_scope_boundaries() -> None:
    """Ensure model/tuning/UI directories remain empty prior to TASK 05+."""
    from src.utils.config_loader import load_all_configs

    status = load_all_configs()["project"]["project"]["status"]
    dirs_to_check: list[str] = []
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06", "TASK_07")):
        dirs_to_check.append("models/main_model")
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05", "TASK_06")):
        dirs_to_check.extend(["models/trained", "artifacts/tuning"])
    if status.startswith(("TASK_01", "TASK_02", "TASK_03", "TASK_04", "TASK_05")):
        dirs_to_check.extend(["models/baseline", "artifacts/metrics", "artifacts/predictions"])
    if status.startswith(("TASK_01", "TASK_02", "TASK_03")):
        dirs_to_check.insert(0, "data/processed")
    for empty_dir in dirs_to_check:
        files = [p for p in resolve_project_path(empty_dir).rglob("*") if p.is_file()]
        assert files == [], f"Unexpected out-of-scope files in {empty_dir}: {files}"
