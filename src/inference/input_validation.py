"""Input validation and business payload schema contracts for T1 inference (TASK 05.10 / W27)."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import yaml

from src.utils.paths import resolve_project_path


FORBIDDEN_INFERENCE_FIELDS = {
    "order_status",
    "order_status_raw",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "delivery_delay_days",
    "is_late",
    "late_days",
    "early_days",
    "processing_time_hours",
    "transit_time_hours",
    "total_delivery_time_hours",
    "review_score",
    "selected_review_score",
    "selected_review_answer_timestamp",
    "target_low_review",
}

REQUIRED_ORDER_FIELDS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_estimated_delivery_date",
    "customer_state_clean",
]

REQUIRED_ITEM_FIELDS = [
    "order_item_id",
    "product_id",
    "seller_id",
    "price",
    "freight_value",
]


def validate_structured_order_payload(payload: dict[str, Any]) -> None:
    """Validate structured Order + Items + Payments payload against T1 rules without fabricating missing values."""
    if not isinstance(payload, dict):
        raise ValueError("Payload must be a dict containing 'order_info', 'items', and 'payments'.")

    order_info = payload.get("order_info", {})
    items = payload.get("items", [])
    payments = payload.get("payments", [])

    # Reject forbidden future/target fields
    bad_fields = sorted(set(order_info.keys()) & FORBIDDEN_INFERENCE_FIELDS)
    if bad_fields:
        raise ValueError(f"Forbidden post-event/target fields supplied at inference: {bad_fields}")

    for f in REQUIRED_ORDER_FIELDS:
        if f not in order_info or pd.isna(order_info[f]) or str(order_info[f]).strip() == "":
            raise ValueError(f"Missing required order field: {f}")

    t0 = pd.Timestamp(order_info["order_purchase_timestamp"])
    t1 = pd.Timestamp(order_info["order_approved_at"])
    est = pd.Timestamp(order_info["order_estimated_delivery_date"])
    if pd.isna(t0) or pd.isna(t1) or pd.isna(est):
        raise ValueError("Invalid timestamp in required order fields.")
    if t1 < t0:
        raise ValueError(f"order_approved_at ({t1}) cannot precede order_purchase_timestamp ({t0}).")

    if not items or len(items) == 0:
        raise ValueError("Structured inference payload requires non-empty 'items' list (no zero-item guessing).")

    for idx, it in enumerate(items):
        for rf in REQUIRED_ITEM_FIELDS:
            if rf not in it or pd.isna(it[rf]):
                raise ValueError(f"Item[{idx}] missing required field: {rf}")
        if float(it["price"]) < 0 or float(it["freight_value"]) < 0:
            raise ValueError(f"Item[{idx}] negative price/freight not allowed.")

    if payments is not None:
        for idx, p in enumerate(payments):
            if float(p.get("payment_value", 0.0)) < 0:
                raise ValueError(f"Payment[{idx}] negative payment_value not allowed.")


def export_inference_contracts_v2() -> None:
    """Write inference_feature_contract_v2.yaml, raw_input_schema.json, batch_inference_schema.json, and validation rules."""
    meta_dir = resolve_project_path("data/metadata")
    meta_dir.mkdir(parents=True, exist_ok=True)

    raw_schema = {
        "schema_version": "2.0",
        "grain": "structured_order_payload (Order + Items + Payments)",
        "order_info": {
            "required": [
                {"name": "order_purchase_timestamp", "dtype": "datetime64[us]", "format": "ISO-8601"},
                {"name": "order_approved_at", "dtype": "datetime64[us]", "format": "ISO-8601"},
                {"name": "order_estimated_delivery_date", "dtype": "datetime64[us]", "format": "ISO-8601"},
                {"name": "customer_state_clean", "dtype": "string", "example": "SP"},
            ],
            "optional": [
                {"name": "order_id", "dtype": "string", "default": "NEW_INFERENCE_ORDER"},
                {"name": "customer_lat", "dtype": "float64", "nullable": True},
                {"name": "customer_lng", "dtype": "float64", "nullable": True},
                {"name": "customer_has_valid_geo", "dtype": "bool", "nullable": True},
                {"name": "customer_geo_high_dispersion", "dtype": "bool", "nullable": True},
            ],
        },
        "items": {
            "required_per_item": [
                {"name": "order_item_id", "dtype": "int64"},
                {"name": "product_id", "dtype": "string"},
                {"name": "seller_id", "dtype": "string"},
                {"name": "price", "dtype": "float64"},
                {"name": "freight_value", "dtype": "float64"},
            ],
            "optional_per_item": [
                {"name": "product_category_clean_en", "dtype": "string", "fallback": "unknown"},
                {"name": "seller_state_clean", "dtype": "string", "fallback": "UNKNOWN"},
                {"name": "product_weight_g", "dtype": "float64", "nullable": True},
                {"name": "product_volume_cm3", "dtype": "float64", "nullable": True},
                {"name": "zero_weight", "dtype": "bool", "nullable": True},
                {"name": "seller_lat", "dtype": "float64", "nullable": True},
                {"name": "seller_lng", "dtype": "float64", "nullable": True},
                {"name": "seller_customer_distance_km", "dtype": "float64", "nullable": True},
            ],
        },
        "payments": {
            "optional_per_payment": [
                {"name": "payment_sequential", "dtype": "int64"},
                {"name": "payment_type", "dtype": "string"},
                {"name": "payment_value", "dtype": "float64"},
                {"name": "payment_installments", "dtype": "int64"},
            ],
            "note": "Empty payment list preserves payment_count=0 and NaN total_payment_value/max_payment_installments.",
        },
    }
    (meta_dir / "raw_input_schema.json").write_text(json.dumps(raw_schema, indent=2, ensure_ascii=False), encoding="utf-8")

    batch_schema = {
        "schema_version": "2.0",
        "supported_batch_modes": [
            {
                "mode": "MULTI_TABLE_CSV_BUNDLE (Recommended for Exact Multi-Item/Multi-Payment Orders)",
                "tables": ["orders.csv", "order_items.csv", "order_payments.csv"],
                "join_key": "order_id",
            },
            {
                "mode": "SINGLE_CSV_PRE_AGGREGATED_ORDER_LEVEL",
                "required_columns": [
                    "order_id", "order_purchase_timestamp", "order_approved_at", "order_estimated_delivery_date",
                    "customer_state_clean", "primary_seller_state", "n_items", "n_distinct_products",
                    "n_distinct_sellers", "n_distinct_categories", "total_price", "total_freight",
                    "mean_item_price", "min_item_price", "max_item_price", "primary_item_price",
                ],
                "optional_columns": [
                    "primary_seller_id", "total_product_weight_g", "max_product_weight_g",
                    "total_product_volume_cm3", "max_product_volume_cm3", "valid_weight_item_count",
                    "valid_volume_item_count", "missing_weight_item_count", "missing_volume_item_count",
                    "has_complete_weight", "has_complete_volume", "weight_coverage_rate", "volume_coverage_rate",
                    "primary_category_english", "total_payment_value", "payment_count",
                    "n_distinct_payment_types", "max_payment_installments", "has_voucher",
                    "is_multi_payment_type", "primary_payment_type", "primary_seller_distance_km",
                    "min_seller_customer_distance_km", "max_seller_customer_distance_km",
                    "mean_seller_customer_distance_km", "customer_has_valid_geo", "customer_geo_high_dispersion",
                ],
                "anti_fabrication_rule": "Never infer n_distinct_products=n_items or min/max_price=mean_price if omitted; leave missing for Train-fitted imputer unless explicitly supplied.",
            },
        ],
    }
    (meta_dir / "batch_inference_schema.json").write_text(json.dumps(batch_schema, indent=2, ensure_ascii=False), encoding="utf-8")

    rules = {
        "version": "2.0",
        "prediction_cutoff": "T1 = order_approved_at",
        "no_fabrication_rules": [
            "Do NOT default n_distinct_products to n_items when unknown",
            "Do NOT default n_distinct_sellers to 1 when items table unavailable",
            "Do NOT fill min_item_price/max_item_price with mean_item_price",
            "Do NOT invent payment installments or dataset-mean seller rates",
            "Do NOT replace missing geo coordinates with 0 km distance",
        ],
        "forbidden_inputs": sorted(FORBIDDEN_INFERENCE_FIELDS),
        "data_freshness_notice": "Olist historical store spans 2016-2018 only; predictions after 2018-10 require cold-start or explicit historical limitation banner.",
    }
    with open(meta_dir / "inference_validation_rules.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(rules, f, allow_unicode=True, sort_keys=False)

    contract_v2 = {
        "contract_version": "2.0",
        "prediction_cutoff": "T1 (order_approved_at)",
        "shared_offline_online_engine": "src.inference.feature_builder.build_inference_features_from_payload",
        "historical_lookup_engine": "src.inference.historical_lookup.lookup_order_historical_features",
        "supported_feature_sets": {
            "Feature_Set_A": 66,
            "Feature_Set_B": 93,
            "Ablation_B1_Seller_Only": 82,
            "Ablation_B2_Route_Only": 77,
        },
        "payload_contract_reference": "data/metadata/raw_input_schema.json",
        "batch_contract_reference": "data/metadata/batch_inference_schema.json",
        "parity_evidence": "artifacts/tables/experimental_setup/training_serving_parity_results.csv",
        "inference_freshness_limitation": "Olist dataset ends 2018-10; seller/route lookup reflects historical 2016-2018 Olist operations, not post-2018 live seller SLAs.",
    }
    with open(meta_dir / "inference_feature_contract_v2.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(contract_v2, f, allow_unicode=True, sort_keys=False)
