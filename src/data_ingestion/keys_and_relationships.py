"""Primary key, foreign key, cardinality, geolocation, and ERD auditing for TASK 01.6."""

from __future__ import annotations

import gc
import logging
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)


def _audit_key(
    df: pd.DataFrame,
    table_name: str,
    key_cols: list[str],
    role_desc: str,
) -> dict[str, Any]:
    total = len(df)
    null_rows = int(df[key_cols].isna().any(axis=1).sum())
    non_null_df = df.dropna(subset=key_cols)
    unique_count = int(non_null_df.drop_duplicates(subset=key_cols).shape[0])
    dup_rows = int(non_null_df.duplicated(subset=key_cols).sum())
    is_unique = (null_rows == 0) and (dup_rows == 0)
    return {
        "Table_Name": table_name,
        "Key_Columns": " + ".join(key_cols),
        "Key_Role_Audited": role_desc,
        "Total_Rows": total,
        "Null_Key_Rows": null_rows,
        "Unique_Key_Count": unique_count,
        "Duplicate_Key_Rows": dup_rows,
        "Is_Unique_NonNull": is_unique,
    }


def _audit_fk(
    src_series: pd.Series,
    tgt_series: pd.Series,
    rel_name: str,
    src_table: str,
    src_col: str,
    tgt_table: str,
    tgt_col: str,
    cardinality: str,
    row_mult_risk: str,
    integration_proposal: str,
) -> dict[str, Any]:
    src_non_null = src_series.dropna()
    tgt_non_null = tgt_series.dropna()

    src_unique = set(src_non_null.unique())
    tgt_unique = set(tgt_non_null.unique())
    matched_unique = src_unique & tgt_unique
    unmatched_unique = src_unique - tgt_unique

    src_rows_matched = int(src_non_null.isin(tgt_unique).sum())
    src_rows_total = int(len(src_series))
    src_nulls = int(src_series.isna().sum())
    src_rows_unmatched = int(len(src_non_null) - src_rows_matched)

    return {
        "Relationship": rel_name,
        "Source_Table": src_table,
        "Source_Column": src_col,
        "Target_Table": tgt_table,
        "Target_Column": tgt_col,
        "Source_Total_Rows": src_rows_total,
        "Source_Null_Keys": src_nulls,
        "Source_Unique_Keys": len(src_unique),
        "Target_Unique_Keys": len(tgt_unique),
        "Matched_Unique_Keys": len(matched_unique),
        "Unmatched_Unique_Keys": len(unmatched_unique),
        "Unique_Key_Match_Rate": round(len(matched_unique) / len(src_unique), 6) if src_unique else 0.0,
        "Source_Rows_Matched": src_rows_matched,
        "Source_Rows_Unmatched": src_rows_unmatched,
        "Row_Match_Rate": round(src_rows_matched / len(src_non_null), 6) if len(src_non_null) > 0 else 0.0,
        "Observed_Cardinality": cardinality,
        "Row_Multiplication_Risk": row_mult_risk,
        "Proposed_Integration_Strategy": integration_proposal,
    }


def run_keys_and_relationships_audit(
    audit_tables_dir: Path | None = None,
    metadata_dir: Path | None = None,
    audit_figs_dir: Path | None = None,
) -> dict[str, Any]:
    """Audit primary keys, foreign keys, cardinality, geolocation dispersion, and build ERD."""
    configs = load_all_configs()
    raw_dir = resolve_project_path(configs["project"]["dataset"]["raw_data_path"])
    metadata_dir = metadata_dir or resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    audit_tables_dir = audit_tables_dir or (resolve_project_path(configs["project"]["paths"]["tables_dir"]) / "data_audit")
    audit_figs_dir = audit_figs_dir or (resolve_project_path(configs["project"]["paths"]["figures_dir"]) / "data_audit")
    metadata_dir.mkdir(parents=True, exist_ok=True)
    audit_tables_dir.mkdir(parents=True, exist_ok=True)
    audit_figs_dir.mkdir(parents=True, exist_ok=True)

    # Load minimal key columns
    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv", usecols=["order_id", "customer_id"])
    items = pd.read_csv(
        raw_dir / "olist_order_items_dataset.csv",
        usecols=["order_id", "order_item_id", "product_id", "seller_id"],
    )
    payments = pd.read_csv(
        raw_dir / "olist_order_payments_dataset.csv",
        usecols=["order_id", "payment_sequential"],
    )
    reviews = pd.read_csv(
        raw_dir / "olist_order_reviews_dataset.csv",
        usecols=["review_id", "order_id", "review_score"],
    )
    customers = pd.read_csv(
        raw_dir / "olist_customers_dataset.csv",
        usecols=["customer_id", "customer_unique_id", "customer_zip_code_prefix"],
        dtype={"customer_zip_code_prefix": "string"},
    )
    sellers = pd.read_csv(
        raw_dir / "olist_sellers_dataset.csv",
        usecols=["seller_id", "seller_zip_code_prefix"],
        dtype={"seller_zip_code_prefix": "string"},
    )
    products = pd.read_csv(
        raw_dir / "olist_products_dataset.csv",
        usecols=["product_id", "product_category_name"],
    )
    trans = pd.read_csv(
        raw_dir / "product_category_name_translation.csv",
        usecols=["product_category_name", "product_category_name_english"],
    )
    geo = pd.read_csv(
        raw_dir / "olist_geolocation_dataset.csv",
        usecols=["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"],
        dtype={"geolocation_zip_code_prefix": "string"},
    )

    pk_rows = [
        _audit_key(orders, "olist_orders_dataset.csv", ["order_id"], "Primary Key (cấp đơn hàng)"),
        _audit_key(items, "olist_order_items_dataset.csv", ["order_id", "order_item_id"], "Composite Primary Key"),
        _audit_key(items, "olist_order_items_dataset.csv", ["order_id"], "Foreign Key (1-N theo đơn hàng)"),
        _audit_key(payments, "olist_order_payments_dataset.csv", ["order_id", "payment_sequential"], "Composite Primary Key"),
        _audit_key(payments, "olist_order_payments_dataset.csv", ["order_id"], "Foreign Key (1-N theo đơn hàng)"),
        _audit_key(reviews, "olist_order_reviews_dataset.csv", ["review_id"], "Candidate PK (cần kiểm tra trùng review_id)"),
        _audit_key(reviews, "olist_order_reviews_dataset.csv", ["order_id"], "Foreign Key (1-N theo đơn hàng)"),
        _audit_key(reviews, "olist_order_reviews_dataset.csv", ["review_id", "order_id"], "Composite Key (review_id + order_id)"),
        _audit_key(customers, "olist_customers_dataset.csv", ["customer_id"], "Primary Key (khóa theo đơn hàng)"),
        _audit_key(customers, "olist_customers_dataset.csv", ["customer_unique_id"], "Business Key (khách hàng thực tế quay lại)"),
        _audit_key(sellers, "olist_sellers_dataset.csv", ["seller_id"], "Primary Key"),
        _audit_key(products, "olist_products_dataset.csv", ["product_id"], "Primary Key"),
        _audit_key(geo, "olist_geolocation_dataset.csv", ["geolocation_zip_code_prefix"], "ZIP prefix (KHÔNG duy nhất)"),
        _audit_key(geo, "olist_geolocation_dataset.csv", ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"], "Composite Coordinate Tuple"),
        _audit_key(trans, "product_category_name_translation.csv", ["product_category_name"], "Primary Key"),
    ]

    # Geolocation dispersion summary per zip
    geo_zip_stats = (
        geo.groupby("geolocation_zip_code_prefix", dropna=True)
        .agg(
            coord_count=("geolocation_lat", "size"),
            lat_std=("geolocation_lat", "std"),
            lng_std=("geolocation_lng", "std"),
        )
    )
    geo_summary = {
        "total_geo_rows": int(len(geo)),
        "unique_zip_prefixes": int(len(geo_zip_stats)),
        "max_coords_per_zip": int(geo_zip_stats["coord_count"].max()),
        "median_coords_per_zip": float(geo_zip_stats["coord_count"].median()),
        "zips_with_high_dispersion_std_gt_0_5": int(
            ((geo_zip_stats["lat_std"].fillna(0) > 0.5) | (geo_zip_stats["lng_std"].fillna(0) > 0.5)).sum()
        ),
    }

    fk_rows = [
        _audit_fk(
            orders["customer_id"],
            customers["customer_id"],
            "Orders -> Customers",
            "olist_orders_dataset.csv",
            "customer_id",
            "olist_customers_dataset.csv",
            "customer_id",
            "1:1 (customer_id duy nhất mỗi đơn)",
            "LOW (1:1)",
            "LEFT JOIN trực tiếp từ orders sang customers trên customer_id (validate='one_to_one').",
        ),
        _audit_fk(
            items["order_id"],
            orders["order_id"],
            "Order Items -> Orders",
            "olist_order_items_dataset.csv",
            "order_id",
            "olist_orders_dataset.csv",
            "order_id",
            "N:1 (nhiều mặt hàng thuộc 1 đơn)",
            "HIGH nếu JOIN thô vào orders",
            "Tổng hợp order_items theo order_id (kèm seller/product info) trước khi LEFT JOIN vào orders (validate='one_to_one').",
        ),
        _audit_fk(
            items["product_id"],
            products["product_id"],
            "Order Items -> Products",
            "olist_order_items_dataset.csv",
            "product_id",
            "olist_products_dataset.csv",
            "product_id",
            "N:1",
            "LOW (N:1 từ items)",
            "LEFT JOIN products vào order_items (validate='many_to_one') trước khi tổng hợp cấp order_id.",
        ),
        _audit_fk(
            items["seller_id"],
            sellers["seller_id"],
            "Order Items -> Sellers",
            "olist_order_items_dataset.csv",
            "seller_id",
            "olist_sellers_dataset.csv",
            "seller_id",
            "N:1",
            "LOW (N:1 từ items)",
            "LEFT JOIN sellers vào order_items (validate='many_to_one') trước khi tổng hợp cấp order_id.",
        ),
        _audit_fk(
            payments["order_id"],
            orders["order_id"],
            "Payments -> Orders",
            "olist_order_payments_dataset.csv",
            "order_id",
            "olist_orders_dataset.csv",
            "order_id",
            "N:1 (nhiều giao dịch thanh toán mỗi đơn)",
            "HIGH nếu JOIN thô vào orders",
            "Tổng hợp payments theo order_id trước khi LEFT JOIN vào orders (validate='one_to_one').",
        ),
        _audit_fk(
            reviews["order_id"],
            orders["order_id"],
            "Reviews -> Orders",
            "olist_order_reviews_dataset.csv",
            "order_id",
            "olist_orders_dataset.csv",
            "order_id",
            "N:1 (có đơn có >1 bản ghi review)",
            "MEDIUM-HIGH nếu JOIN thô vào orders",
            "Chuẩn hóa/khử trùng reviews về tối đa 1 bản ghi đại diện mỗi order_id trước khi LEFT JOIN.",
        ),
        _audit_fk(
            customers["customer_zip_code_prefix"],
            geo["geolocation_zip_code_prefix"],
            "Customers -> Geolocation",
            "olist_customers_dataset.csv",
            "customer_zip_code_prefix",
            "olist_geolocation_dataset.csv",
            "geolocation_zip_code_prefix",
            "N:M (1 ZIP có rất nhiều tọa độ)",
            "CRITICAL (nhân bản hàng triệu dòng nếu JOIN thô)",
            "Tổng hợp geolocation về 1 tọa độ đại diện (median lat/lng sau lọc ngoài Brazil) theo ZIP prefix trước khi LEFT JOIN.",
        ),
        _audit_fk(
            sellers["seller_zip_code_prefix"],
            geo["geolocation_zip_code_prefix"],
            "Sellers -> Geolocation",
            "olist_sellers_dataset.csv",
            "seller_zip_code_prefix",
            "olist_geolocation_dataset.csv",
            "geolocation_zip_code_prefix",
            "N:M (1 ZIP có rất nhiều tọa độ)",
            "CRITICAL (nhân bản bùng nổ nếu JOIN thô)",
            "Dùng bảng geolocation đã tổng hợp theo ZIP prefix để LEFT JOIN (validate='many_to_one').",
        ),
        _audit_fk(
            products["product_category_name"],
            trans["product_category_name"],
            "Products -> Category Translation",
            "olist_products_dataset.csv",
            "product_category_name",
            "product_category_name_translation.csv",
            "product_category_name",
            "N:1 (một số danh mục/giá trị thiếu không có bản dịch)",
            "LOW (N:1)",
            "LEFT JOIN translation vào products; giữ nhãn gốc hoặc 'unknown' cho danh mục thiếu bản dịch.",
        ),
    ]

    rel_card_rows = [
        {
            "Relationship": row["Relationship"],
            "Observed_Cardinality": row["Observed_Cardinality"],
            "Row_Multiplication_Risk": row["Row_Multiplication_Risk"],
            "Unmatched_Source_Rows": row["Source_Rows_Unmatched"],
            "Source_Null_Keys": row["Source_Null_Keys"],
            "Action_Required_In_TASK_02": row["Proposed_Integration_Strategy"],
        }
        for row in fk_rows
    ]

    pd.DataFrame(pk_rows).to_csv(audit_tables_dir / "primary_key_audit.csv", index=False, encoding="utf-8")
    pd.DataFrame(fk_rows).to_csv(audit_tables_dir / "foreign_key_audit.csv", index=False, encoding="utf-8")
    pd.DataFrame(rel_card_rows).to_csv(audit_tables_dir / "relationship_cardinality.csv", index=False, encoding="utf-8")

    # Build Mermaid ERD
    mmd_content = """erDiagram
    OLIST_ORDERS {
        string order_id PK "Đơn vị phân tích cuối cùng"
        string customer_id FK
        string order_status
        datetime order_purchase_timestamp
        datetime order_approved_at
        datetime order_delivered_carrier_date
        datetime order_delivered_customer_date
        datetime order_estimated_delivery_date
    }
    OLIST_CUSTOMERS {
        string customer_id PK
        string customer_unique_id "Khách hàng thực tế"
        string customer_zip_code_prefix FK
        string customer_city
        string customer_state
    }
    OLIST_ORDER_ITEMS {
        string order_id PK,FK "Rủi ro nhân bản nếu JOIN thô"
        int order_item_id PK
        string product_id FK
        string seller_id FK
        datetime shipping_limit_date
        float price
        float freight_value
    }
    OLIST_ORDER_PAYMENTS {
        string order_id PK,FK "Rủi ro nhân bản nếu JOIN thô"
        int payment_sequential PK
        string payment_type
        int payment_installments
        float payment_value
    }
    OLIST_ORDER_REVIEWS {
        string review_id "Candidate PK (có trùng)"
        string order_id FK "Có đơn >1 review (cần tổng hợp)"
        int review_score "Nguồn Target review_score <= 2"
        datetime review_creation_date
        datetime review_answer_timestamp
    }
    OLIST_PRODUCTS {
        string product_id PK
        string product_category_name FK
        float product_weight_g
        float product_length_cm
        float product_height_cm
        float product_width_cm
    }
    OLIST_SELLERS {
        string seller_id PK
        string seller_zip_code_prefix FK
        string seller_city
        string seller_state
    }
    OLIST_GEOLOCATION {
        string geolocation_zip_code_prefix "KHÔNG duy nhất (1-N lớn)"
        float geolocation_lat
        float geolocation_lng
        string geolocation_city
        string geolocation_state
    }
    CATEGORY_TRANSLATION {
        string product_category_name PK
        string product_category_name_english
    }

    OLIST_CUSTOMERS ||--|| OLIST_ORDERS : "customer_id (1:1)"
    OLIST_ORDERS ||--o{ OLIST_ORDER_ITEMS : "order_id (1:N - nhân bản nếu JOIN thô)"
    OLIST_ORDERS ||--o{ OLIST_ORDER_PAYMENTS : "order_id (1:N - nhân bản nếu JOIN thô)"
    OLIST_ORDERS ||--o{ OLIST_ORDER_REVIEWS : "order_id (1:N - đa review)"
    OLIST_PRODUCTS ||--o{ OLIST_ORDER_ITEMS : "product_id (1:N)"
    OLIST_SELLERS ||--o{ OLIST_ORDER_ITEMS : "seller_id (1:N)"
    OLIST_PRODUCTS }o--|| CATEGORY_TRANSLATION : "product_category_name (N:1)"
    OLIST_CUSTOMERS }o--o{ OLIST_GEOLOCATION : "zip_prefix (N:M - CRITICAL nếu JOIN thô)"
    OLIST_SELLERS }o--o{ OLIST_GEOLOCATION : "zip_prefix (N:M - CRITICAL nếu JOIN thô)"
"""
    erd_mmd_path = metadata_dir / "dataset_erd.mmd"
    erd_mmd_path.write_text(mmd_content, encoding="utf-8")

    # Render ERD PNG with matplotlib
    _render_erd_diagram(audit_figs_dir / "dataset_erd.png", pk_rows, fk_rows)

    del orders, items, payments, reviews, customers, sellers, products, trans, geo
    gc.collect()

    return {
        "pk_rows": pk_rows,
        "fk_rows": fk_rows,
        "geo_summary": geo_summary,
        "erd_mmd_path": str(erd_mmd_path),
        "erd_png_path": str(audit_figs_dir / "dataset_erd.png"),
    }


def _render_erd_diagram(
    output_path: Path,
    pk_rows: list[dict[str, Any]],
    fk_rows: list[dict[str, Any]],
) -> None:
    """Render a clean architectural ERD diagram showing cardinality and row-multiplication risks."""
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=160)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50,
        96.5,
        "SƠ ĐỒ QUAN HỆ DỮ LIỆU OLIST (9 BẢNG) — ĐƠN VỊ PHÂN TÍCH: order_id",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        color="#1a202c",
    )
    ax.text(
        50,
        93.2,
        "Màu đỏ: Quan hệ 1:N / N:M có nguy cơ nhân bản bản ghi nếu JOIN thô trước khi tổng hợp",
        ha="center",
        va="center",
        fontsize=10,
        color="#c53030",
    )

    boxes = {
        "orders": (38, 52, 24, 15, "#ebf8ff", "#2b6cb0", "olist_orders_dataset\nPK: order_id (ĐƠN VỊ CHÍNH)\nFK: customer_id\norder_status + 5 timestamps"),
        "customers": (4, 53, 22, 13, "#f0fff4", "#2f855a", "olist_customers_dataset\nPK: customer_id\nUnique ID: customer_unique_id\nFK: customer_zip_code_prefix"),
        "reviews": (38, 75, 24, 12, "#fff5f5", "#c53030", "olist_order_reviews_dataset\nCandidate PK: review_id\nFK: order_id (1:N đa review)\nTarget proxy: review_score <= 2"),
        "payments": (74, 53, 22, 13, "#fff5f5", "#c53030", "olist_order_payments_dataset\nPK: (order_id, payment_sequential)\nFK: order_id (1:N)\npayment_type, installments, value"),
        "items": (38, 28, 24, 14, "#fff5f5", "#c53030", "olist_order_items_dataset\nPK: (order_id, order_item_id)\nFK: order_id, product_id, seller_id\nprice, freight_value, shipping_limit"),
        "products": (10, 6, 23, 13, "#f7fafc", "#4a5568", "olist_products_dataset\nPK: product_id\nFK: product_category_name\nweight_g, length/height/width_cm"),
        "translation": (68, 6, 25, 11, "#f7fafc", "#4a5568", "product_category_name_translation\nPK: product_category_name\nproduct_category_name_english"),
        "sellers": (40, 6, 22, 12, "#f0fff4", "#2f855a", "olist_sellers_dataset\nPK: seller_id\nFK: seller_zip_code_prefix\nseller_city, seller_state"),
        "geo": (4, 28, 23, 13, "#fff5f5", "#c53030", "olist_geolocation_dataset\nZIP prefix KHÔNG duy nhất (N:M)\nlat, lng, city, state\n(Cần tổng hợp trước khi JOIN)"),
    }

    for _, (x, y, w, h, fc, ec, text) in boxes.items():
        patch = FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0.6,rounding_size=1.5",
            facecolor=fc,
            edgecolor=ec,
            linewidth=2.0,
        )
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.4, color="#1a202c")

    def draw_link(x1: float, y1: float, x2: float, y2: float, label: str, danger: bool = False) -> None:
        color = "#c53030" if danger else "#2b6cb0"
        style = "--" if danger else "-"
        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops={"arrowstyle": "->", "color": color, "lw": 1.8, "ls": style},
        )
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(
            mx,
            my,
            label,
            ha="center",
            va="center",
            fontsize=8,
            fontweight="bold",
            color=color,
            bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "edgecolor": color, "alpha": 0.9},
        )

    draw_link(26, 59.5, 38, 59.5, "1:1\ncustomer_id", danger=False)
    draw_link(50, 75, 50, 67, "N:1 (đa review)\norder_id", danger=True)
    draw_link(74, 59.5, 62, 59.5, "N:1\norder_id", danger=True)
    draw_link(50, 42, 50, 52, "N:1 (nhiều item)\norder_id", danger=True)
    draw_link(38, 32, 30, 19, "N:1\nproduct_id", danger=False)
    draw_link(51, 28, 51, 18, "N:1\nseller_id", danger=False)
    draw_link(33, 12, 68, 12, "N:1\ncategory", danger=False)
    draw_link(15, 53, 15, 41, "N:M (CRITICAL)\nzip_prefix", danger=True)
    draw_link(40, 15, 27, 30, "N:M (CRITICAL)\nzip_prefix", danger=True)

    plt.tight_layout()
    plt.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
