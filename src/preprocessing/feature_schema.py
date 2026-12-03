"""Feature Schema, Semantic Groups, and Model Feature Type Registry (TASK 05.11)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.feature_engineering.base_features import BASE_FEATURE_LIST
from src.utils.paths import resolve_project_path


CATEGORICAL_FEATURES = [
    "customer_state_clean",
    "primary_seller_state",
    "route_pair",
    "primary_category_english",
    "primary_payment_type",
]

BINARY_FEATURES = [
    "is_purchase_weekend",
    "is_multi_seller",
    "is_multi_category",
    "has_voucher",
    "is_multi_payment_type",
    "has_complete_weight",
    "has_complete_volume",
    "missing_weight_flag",
    "missing_volume_flag",
    "is_interstate_route",
    "missing_distance_flag",
    "customer_has_valid_geo",
    "customer_geo_high_dispersion",
    "seller_has_history",
    "seller_cold_start_flag",
    "seller_low_history_sample_flag",
    "route_has_history",
    "route_cold_start_flag",
    "route_low_history_sample_flag",
]

CYCLICAL_FEATURES = [
    "purchase_month_sin",
    "purchase_month_cos",
    "purchase_dow_sin",
    "purchase_dow_cos",
    "purchase_hour_sin",
    "purchase_hour_cos",
]

COUNT_FEATURES = [
    "purchase_month",
    "purchase_day_of_week",
    "purchase_hour",
    "approved_hour",
    "approved_day_of_week",
    "estimated_delivery_day_of_week",
    "n_items",
    "n_distinct_products",
    "n_distinct_sellers",
    "n_distinct_categories",
    "payment_count",
    "n_distinct_payment_types",
    "max_payment_installments",
    "seller_hist_approved_order_count",
    "seller_hist_order_count_30d",
    "seller_hist_order_count_90d",
    "seller_hist_completed_delivery_count",
    "seller_hist_late_order_count",
    "sellers_cold_start_count",
    "route_hist_approved_order_count",
    "route_hist_order_count_30d",
    "route_hist_order_count_90d",
    "route_hist_completed_delivery_count",
    "route_hist_late_count",
]


def get_feature_columns_for_set(all_b_cols: list[str], feature_set: str) -> list[str]:
    """Return ordered feature column list for A (66), B1 (82), B2 (77), or B/B3 (93)."""
    fs = feature_set.upper()
    if fs == "A":
        return [c for c in BASE_FEATURE_LIST if c in all_b_cols]
    if fs == "B1":
        return [
            c
            for c in all_b_cols
            if not c.startswith("route_hist_")
            and c not in ("route_has_history", "route_cold_start_flag", "route_low_history_sample_flag")
        ]
    if fs == "B2":
        return [
            c
            for c in all_b_cols
            if not c.startswith(("seller_hist_", "sellers_"))
            and c not in ("seller_has_history", "seller_cold_start_flag", "seller_low_history_sample_flag")
        ]
    if fs in ("B", "B3"):
        return list(all_b_cols)
    raise ValueError(f"Unsupported feature_set: {feature_set}")


def split_feature_roles(feature_cols: list[str]) -> dict[str, list[str]]:
    """Partition feature_cols into num_scale, num_passthrough, and categorical."""
    cat_cols = [c for c in feature_cols if c in CATEGORICAL_FEATURES]
    pass_cols = [c for c in feature_cols if c in BINARY_FEATURES or c in CYCLICAL_FEATURES]
    scale_cols = [c for c in feature_cols if c not in cat_cols and c not in pass_cols]
    return {
        "num_scale": scale_cols,
        "num_passthrough": pass_cols,
        "categorical": cat_cols,
    }


def prepare_X_for_sklearn(X: pd.DataFrame, feature_cols: list[str]) -> pd.DataFrame:
    """Safely cast nullable pandas dtypes to standard numpy float64 / object strings for sklearn."""
    sub = X[feature_cols].copy()
    for col in feature_cols:
        if col in CATEGORICAL_FEATURES:
            s = sub[col].astype("object")
            sub[col] = s.where(pd.notna(s), np.nan)
        else:
            sub[col] = pd.to_numeric(sub[col], errors="coerce").astype("float64")
    return sub


def build_model_feature_type_registry(feat_b: pd.DataFrame) -> pd.DataFrame:
    """Build and persist data/metadata/model_feature_type_registry.csv covering all 93 features."""
    meta_dir = resolve_project_path("data/metadata")
    lineage = pd.read_csv(meta_dir / "model_feature_lineage.csv").set_index("Feature_Name")
    feat_cols = [c for c in feat_b.columns if c != "order_id"]

    rows = []
    for col in feat_cols:
        lin = lineage.loc[col]
        if col in CATEGORICAL_FEATURES:
            sem = "Categorical"
            scale_req = "No (OneHotEncoded)"
            enc_req = "OneHotEncoder(handle_unknown=ignore)"
            miss_str = "Constant('__MISSING__')"
        elif col in BINARY_FEATURES:
            sem = "Binary_Flag"
            scale_req = "No (Passthrough [0,1])"
            enc_req = "None"
            miss_str = "Median (Train-only fallback)"
        elif col in CYCLICAL_FEATURES:
            sem = "Cyclical_SinCos"
            scale_req = "No (Bounded [-1,1])"
            enc_req = "None"
            miss_str = "Median (Train-only)"
        elif col in COUNT_FEATURES:
            sem = "Count_Discrete"
            scale_req = "Yes_For_Linear_Only"
            enc_req = "None"
            miss_str = "Median (Train-only)"
        elif "ratio" in col or "rate" in col or col == "freight_per_kg" or "per_100km" in col:
            sem = "Ratio_Or_Rate"
            scale_req = "Yes_For_Linear_Only"
            enc_req = "None"
            miss_str = "Median_With_ColdStart_Or_Missing_Flag"
        else:
            sem = "Continuous"
            scale_req = "Yes_For_Linear_Only"
            enc_req = "None"
            miss_str = "Median (Train-only)"

        rows.append(
            {
                "Feature_Name": col,
                "Feature_Group": str(lin["Feature_Group_ID"]),
                "Feature_Set": str(lin["Feature_Sets"]),
                "Data_Type": str(feat_b[col].dtype),
                "Semantic_Type": sem,
                "Unit": str(lin["Unit"]),
                "Nullable": bool(feat_b[col].isna().any()),
                "Scaling_Required": scale_req,
                "Encoding_Required": enc_req,
                "Missing_Strategy": miss_str,
                "Inference_Source": "PIT_Event_Store" if col not in BASE_FEATURE_LIST else "Structured_Payload_T1",
                "Availability_Status": str(lin["Availability_At_T1"]),
                "Leakage_Risk": "NONE_AUDITED_AT_T1",
            }
        )
    df_reg = pd.DataFrame(rows)
    df_reg.to_csv(meta_dir / "model_feature_type_registry.csv", index=False, encoding="utf-8")
    return df_reg
