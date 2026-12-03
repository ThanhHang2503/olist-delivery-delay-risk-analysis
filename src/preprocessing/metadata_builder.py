"""Metadata generation (Data Dictionary, Contract, Schema, Lineage, Leakage Registry, BQ v2, Interim Manifest)."""

from __future__ import annotations

import json
import logging
from typing import Any

import pandas as pd
import yaml

from src.data_ingestion.inventory import compute_sha256
from src.utils.paths import get_project_root, resolve_project_path

LOGGER = logging.getLogger(__name__)


def _classify_column_metadata(col: str, dtype_str: str) -> dict[str, Any]:
    """Return deterministic lineage, unit, availability, and leakage classification for any clean_orders column."""
    # Default template
    src_table = "olist_orders_dataset.csv"
    src_cols = col
    transform = "Direct normalized copy"
    agg = "None (1:1 order level)"
    miss_rule = "Preserve NaN/NaT"
    unit = "Flag/Category"
    avail = "UNKNOWN"
    biz_ok = True
    early_ok: str | bool = "VERIFY_IN_TASK_04"
    leak = "LOW_OR_UNKNOWN"
    tgt_rel = False
    reason = "Cần kiểm tra thời điểm cắt dự báo tại TASK 04."

    if col == "order_id":
        unit, avail, early_ok, leak, reason = "ID", "AVAILABLE_AT_PURCHASE", False, "IDENTIFIER", "Định danh đơn hàng, không dùng làm feature số."
    elif col in {"customer_id", "customer_unique_id"}:
        src_table = "olist_customers_dataset.csv"
        unit, avail, early_ok, leak, reason = "ID", "AVAILABLE_AT_PURCHASE", False, "IDENTIFIER", "Định danh khách hàng; thống kê lịch sử chỉ dùng quá khứ ở TASK 04."
    elif col in {"order_status", "order_status_raw", "is_delivered", "is_canceled"}:
        transform = "Normalized from order_status"
        src_cols = "order_status"
        unit, avail, early_ok, leak, reason = "Category/Bool", "AVAILABLE_AFTER_DELIVERY", False, "CRITICAL", "Trạng thái cuối phản ánh kết quả giao/hủy hậu nghiệm (W07)."
    elif col == "order_purchase_timestamp" or col.startswith("purchase_") or col in {"is_stable_analysis_period", "boundary_period_flag", "low_sample_period_flag"}:
        src_cols = "order_purchase_timestamp"
        transform = "Parsed datetime / calendar extraction"
        unit = "Timestamp/Calendar"
        avail = "AVAILABLE_AT_PURCHASE"
        early_ok = True if col not in {"order_purchase_timestamp", "purchase_year_month"} else "TIME_INDEX"
        leak = "NONE"
        reason = "Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard."
    elif col == "order_estimated_delivery_date" or col == "estimated_delivery_window_days":
        src_cols = "order_purchase_timestamp, order_estimated_delivery_date"
        transform = "Estimated date / calendar window"
        unit = "Timestamp/Days"
        avail, early_ok, leak, reason = "AVAILABLE_AT_PURCHASE", True, "NONE", "Ngày giao dự kiến được hiển thị cho khách lúc đặt đơn."
    elif col in {"order_approved_at", "approval_time_hours", "approval_before_purchase", "invalid_approval_duration"}:
        src_cols = "order_purchase_timestamp, order_approved_at"
        transform = "Approval timestamp / duration"
        unit = "Timestamp/Hours/Bool"
        avail, early_ok, leak, reason = "AVAILABLE_AFTER_APPROVAL", "CONDITIONAL_ON_CUTOFF", "MEDIUM", "Chỉ hợp lệ nếu cutoff đặt sau bước duyệt thanh toán."
    elif col in {"order_delivered_carrier_date", "processing_time_hours", "carrier_before_approval", "carrier_before_purchase", "invalid_processing_duration", "eligible_for_processing_kpi"}:
        src_cols = "order_purchase_timestamp, order_approved_at, order_delivered_carrier_date"
        transform = "Carrier handoff timestamp / processing duration"
        unit = "Timestamp/Hours/Bool"
        avail, early_ok, leak, reason = "AVAILABLE_AFTER_HANDOFF", False, "HIGH", "Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07)."
    elif col in {
        "order_delivered_customer_date", "delivery_delay_days", "is_late", "late_days", "early_days",
        "has_actual_delivery_date", "has_estimated_delivery_date", "has_delivery_date_pair",
        "delivery_before_carrier", "delivery_before_purchase", "estimated_before_purchase",
        "transit_time_hours", "total_delivery_time_hours", "invalid_transit_duration",
        "invalid_total_delivery_duration", "eligible_for_delivery_kpi", "eligible_for_transit_kpi",
        "eligible_for_post_delivery_review_analysis",
    }:
        src_cols = "order_delivered_customer_date, order_estimated_delivery_date, order_delivered_carrier_date, order_status"
        transform = "Calendar-day delay / post-delivery duration / KPI flag"
        unit = "Timestamp/Days/Hours/Bool"
        avail, early_ok, leak, reason = "AVAILABLE_AFTER_DELIVERY", False, "CRITICAL", "Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07)."
    elif col.startswith("customer_"):
        src_table = "olist_customers_dataset.csv + geolocation_by_zip"
        transform = "ZIP 5-char padding + median geo lookup"
        unit = "Geo/Category/Bool"
        avail, early_ok, leak, reason = "AVAILABLE_AT_PURCHASE", True, "NONE", "Địa chỉ khách hàng có sẵn khi đặt đơn."
    elif any(k in col for k in ["review", "has_review"]):
        src_table = "olist_order_reviews_dataset.csv"
        transform = "Latest review selection (DECISION 01) + conflict flags"
        unit = "Score/Timestamp/Count/Bool"
        avail, early_ok, leak, tgt_rel, reason = "AVAILABLE_AFTER_REVIEW", False, "CRITICAL_TARGET_LEAKAGE", True, "Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07)."
    elif any(k in col for k in ["payment", "has_voucher", "zero_installment"]):
        src_table = "olist_order_payments_dataset.csv"
        transform = "Order-level payment aggregation"
        unit = "BRL/Count/Category/Bool"
        avail, early_ok, leak, reason = "UNKNOWN", "VERIFY_IN_TASK_04", "LOW_CONDITIONAL", "Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không."
    elif "shipping_limit" in col:
        src_table = "olist_order_items_dataset.csv"
        transform = "Min/Max shipping_limit_date & anomaly flag"
        unit = "Timestamp/Bool"
        avail, early_ok, leak, reason = "UNKNOWN", "VERIFY_IN_TASK_04", "LOW_CONDITIONAL", "Cần kiểm chứng ở TASK 04 thời điểm thiết lập shipping_limit_date."
    elif any(k in col for k in ["item", "price", "freight", "seller", "category", "product", "weight", "volume", "distance", "has_items"]):
        src_table = "order_items_enriched + products_enriched + sellers_enriched"
        transform = "Order-level aggregation & representative item (DECISION 02)"
        if "price" in col or "freight" in col or "amount" in col:
            unit = "BRL"
        elif "weight" in col:
            unit = "gram"
        elif "volume" in col:
            unit = "cm3"
        elif "distance" in col:
            unit = "km (estimated Haversine)"
        elif "id" in col:
            unit = "ID"
        else:
            unit = "Count/Category/Bool"
        if "id" in col:
            avail, early_ok, leak, reason = "AVAILABLE_AT_PURCHASE", False, "IDENTIFIER", "Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID."
        elif "distance" in col or "seller" in col or "category" in col or "weight" in col or "volume" in col:
            avail, early_ok, leak, reason = "STATIC_REFERENCE", "VERIFY_IN_TASK_04", "LOW", "Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn."
        else:
            avail, early_ok, leak, reason = "UNKNOWN", "VERIFY_IN_TASK_04", "LOW", "Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04."

    return {
        "Source_Table": src_table,
        "Source_Columns": src_cols,
        "Transformation": transform,
        "Aggregation_Method": agg if "aggregated" not in src_table and "selection" not in transform else "GroupBy / Deterministic Selection",
        "Missing_Rule": miss_rule,
        "Unit": unit,
        "Data_Type": dtype_str,
        "Business_Analysis_Allowed": biz_ok,
        "Earliest_Availability": avail,
        "Early_Prediction_Allowed": early_ok,
        "Leakage_Risk": leak,
        "Target_Related": tgt_rel,
        "Reason": reason,
        "Assigned_Task": "TASK_03; TASK_04" if not tgt_rel else "TASK_04 (Target Only)",
    }


def build_all_task02_metadata(df: pd.DataFrame, cfg: dict[str, Any]) -> dict[str, Any]:
    """Generate integrated data dictionary, contract, schema, lineage, leakage registry, BQ v2, and interim manifest."""
    metadata_dir = resolve_project_path(cfg["paths"]["metadata_dir"])
    interim_dir = resolve_project_path(cfg["paths"]["interim_dir"])
    out_tables_dir = resolve_project_path(cfg["paths"]["integration_tables_dir"])
    project_root = get_project_root()

    metadata_dir.mkdir(parents=True, exist_ok=True)
    out_tables_dir.mkdir(parents=True, exist_ok=True)

    dict_rows = []
    lineage_rows = []
    registry_rows = []
    schema_cols = []

    for col in df.columns:
        s = df[col]
        dtype_str = str(s.dtype)
        miss = int(s.isna().sum())
        miss_rate = round(miss / len(df), 6)
        uniq = int(s.nunique(dropna=True))
        meta = _classify_column_metadata(col, dtype_str)

        dict_rows.append(
            {
                "Column_Name": col,
                "Data_Type": dtype_str,
                "Nullable": miss > 0,
                "Missing_Count": miss,
                "Missing_Rate": miss_rate,
                "Unique_Count": uniq,
                "Unit": meta["Unit"],
                "Source_Table": meta["Source_Table"],
                "Earliest_Availability": meta["Earliest_Availability"],
                "Leakage_Risk": meta["Leakage_Risk"],
                "Description": meta["Reason"],
            }
        )
        lineage_rows.append(
            {
                "Output_Column": col,
                "Source_Table": meta["Source_Table"],
                "Source_Columns": meta["Source_Columns"],
                "Transformation_Rule": meta["Transformation"],
                "Aggregation_Method": meta["Aggregation_Method"],
                "Missing_Rule": meta["Missing_Rule"],
                "Unit": meta["Unit"],
                "Earliest_Availability": meta["Earliest_Availability"],
            }
        )
        registry_rows.append(
            {
                "Column_Name": col,
                "Source_Table": meta["Source_Table"],
                "Source_Columns": meta["Source_Columns"],
                "Transformation": meta["Transformation"],
                "Data_Type": meta["Data_Type"],
                "Business_Analysis_Allowed": meta["Business_Analysis_Allowed"],
                "Earliest_Availability": meta["Earliest_Availability"],
                "Early_Prediction_Allowed": meta["Early_Prediction_Allowed"],
                "Leakage_Risk": meta["Leakage_Risk"],
                "Target_Related": meta["Target_Related"],
                "Reason": meta["Reason"],
                "Assigned_Task": meta["Assigned_Task"],
            }
        )
        schema_cols.append(
            {
                "name": col,
                "dtype": dtype_str,
                "nullable": miss > 0,
                "missing_count": miss,
                "unique_count": uniq,
            }
        )

    pd.DataFrame(dict_rows).to_csv(metadata_dir / "integrated_data_dictionary.csv", index=False, encoding="utf-8")
    pd.DataFrame(lineage_rows).to_csv(metadata_dir / "integrated_data_lineage.csv", index=False, encoding="utf-8")
    pd.DataFrame(registry_rows).to_csv(metadata_dir / "feature_availability_registry.csv", index=False, encoding="utf-8")
    pd.DataFrame(registry_rows).to_csv(out_tables_dir / "leakage_risk_registry.csv", index=False, encoding="utf-8")

    # Markdown Data Dictionary
    md_lines = [
        "# INTEGRATED DATA DICTIONARY — `clean_orders` (CAP ORDER_ID)",
        "",
        f"- Số dòng: **{len(df):,}** (`order_id` duy nhất 100%)",
        f"- Số cột: **{len(df.columns)}**",
        "",
        "| # | Column_Name | Data_Type | Missing (%) | Unit | Availability | Leakage_Risk | Description |",
        "|---:|---|---|---:|---|---|---|---|",
    ]
    for idx, r in enumerate(dict_rows, start=1):
        md_lines.append(
            f"| {idx} | `{r['Column_Name']}` | `{r['Data_Type']}` | "
            f"{r['Missing_Count']:,} ({r['Missing_Rate']*100:.2f}%) | {r['Unit']} | "
            f"`{r['Earliest_Availability']}` | `{r['Leakage_Risk']}` | {r['Description']} |"
        )
    (metadata_dir / "integrated_data_dictionary.md").write_text("\n".join(md_lines), encoding="utf-8")

    # JSON Schema
    schema_obj = {
        "dataset_name": "clean_orders",
        "grain": "order_id",
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "columns": schema_cols,
    }
    (metadata_dir / "integrated_dataset_schema.json").write_text(
        json.dumps(schema_obj, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # YAML Data Contract
    contract = {
        "dataset_name": "clean_orders",
        "version": "1.0",
        "grain": "order_id",
        "primary_key": ["order_id"],
        "expected_row_count": int(cfg["integration"]["baseline_order_count"]),
        "required_columns": ["order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_estimated_delivery_date"],
        "optional_or_nullable_columns": [r["Column_Name"] for r in dict_rows if r["Nullable"]],
        "expected_data_types": {r["Column_Name"]: r["Data_Type"] for r in dict_rows},
        "allowed_values": {
            "order_status": sorted(df["order_status"].dropna().unique().tolist()),
            "is_late": [0, 1, None],
            "review_score": [1, 2, 3, 4, 5, None],
        },
        "data_quality_rules": [
            "order_id must be non-null and 100% unique (no row multiplication)",
            "is_late must remain missing (NA) when delivery date pair is incomplete (W03)",
            "Negative durations must be flagged and set to null in valid analysis duration columns (W02)",
            "Review columns and post-delivery flags must never be used in early-prediction feature sets (W07)",
        ],
        "foreign_key_relationships": [
            "order_items_enriched.order_id -> clean_orders.order_id",
            "order_seller_bridge.order_id -> clean_orders.order_id",
            "order_category_bridge.order_id -> clean_orders.order_id",
            "customers_enriched.customer_zip_code_prefix -> geolocation_by_zip.zip_code_prefix",
            "sellers_enriched.seller_zip_code_prefix -> geolocation_by_zip.zip_code_prefix",
        ],
        "row_count_rule": "len(clean_orders) == len(olist_orders_dataset) == 99441",
        "missing_rule": "Preserve domain-meaningful NaN/NaT; do not impute medians/zeros globally",
        "invalid_value_rule": "Flag anomalies without silently deleting orders",
        "leakage_control_reference": "data/metadata/feature_availability_registry.csv",
    }
    with (metadata_dir / "integrated_data_contract.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(contract, handle, allow_unicode=True, sort_keys=False)

    # Business Question Coverage v2 (28 questions Q01-Q28)
    _write_business_question_coverage_v2(metadata_dir)

    # Interim Data Manifest
    manifest_rows = []
    for p in sorted(interim_dir.glob("*")):
        if not p.is_file():
            continue
        if p.suffix == ".parquet":
            tmp = pd.read_parquet(p)
            r_cnt, c_cnt = tmp.shape
        elif p.suffix == ".csv":
            tmp = pd.read_csv(p, low_memory=False)
            r_cnt, c_cnt = tmp.shape
        else:
            continue
        manifest_rows.append(
            {
                "File_Name": p.name,
                "Relative_Path": p.relative_to(project_root).as_posix(),
                "Format": p.suffix.lstrip("."),
                "Size_Bytes": p.stat().st_size,
                "Size_MB": round(p.stat().st_size / 1_000_000, 4),
                "Row_Count": r_cnt,
                "Column_Count": c_cnt,
                "SHA256": compute_sha256(p),
                "Status": "VALID",
            }
        )
    pd.DataFrame(manifest_rows).to_csv(metadata_dir / "interim_data_manifest.csv", index=False, encoding="utf-8")

    return {
        "dictionary_cols": len(dict_rows),
        "lineage_cols": len(lineage_rows),
        "registry_cols": len(registry_rows),
        "interim_files": len(manifest_rows),
    }


def _write_business_question_coverage_v2(metadata_dir: Any) -> None:
    """Map all 28 specification business questions (Q01-Q28) against TASK 01 BQs and integrated tables."""
    bq_rows = [
        # Q01-Q06: Time
        ("Q01", "Tháng nào có tỷ lệ giao trễ cao nhất và thấp nhất?", "BQ-T1", "clean_orders", "purchase_year_month, is_late, eligible_for_delivery_kpi, low_sample_period_flag", "HIGH", "INTEGRATED", "FEASIBLE", "Tổng hợp tỷ lệ trễ theo tháng trên tập eligible_for_delivery_kpi (mặc định 2017-01..2018-08 và tùy chọn toàn bộ)", "Tháng biên ít mẫu cần tách ghi chú riêng", "TASK_03; TASK_10; TASK_11"),
        ("Q02", "Tại sao tỷ lệ giao trễ giữa hai tháng lại thay đổi (phân rã đóng góp)?", "BQ-T2", "clean_orders, order_items_enriched", "purchase_year_month, is_late, customer_state_clean, primary_category_english, processing_time_hours, transit_time_hours", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Period-over-Period & Contribution Analysis (rate vs mix effect) trên yếu tố quan sát được", "Không chứng minh được nguyên nhân ngoại sinh (thời tiết, đình công, khuyến mãi) vì thiếu dữ liệu ngoài sàn", "TASK_03; TASK_10; TASK_11"),
        ("Q03", "Sản lượng đơn hàng biến động theo tháng/tuần/ngày/giờ như thế nào?", "BQ-T3", "clean_orders", "order_purchase_timestamp, purchase_year_month, purchase_day_of_week, purchase_hour", "FULL", "INTEGRATED", "FEASIBLE", "Phân tích chuỗi thời gian sản lượng đơn và tỷ trọng trạng thái", "Các tháng biên có độ phủ lịch không đầy đủ", "TASK_03; TASK_10; TASK_11"),
        ("Q04", "Thời gian xử lý nội bộ và thời gian vận chuyển thay đổi ra sao theo thời gian?", "BQ-T4", "clean_orders", "processing_time_hours, transit_time_hours, eligible_for_processing_kpi, eligible_for_transit_kpi", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Theo dõi median/IQR/P90 theo tháng sau khi loại thời lượng âm", "166 đơn processing âm và 23 đơn transit âm bị loại khỏi phân tích thời lượng hợp lệ (W02)", "TASK_03; TASK_10; TASK_11"),
        ("Q05", "Có xuất hiện điểm bất thường hay mùa vụ theo thời gian không?", "BQ-T5", "clean_orders, monthly_data_coverage", "purchase_year_month, is_late, total_orders, boundary_period_flag", "HIGH", "INTEGRATED", "FEASIBLE", "So sánh độ lệch theo chu kỳ tháng/quý với ngưỡng cỡ mẫu tối thiểu", "Chuỗi dữ liệu chỉ kéo dài ~20 tháng ổn định nên kết luận mùa vụ lặp lại theo năm còn hạn chế", "TASK_03; TASK_10"),
        ("Q06", "Chênh lệch giữa thời gian giao dự kiến (promised window) và thực tế thay đổi thế nào qua thời gian?", "NEW (W05)", "clean_orders", "estimated_delivery_window_days, total_delivery_time_hours, delivery_delay_days", "HIGH", "INTEGRATED", "FEASIBLE", "So sánh cửa sổ cam kết vs thời gian giao thực tế theo tháng", "Chỉ tính trên đơn có đủ cặp ngày giao", "TASK_03; TASK_10"),

        # Q07-Q11: Geography
        ("Q07", "Bang/thành phố khách hàng nào có tỷ lệ giao trễ cao nhất?", "BQ-G1", "clean_orders", "customer_state_clean, customer_city_clean, is_late, eligible_for_delivery_kpi", "HIGH", "INTEGRATED", "FEASIBLE", "Segment Analysis theo bang/thành phố kèm cỡ mẫu và tỷ lệ đóng góp", "Bang ít đơn hàng có phương sai lớn", "TASK_03; TASK_10; TASK_11"),
        ("Q08", "Tuyến vận chuyển bang-bang (seller_state -> customer_state) nào có rủi ro trễ cao?", "BQ-G2", "clean_orders, order_seller_bridge", "primary_seller_state, customer_state_clean, seller_state_clean, is_late", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Phân tích cả tuyến đại diện và tuyến tham gia qua order_seller_bridge", "1,278 đơn đa người bán có thể đi qua nhiều tuyến", "TASK_03; TASK_10; TASK_11"),
        ("Q09", "Khoảng cách địa lý ước tính có liên hệ gì với độ trễ giao hàng?", "BQ-G3", "clean_orders, order_items_enriched", "mean_seller_customer_distance_km, primary_seller_distance_km, delivery_delay_days, is_late", "MEDIUM-HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Kiểm định tương quan và phân nhóm khoảng cách trên các đơn có tọa độ hợp lệ", "Khoảng cách Haversine chỉ là đường chim bay ước lượng theo ZIP median; thiếu tọa độ ở một số ZIP không khớp", "TASK_03; TASK_10"),
        ("Q10", "Cơ cấu đơn hàng theo khu vực đóng góp thế nào vào biến động tỷ lệ trễ chung?", "BQ-G4", "clean_orders", "customer_state_clean, purchase_year_month, is_late", "HIGH", "INTEGRATED", "FEASIBLE", "Contribution Analysis theo bang và tháng", "Phản ánh đóng góp thống kê, không suy diễn nhân quả", "TASK_03; TASK_10; TASK_11"),
        ("Q11", "Giao hàng nội bang vs liên bang khác nhau thế nào về thời gian vận chuyển và độ trễ?", "NEW (W05)", "clean_orders, order_items_enriched", "is_same_state, transit_time_hours, delivery_delay_days, is_late", "HIGH", "INTEGRATED", "FEASIBLE", "So sánh phân phối hai nhóm nội bang vs liên bang", "Đơn đa seller cần kiểm tra trên order_items_enriched", "TASK_03; TASK_10"),

        # Q12-Q16: Product & Shipping
        ("Q12", "Nhóm ngành hàng (category) nào có tỷ lệ giao trễ cao hoặc đóng góp nhiều vào biến động?", "BQ-P1", "clean_orders, order_category_bridge", "primary_category_english, product_category_clean_en, is_late", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Phân tích theo danh mục đại diện và theo nhóm tham gia qua bridge table", "610 sản phẩm thuộc nhóm unknown và 727 đơn đa danh mục", "TASK_03; TASK_10; TASK_11"),
        ("Q13", "Khối lượng và kích thước sản phẩm có liên hệ với độ trễ không?", "BQ-P2", "clean_orders, order_items_enriched", "total_product_weight_g, total_product_volume_cm3, has_complete_weight, has_complete_volume, is_late", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Phân tích theo phân vị khối lượng/thể tích trên tập có độ bao phủ đủ", "Có 4 sản phẩm weight=0 và không biết cách đóng gói gộp thực tế", "TASK_03; TASK_10"),
        ("Q14", "Phí vận chuyển và tỷ lệ phí vận chuyển/giá liên quan gì đến độ trễ?", "BQ-P3", "clean_orders", "total_freight, total_price, is_late, delivery_delay_days", "HIGH", "INTEGRATED", "FEASIBLE", "Phân nhóm theo phí vận chuyển và tỷ lệ freight/price", "Không có thông tin cấp độ dịch vụ vận chuyển (nhanh/tiêu chuẩn)", "TASK_03; TASK_10"),
        ("Q15", "Những người bán (seller) nào có tỷ lệ giao trễ cao?", "BQ-P4", "clean_orders, order_seller_bridge", "primary_seller_id, seller_id, is_late, n_items", "HIGH", "INTEGRATED", "CONDITIONALLY_FEASIBLE", "Xếp hạng seller qua bridge/primary kèm ngưỡng số đơn tối thiểu (n >= k)", "Seller ít đơn gây nhiễu tỷ lệ; tránh rò rỉ khi đưa vào ML", "TASK_03; TASK_04; TASK_10; TASK_11"),
        ("Q16", "Đơn hàng nhiều mặt hàng hoặc nhiều người bán có xu hướng trễ cao hơn không?", "NEW (W05)", "clean_orders", "n_items, n_distinct_sellers, is_multi_seller, is_late", "FULL", "INTEGRATED", "FEASIBLE", "So sánh tỷ lệ trễ giữa đơn 1 item/1 seller và đa item/đa seller", "Liên hệ quan sát, chịu ảnh hưởng bởi ngành hàng/khu vực", "TASK_03; TASK_10"),

        # Q17-Q21: Customer & Risk
        ("Q17", "Đơn giao trễ có tỷ lệ đánh giá thấp (review_score <= 2) cao hơn bao nhiêu so với đúng hạn?", "BQ-C1", "clean_orders", "is_late, review_score, eligible_for_post_delivery_review_analysis", "HIGH", "INTEGRATED", "FEASIBLE", "So sánh tỷ lệ review_score <= 2 và kiểm định chi-square/odds ratio", "Dùng target đại diện trải nghiệm tiêu cực thay cho hoàn trả vật lý", "TASK_03; TASK_10; TASK_11"),
        ("Q18", "Mức độ giao trễ (số ngày trễ/sớm) liên hệ thế nào với mức độ không hài lòng?", "BQ-C2", "clean_orders", "delivery_delay_days, late_days, early_days, review_score", "HIGH", "INTEGRATED", "FEASIBLE", "Phân tích đường cong tỷ lệ review_score <= 2 theo bậc số ngày trễ/sớm", "Tập phân tích giới hạn trên đơn đã giao có review", "TASK_03; TASK_10"),
        ("Q19", "Đơn bị hủy và đơn không có đánh giá có đặc điểm khác biệt gì?", "NEW (W05)", "clean_orders", "is_canceled, has_review, order_status, total_price, primary_payment_type", "FULL", "INTEGRATED", "FEASIBLE", "Phân tích hồ sơ riêng nhóm canceled (625) và missing review (768)", "Không gộp đơn hủy thành đơn hoàn trả", "TASK_03; TASK_04"),
        ("Q20", "Phương thức thanh toán và giá trị đơn hàng có liên hệ với rủi ro đánh giá thấp không?", "NEW (W05)", "clean_orders", "primary_payment_type, total_payment_value, max_payment_installments, review_score", "HIGH", "INTEGRATED", "FEASIBLE", "So sánh tỷ lệ review_score <= 2 theo nhóm phương thức thanh toán", "1 đơn thiếu bản ghi payment được tách riêng", "TASK_03; TASK_10"),
        ("Q21", "Nhóm đơn hàng nào có rủi ro cao nhất và nên được CSKH ưu tiên can thiệp?", "BQ-C3", "clean_orders + model outputs", "features + predicted_risk + SHAP + business segments", "HIGH", "PENDING_MODEL", "CONDITIONALLY_FEASIBLE", "Phân tầng rủi ro theo ngưỡng xác suất tối ưu trên Validation + SHAP", "Phụ thuộc mô hình chính ở TASK 08–10", "TASK_10; TASK_11"),

        # Q22-Q28: Model
        ("Q22", "Những đặc trưng nào hợp lệ cho mô hình dự báo sớm và đặc trưng nào gây Data Leakage?", "BQ-M1", "clean_orders, feature_availability_registry.csv", "Tất cả cột trong feature_availability_registry.csv", "FULL", "INTEGRATED", "FEASIBLE", "Chốt prediction cutoff và kiểm định leakage tự động tại TASK 04", "Một số cột PAYMENT/SHIPPING_LIMIT cần xác minh mốc thời gian chính xác ở TASK 04", "TASK_04"),
        ("Q23", "Hiệu suất của Baseline và 4 mô hình (LogReg, DT, RF, LightGBM) trên chia tập theo thời gian ra sao?", "NEW (W05)", "data/processed/", "Features + target + temporal split 70/15/15", "HIGH", "PENDING_MODEL", "FEASIBLE", "Huấn luyện và đánh giá công bằng bằng PR-AUC, Recall+, F1+, ROC-AUC, Brier", "Chưa đánh giá hiệu suất khi chưa tới TASK 06–08", "TASK_05; TASK_06; TASK_07; TASK_08"),
        ("Q24", "Mô hình có bị suy giảm hiệu suất theo thời gian hoặc Overfitting/Underfitting không?", "NEW (W05)", "artifacts/metrics/", "Train/CV/Validation/Test metrics, Learning Curve", "HIGH", "PENDING_MODEL", "CONDITIONALLY_FEASIBLE", "Kiểm định chéo time-aware CV + Learning/Validation Curves", "Độ ổn định phụ thuộc biến động dịch chuyển khái niệm (concept drift) 2017–2018", "TASK_07; TASK_08"),
        ("Q25", "Mô hình chính thường dự đoán sai (FN/FP) ở những phân khúc thời gian/khu vực/sản phẩm nào?", "BQ-M2", "clean_orders + predictions", "purchase_year_month, customer_state_clean, primary_category_english, y_true, y_pred", "HIGH", "PENDING_MODEL", "FEASIBLE", "Error Analysis theo phân khúc và chi phí sai số", "Không đánh giá được nhãn thật trên 768 đơn thiếu review", "TASK_09; TASK_11"),
        ("Q26", "Kết quả dự báo có nhạy với 96 đơn xung đột review hoặc ngưỡng quyết định (threshold) không?", "NEW (W05)", "clean_orders + predictions", "has_review_binary_conflict, has_multi_review, y_prob", "HIGH", "INTEGRATED", "FEASIBLE", "Sensitivity Analysis & Threshold Analysis + Ablation Study", "Thực hiện trên Validation trước khi khóa đánh giá Test", "TASK_08; TASK_09"),
        ("Q27", "Yếu tố nào đóng góp lớn nhất vào dự báo của mô hình (Global & Local Explainability)?", "NEW (W05)", "models/main_model/", "SHAP values + feature attributions", "HIGH", "PENDING_MODEL", "CONDITIONALLY_FEASIBLE", "SHAP global summary và local waterfall/force explanation", "SHAP phản ánh đóng góp dự báo của mô hình, không đồng nghĩa quan hệ nhân quả", "TASK_10; TASK_11"),
        ("Q28", "Có thể triển khai dự đoán đơn lẻ và hàng loạt CSV trên ứng dụng Streamlit 4 trang không?", "BQ-M3", "clean_orders + main_model + pipeline", "Valid input schema at cutoff", "HIGH", "PENDING_MODEL", "CONDITIONALLY_FEASIBLE", "Trang 04 Streamlit kiểm tra schema, chạy pipeline và xuất CSV rủi ro", "Người dùng CSV phải cung cấp đủ cột hợp lệ tại thời điểm dự đoán", "TASK_11; TASK_12"),
    ]

    df_bq = pd.DataFrame(
        bq_rows,
        columns=[
            "Question_ID",
            "Original_Business_Question",
            "Previous_BQ_ID",
            "Required_Table",
            "Required_Columns",
            "Data_Availability",
            "Integration_Status",
            "Feasibility_Status",
            "Proposed_Method",
            "Limitation",
            "Assigned_Task",
        ],
    )
    df_bq.to_csv(metadata_dir / "business_question_coverage_v2.csv", index=False, encoding="utf-8")
