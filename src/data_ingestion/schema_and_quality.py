"""Schema inspection and table-level data quality profiling for TASK 01.5."""

from __future__ import annotations

import gc
import logging
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.data_ingestion.acquire import EXPECTED_OLIST_FILES
from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)

EXPECTED_COLUMN_SPECS: dict[str, dict[str, tuple[str, str]]] = {
    "olist_orders_dataset.csv": {
        "order_id": ("string", "ID"),
        "customer_id": ("string", "ID"),
        "order_status": ("string", "Categorical"),
        "order_purchase_timestamp": ("datetime64[ns]", "Datetime"),
        "order_approved_at": ("datetime64[ns]", "Datetime"),
        "order_delivered_carrier_date": ("datetime64[ns]", "Datetime"),
        "order_delivered_customer_date": ("datetime64[ns]", "Datetime"),
        "order_estimated_delivery_date": ("datetime64[ns]", "Datetime"),
    },
    "olist_order_items_dataset.csv": {
        "order_id": ("string", "ID"),
        "order_item_id": ("int64", "ID"),
        "product_id": ("string", "ID"),
        "seller_id": ("string", "ID"),
        "shipping_limit_date": ("datetime64[ns]", "Datetime"),
        "price": ("float64", "Numeric"),
        "freight_value": ("float64", "Numeric"),
    },
    "olist_order_payments_dataset.csv": {
        "order_id": ("string", "ID"),
        "payment_sequential": ("int64", "ID"),
        "payment_type": ("string", "Categorical"),
        "payment_installments": ("int64", "Numeric"),
        "payment_value": ("float64", "Numeric"),
    },
    "olist_order_reviews_dataset.csv": {
        "review_id": ("string", "ID"),
        "order_id": ("string", "ID"),
        "review_score": ("int64", "Numeric"),
        "review_comment_title": ("string", "Text"),
        "review_comment_message": ("string", "Text"),
        "review_creation_date": ("datetime64[ns]", "Datetime"),
        "review_answer_timestamp": ("datetime64[ns]", "Datetime"),
    },
    "olist_customers_dataset.csv": {
        "customer_id": ("string", "ID"),
        "customer_unique_id": ("string", "ID"),
        "customer_zip_code_prefix": ("string", "ID"),
        "customer_city": ("string", "Categorical"),
        "customer_state": ("string", "Categorical"),
    },
    "olist_sellers_dataset.csv": {
        "seller_id": ("string", "ID"),
        "seller_zip_code_prefix": ("string", "ID"),
        "seller_city": ("string", "Categorical"),
        "seller_state": ("string", "Categorical"),
    },
    "olist_products_dataset.csv": {
        "product_id": ("string", "ID"),
        "product_category_name": ("string", "Categorical"),
        "product_name_lenght": ("float64", "Numeric"),
        "product_description_lenght": ("float64", "Numeric"),
        "product_photos_qty": ("float64", "Numeric"),
        "product_weight_g": ("float64", "Numeric"),
        "product_length_cm": ("float64", "Numeric"),
        "product_height_cm": ("float64", "Numeric"),
        "product_width_cm": ("float64", "Numeric"),
    },
    "olist_geolocation_dataset.csv": {
        "geolocation_zip_code_prefix": ("string", "ID"),
        "geolocation_lat": ("float64", "Numeric"),
        "geolocation_lng": ("float64", "Numeric"),
        "geolocation_city": ("string", "Categorical"),
        "geolocation_state": ("string", "Categorical"),
    },
    "product_category_name_translation.csv": {
        "product_category_name": ("string", "Categorical"),
        "product_category_name_english": ("string", "Categorical"),
    },
}

CANDIDATE_KEYS: dict[str, list[str]] = {
    "olist_orders_dataset.csv": ["order_id"],
    "olist_order_items_dataset.csv": ["order_id", "order_item_id"],
    "olist_order_payments_dataset.csv": ["order_id", "payment_sequential"],
    "olist_order_reviews_dataset.csv": ["review_id"],
    "olist_customers_dataset.csv": ["customer_id"],
    "olist_sellers_dataset.csv": ["seller_id"],
    "olist_products_dataset.csv": ["product_id"],
    "olist_geolocation_dataset.csv": ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng"],
    "product_category_name_translation.csv": ["product_category_name"],
}

MISSING_MEANING_MAP: dict[tuple[str, str], tuple[str, str]] = {
    (
        "olist_orders_dataset.csv",
        "order_approved_at",
    ): (
        "Đơn hủy hoặc chưa hoàn tất thanh toán có thể chưa có mốc duyệt đơn.",
        "Xóa dòng hoặc điền median sẽ làm mất tín hiệu đơn hủy/lỗi thanh toán.",
    ),
    (
        "olist_orders_dataset.csv",
        "order_delivered_carrier_date",
    ): (
        "Đơn chưa bàn giao cho đơn vị vận chuyển (canceled/processing/invoiced/created).",
        "Không phải lỗi dữ liệu; điền giả giá trị thời gian sẽ tạo leakage và sai lệch thời gian xử lý.",
    ),
    (
        "olist_orders_dataset.csv",
        "order_delivered_customer_date",
    ): (
        "Đơn chưa giao thành công tới khách hàng (đang vận chuyển, đã hủy hoặc thất lạc).",
        "Không được xóa mặc định nếu cần phân tích riêng đơn hủy/chưa giao; điền giá trị sẽ làm sai giao trễ.",
    ),
    (
        "olist_order_reviews_dataset.csv",
        "review_comment_title",
    ): (
        "Khách hàng chỉ chấm điểm sao mà không nhập tiêu đề nhận xét (bình thường trong TMĐT).",
        "Xóa dòng thiếu tiêu đề sẽ mất phần lớn dữ liệu đánh giá hợp lệ.",
    ),
    (
        "olist_order_reviews_dataset.csv",
        "review_comment_message",
    ): (
        "Khách hàng chấm điểm sao nhưng không viết nội dung bình luận.",
        "Xóa dòng thiếu bình luận sẽ gây thiên lệch chọn mẫu nghiêm trọng.",
    ),
    (
        "olist_products_dataset.csv",
        "product_category_name",
    ): (
        "Sản phẩm chưa được gắn danh mục trong hệ thống Olist.",
        "Khi join sang bảng dịch danh mục sẽ giữ nhãn thiếu nếu dùng left join; nên gán nhóm 'unknown' ở TASK 02 nếu cần.",
    ),
}


def _semantic_fallback(col: str, dtype: Any) -> str:
    lower = col.lower()
    if lower.endswith("_id") or "zip_code_prefix" in lower:
        return "ID"
    if "date" in lower or "timestamp" in lower or lower.endswith("_at"):
        return "Datetime"
    if "comment" in lower:
        return "Text"
    if pd.api.types.is_numeric_dtype(dtype):
        return "Numeric"
    return "Categorical"


def _expected_fallback(semantic: str, dtype: Any) -> str:
    if semantic == "Datetime":
        return "datetime64[ns]"
    if semantic == "Numeric":
        return str(dtype)
    return "string"


def run_schema_and_quality_audit(audit_dir: Path | None = None) -> dict[str, Any]:
    """Audit schema, missing values, duplicates, invalid values, outliers, datetimes, and order status."""
    configs = load_all_configs()
    raw_dir = resolve_project_path(configs["project"]["dataset"]["raw_data_path"])
    audit_dir = audit_dir or (resolve_project_path(configs["project"]["paths"]["tables_dir"]) / "data_audit")
    audit_dir.mkdir(parents=True, exist_ok=True)

    schema_rows: list[dict[str, Any]] = []
    missing_rows: list[dict[str, Any]] = []
    duplicate_rows: list[dict[str, Any]] = []
    invalid_rows: list[dict[str, Any]] = []
    outlier_rows: list[dict[str, Any]] = []
    datetime_rows: list[dict[str, Any]] = []
    order_status_rows: list[dict[str, Any]] = []
    datetime_anomalies: list[dict[str, Any]] = []

    for table_name in EXPECTED_OLIST_FILES:
        file_path = raw_dir / table_name
        LOGGER.info("Auditing schema and quality for %s", table_name)
        df = pd.read_csv(file_path, low_memory=False)
        n_rows, n_cols = df.shape
        rows_with_any_missing = int(df.isna().any(axis=1).sum())
        table_specs = EXPECTED_COLUMN_SPECS.get(table_name, {})

        for col in df.columns:
            series = df[col]
            observed_dtype = str(series.dtype)
            if col in table_specs:
                expected_dtype, semantic = table_specs[col]
            else:
                semantic = _semantic_fallback(col, series.dtype)
                expected_dtype = _expected_fallback(semantic, series.dtype)

            missing_count = int(series.isna().sum())
            missing_rate = round(missing_count / n_rows, 6) if n_rows > 0 else 0.0
            unique_count = int(series.nunique(dropna=True))

            schema_rows.append(
                {
                    "Table_Name": table_name,
                    "Total_Rows": n_rows,
                    "Total_Columns": n_cols,
                    "Column_Name": col,
                    "Observed_Data_Type": observed_dtype,
                    "Expected_Data_Type": expected_dtype,
                    "Semantic_Category": semantic,
                    "Duplicate_Column_Name": list(df.columns).count(col) > 1,
                    "All_Null": missing_count == n_rows,
                    "Single_Value": unique_count <= 1,
                    "Unique_Count": unique_count,
                }
            )

            default_meaning = (
                "Không có giá trị thiếu."
                if missing_count == 0
                else "Thiếu giá trị ở trường thuộc tính/mô tả; cần kiểm tra ngữ cảnh trước khi xử lý."
            )
            default_risk = (
                "Không có."
                if missing_count == 0
                else "Điền giá trị hoặc xóa dòng tùy tiện có thể làm sai lệch phân phối mẫu."
            )
            meaning, risk = MISSING_MEANING_MAP.get((table_name, col), (default_meaning, default_risk))
            notable_group = (
                "HIGH_MISSING (>50%)"
                if missing_rate > 0.5
                else ("MODERATE_MISSING (1%-50%)" if missing_rate >= 0.01 else ("LOW_MISSING (>0%-1%)" if missing_count > 0 else "NO_MISSING"))
            )
            missing_rows.append(
                {
                    "Table_Name": table_name,
                    "Column_Name": col,
                    "Total_Rows": n_rows,
                    "Missing_Count": missing_count,
                    "Missing_Rate": missing_rate,
                    "Rows_With_Any_Missing_In_Table": rows_with_any_missing,
                    "Notable_Missing_Group": notable_group,
                    "Business_Meaning": meaning,
                    "Risk_If_Mishandled": risk,
                }
            )

            if semantic == "Datetime":
                non_null = series.dropna()
                parsed = pd.to_datetime(non_null, errors="coerce")
                parse_ok = int(parsed.notna().sum())
                non_null_cnt = int(len(non_null))
                min_ts = str(parsed.min()) if parse_ok > 0 else ""
                max_ts = str(parsed.max()) if parse_ok > 0 else ""
                span_days = round((parsed.max() - parsed.min()).total_seconds() / 86400.0, 2) if parse_ok > 0 else 0.0
                datetime_rows.append(
                    {
                        "Table_Name": table_name,
                        "Column_Name": col,
                        "Non_Null_Count": non_null_cnt,
                        "Missing_Count": missing_count,
                        "Parse_Success_Count": parse_ok,
                        "Parse_Success_Rate": round(parse_ok / non_null_cnt, 6) if non_null_cnt > 0 else 1.0,
                        "Min_Timestamp": min_ts,
                        "Max_Timestamp": max_ts,
                        "Span_Days": span_days,
                    }
                )

            if semantic == "Numeric" and pd.api.types.is_numeric_dtype(series):
                vals = series.dropna().astype(float)
                if not vals.empty:
                    q1 = float(vals.quantile(0.25))
                    med = float(vals.quantile(0.50))
                    q3 = float(vals.quantile(0.75))
                    iqr = q3 - q1
                    lower_fence = q1 - 1.5 * iqr
                    upper_fence = q3 + 1.5 * iqr
                    iqr_outliers = int(((vals < lower_fence) | (vals > upper_fence)).sum())
                    outlier_rows.append(
                        {
                            "Table_Name": table_name,
                            "Column_Name": col,
                            "Non_Null_Count": int(len(vals)),
                            "Min": round(float(vals.min()), 6),
                            "P01": round(float(vals.quantile(0.01)), 6),
                            "Q1": round(q1, 6),
                            "Median": round(med, 6),
                            "Q3": round(q3, 6),
                            "P99": round(float(vals.quantile(0.99)), 6),
                            "Max": round(float(vals.max()), 6),
                            "IQR": round(iqr, 6),
                            "Lower_Fence": round(lower_fence, 6),
                            "Upper_Fence": round(upper_fence, 6),
                            "IQR_Outlier_Count": iqr_outliers,
                            "IQR_Outlier_Rate": round(iqr_outliers / len(vals), 6),
                            "Zero_Count": int((vals == 0).sum()),
                            "Negative_Count": int((vals < 0).sum()),
                        }
                    )

        # Duplicate check
        exact_dups = int(df.duplicated().sum())
        cand_key = CANDIDATE_KEYS[table_name]
        key_nulls = int(df[cand_key].isna().any(axis=1).sum())
        key_unique = int(df.dropna(subset=cand_key).drop_duplicates(subset=cand_key).shape[0])
        key_dup_rows = int(df.dropna(subset=cand_key).duplicated(subset=cand_key).sum())

        dup_type = "UNIQUE_KEY" if key_dup_rows == 0 else "CONTAINS_DUPLICATE_KEY"
        dup_note = "Khóa duy nhất hoàn toàn." if key_dup_rows == 0 else "Có bản ghi trùng khóa ứng viên; cần kiểm tra thêm ở bảng Primary Key Audit."
        if table_name == "olist_geolocation_dataset.csv":
            dup_note = (
                f"Có {exact_dups:,} dòng trùng hoàn toàn cặp (zip, lat, lng, city, state) và nhiều tọa độ trên cùng 1 ZIP prefix (quan hệ 1-N hợp lệ nhưng cần tổng hợp trước khi JOIN)."
            )
        elif table_name == "olist_order_reviews_dataset.csv" and key_dup_rows > 0:
            dup_note = "Một review_id có thể gắn với nhiều order_id (hoặc ngược lại); xem chi tiết ở review_multiplicity.csv và primary_key_audit.csv."

        duplicate_rows.append(
            {
                "Table_Name": table_name,
                "Total_Rows": n_rows,
                "Exact_Duplicate_Rows": exact_dups,
                "Candidate_Key": " + ".join(cand_key),
                "Candidate_Key_Nulls": key_nulls,
                "Candidate_Key_Unique_Count": key_unique,
                "Candidate_Key_Duplicate_Rows": key_dup_rows,
                "Classification": dup_type,
                "Notes": dup_note,
            }
        )

        # Domain invalid value rules per table
        if table_name == "olist_order_items_dataset.csv":
            _append_rule(invalid_rows, table_name, "price", "price <= 0", df["price"] <= 0, n_rows, "Giá sản phẩm <= 0 không hợp lệ về thương mại")
            _append_rule(invalid_rows, table_name, "freight_value", "freight_value < 0", df["freight_value"] < 0, n_rows, "Phí vận chuyển âm")
            _append_rule(invalid_rows, table_name, "freight_value", "freight_value == 0 (free shipping candidate)", df["freight_value"] == 0, n_rows, "Phí vận chuyển bằng 0 (cần xem xét miễn phí vận chuyển, không mặc định là lỗi)")

        elif table_name == "olist_order_payments_dataset.csv":
            _append_rule(invalid_rows, table_name, "payment_value", "payment_value < 0", df["payment_value"] < 0, n_rows, "Giá trị thanh toán âm")
            _append_rule(invalid_rows, table_name, "payment_value", "payment_value == 0", df["payment_value"] == 0, n_rows, "Giá trị thanh toán bằng 0 (ví dụ voucher/không xác định)")
            _append_rule(invalid_rows, table_name, "payment_installments", "payment_installments <= 0", df["payment_installments"] <= 0, n_rows, "Số kỳ trả góp <= 0 bất thường")

        elif table_name == "olist_products_dataset.csv":
            for col in ["product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"]:
                _append_rule(invalid_rows, table_name, col, f"{col} < 0", df[col].dropna() < 0, int(df[col].notna().sum()), "Kích thước/khối lượng âm")
                _append_rule(invalid_rows, table_name, col, f"{col} == 0", df[col].dropna() == 0, int(df[col].notna().sum()), "Kích thước/khối lượng bằng 0 không hợp lý với hàng vật lý")

        elif table_name == "olist_order_reviews_dataset.csv":
            _append_rule(invalid_rows, table_name, "review_score", "review_score not in [1..5]", ~df["review_score"].isin([1, 2, 3, 4, 5]), n_rows, "Điểm đánh giá ngoài miền [1, 5]")
            c_ts = pd.to_datetime(df["review_creation_date"], errors="coerce")
            a_ts = pd.to_datetime(df["review_answer_timestamp"], errors="coerce")
            both = c_ts.notna() & a_ts.notna()
            _append_rule(invalid_rows, table_name, "review_answer_timestamp", "answer < creation", (a_ts < c_ts) & both, int(both.sum()), "Thời điểm trả lời đánh giá sớm hơn ngày tạo đánh giá")

        elif table_name == "olist_geolocation_dataset.csv":
            _append_rule(invalid_rows, table_name, "geolocation_lat", "lat outside [-90, 90]", (df["geolocation_lat"] < -90) | (df["geolocation_lat"] > 90), n_rows, "Vĩ độ ngoài phạm vi Trái Đất")
            _append_rule(invalid_rows, table_name, "geolocation_lng", "lng outside [-180, 180]", (df["geolocation_lng"] < -180) | (df["geolocation_lng"] > 180), n_rows, "Kinh độ ngoài phạm vi Trái Đất")
            outside_br = (
                (df["geolocation_lat"] < -34.0)
                | (df["geolocation_lat"] > 6.0)
                | (df["geolocation_lng"] < -74.5)
                | (df["geolocation_lng"] > -28.0)
            )
            _append_rule(invalid_rows, table_name, "geolocation_lat/lng", "outside approximate Brazil bounding box", outside_br, n_rows, "Tọa độ nằm ngoài khung địa lý Brazil ([-34, 6] lat, [-74.5, -28] lng)")

        elif table_name == "olist_orders_dataset.csv":
            p = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
            ap = pd.to_datetime(df["order_approved_at"], errors="coerce")
            ca = pd.to_datetime(df["order_delivered_carrier_date"], errors="coerce")
            cu = pd.to_datetime(df["order_delivered_customer_date"], errors="coerce")
            es = pd.to_datetime(df["order_estimated_delivery_date"], errors="coerce")

            checks = [
                ("order_approved_at < order_purchase_timestamp", ap < p, ap.notna() & p.notna()),
                ("order_delivered_carrier_date < order_approved_at (negative processing after approval)", ca < ap, ca.notna() & ap.notna()),
                ("order_delivered_carrier_date < order_purchase_timestamp (negative processing time)", ca < p, ca.notna() & p.notna()),
                ("order_delivered_customer_date < order_delivered_carrier_date (negative transit time)", cu < ca, cu.notna() & ca.notna()),
                ("order_delivered_customer_date < order_purchase_timestamp (delivered before purchase)", cu < p, cu.notna() & p.notna()),
                ("order_estimated_delivery_date < order_purchase_timestamp (invalid estimated date)", es < p, es.notna() & p.notna()),
            ]
            for label, cond, mask in checks:
                cnt = int((cond & mask).sum())
                denom = int(mask.sum())
                datetime_anomalies.append(
                    {
                        "Check": label,
                        "Comparable_Rows": denom,
                        "Anomaly_Count": cnt,
                        "Anomaly_Rate": round(cnt / denom, 6) if denom > 0 else 0.0,
                    }
                )
                _append_rule(invalid_rows, table_name, "timestamps", label, cond & mask, denom, "Mốc thời gian có thứ tự bất hợp lý")

            # Order status profile
            for status_val, grp in df.groupby("order_status", dropna=False):
                cnt = int(len(grp))
                order_status_rows.append(
                    {
                        "order_status": str(status_val),
                        "Order_Count": cnt,
                        "Order_Rate": round(cnt / n_rows, 6),
                        "Missing_Approved": int(grp["order_approved_at"].isna().sum()),
                        "Missing_Delivered_Carrier": int(grp["order_delivered_carrier_date"].isna().sum()),
                        "Missing_Delivered_Customer": int(grp["order_delivered_customer_date"].isna().sum()),
                        "Has_Estimated_Date": int(grp["order_estimated_delivery_date"].notna().sum()),
                    }
                )

        del df
        gc.collect()

    pd.DataFrame(schema_rows).to_csv(audit_dir / "schema_profile.csv", index=False, encoding="utf-8")
    pd.DataFrame(missing_rows).to_csv(audit_dir / "missing_values.csv", index=False, encoding="utf-8")
    pd.DataFrame(duplicate_rows).to_csv(audit_dir / "duplicate_profile.csv", index=False, encoding="utf-8")
    pd.DataFrame(invalid_rows).to_csv(audit_dir / "invalid_values.csv", index=False, encoding="utf-8")
    pd.DataFrame(outlier_rows).to_csv(audit_dir / "statistical_outliers.csv", index=False, encoding="utf-8")
    pd.DataFrame(datetime_rows).to_csv(audit_dir / "datetime_quality.csv", index=False, encoding="utf-8")
    pd.DataFrame(order_status_rows).sort_values("Order_Count", ascending=False).to_csv(
        audit_dir / "order_status_profile.csv", index=False, encoding="utf-8"
    )

    return {
        "schema_rows": len(schema_rows),
        "missing_rows": missing_rows,
        "duplicate_rows": duplicate_rows,
        "invalid_rows": invalid_rows,
        "outlier_rows": outlier_rows,
        "datetime_rows": datetime_rows,
        "datetime_anomalies": datetime_anomalies,
        "order_status_rows": order_status_rows,
    }


def _append_rule(
    target_list: list[dict[str, Any]],
    table_name: str,
    column_name: str,
    rule_name: str,
    mask: pd.Series,
    denom: int,
    notes: str,
) -> None:
    count = int(mask.fillna(False).sum())
    target_list.append(
        {
            "Table_Name": table_name,
            "Column_Name": column_name,
            "Rule_Name": rule_name,
            "Comparable_Rows": denom,
            "Invalid_Or_Flagged_Count": count,
            "Rate": round(count / denom, 6) if denom > 0 else 0.0,
            "Notes": notes,
        }
    )
