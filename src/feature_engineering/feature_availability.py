"""126-column Feature Availability Audit (W20), Prediction Cutoff Contract, Whitelist & Blacklist."""

from __future__ import annotations

from typing import Any

import pandas as pd
import yaml

from src.utils.paths import resolve_project_path


# Explicit classification for all 126 columns of clean_orders.parquet
ALLOWED_T1_EXACT = {
    "order_purchase_timestamp": ("AVAILABLE_AT_PURCHASE", "NONE", "Trục thời gian đặt hàng T0; giữ làm metadata chia tập, không đưa trực tiếp datetime thô vào model"),
    "order_approved_at": ("AVAILABLE_AT_T1", "NONE", "Mốc cắt dự đoán T1; dùng tính approval_time_hours & remaining_promised_time, không đưa timestamp thô vào X"),
    "order_estimated_delivery_date": ("AVAILABLE_AT_PURCHASE", "NONE", "Ngày giao dự kiến công bố lúc đặt hàng; dùng tính remaining_promised_delivery_time_at_t1_days"),
    "estimated_delivery_window_days": ("AVAILABLE_AT_PURCHASE", "NONE", "Cửa sổ hứa giao (estimated - purchase) hiển thị lúc đặt hàng"),
    "approval_time_hours": ("AVAILABLE_AT_T1", "NONE", "Thời lượng xác nhận đơn = T1 - T0, hoàn toàn xác định tại T1"),
    "purchase_month": ("AVAILABLE_AT_PURCHASE", "LOW", "Tháng đặt hàng (biểu diễn mùa vụ; kiểm tra drift ở TASK 05)"),
    "purchase_day_of_week": ("AVAILABLE_AT_PURCHASE", "NONE", "Thứ trong tuần lúc đặt hàng"),
    "purchase_hour": ("AVAILABLE_AT_PURCHASE", "NONE", "Giờ đặt hàng"),
}

# Columns available at T1 under documented snapshot assumption (no post-T1 mutation timestamp in Olist)
ALLOWED_WITH_CONDITIONS_COLS = {
    "customer_state_clean": "Bang khách hàng chuẩn hóa; giả định địa chỉ giao cố định từ lúc đặt hàng (snapshot)",
    "customer_has_valid_geo": "Cờ tọa độ ZIP hợp lệ ở bảng tra geolocation tĩnh",
    "customer_geo_high_dispersion": "Cờ ZIP phân tán cao (>0.5 độ); dùng kiểm soát độ nhạy tọa độ",
    "n_items": "Số mặt hàng trong đơn (snapshot giỏ hàng, giả định không đổi sau T1)",
    "n_distinct_products": "Số sản phẩm khác nhau (snapshot giỏ hàng)",
    "n_distinct_sellers": "Số seller khác nhau trong đơn (snapshot giỏ hàng)",
    "n_distinct_categories": "Số danh mục xác định khác nhau (snapshot)",
    "is_multi_seller": "Cờ đơn đa người bán (snapshot giỏ hàng)",
    "is_multi_category": "Cờ đơn đa danh mục (snapshot giỏ hàng)",
    "total_price": "Tổng giá sản phẩm (snapshot giỏ hàng)",
    "total_freight": "Tổng phí vận chuyển (snapshot giỏ hàng)",
    "mean_item_price": "Giá trung bình/item (snapshot)",
    "min_item_price": "Giá item thấp nhất (snapshot)",
    "max_item_price": "Giá item cao nhất (snapshot)",
    "total_product_weight_g": "Tổng khối lượng quan sát (kết hợp weight_coverage_rate & missing_weight_flag)",
    "max_product_weight_g": "Khối lượng item lớn nhất (snapshot danh mục sản phẩm)",
    "total_product_volume_cm3": "Tổng thể tích quan sát (kết hợp volume_coverage_rate & missing_volume_flag)",
    "max_product_volume_cm3": "Thể tích item lớn nhất (snapshot danh mục sản phẩm)",
    "valid_weight_item_count": "Số item có trọng lượng hợp lệ (snapshot sản phẩm)",
    "missing_weight_item_count": "Số item thiếu trọng lượng (snapshot sản phẩm)",
    "zero_weight_item_count": "Số item trọng lượng = 0 (snapshot sản phẩm)",
    "valid_volume_item_count": "Số item có kích thước hợp lệ (snapshot sản phẩm)",
    "missing_volume_item_count": "Số item thiếu kích thước (snapshot sản phẩm)",
    "min_seller_customer_distance_km": "Khoảng cách Haversine tối thiểu (ZIP centroid proxy)",
    "max_seller_customer_distance_km": "Khoảng cách Haversine tối đa (ZIP centroid proxy)",
    "mean_seller_customer_distance_km": "Khoảng cách Haversine trung bình theo item (ZIP centroid proxy)",
    "valid_distance_item_count": "Số item tính được khoảng cách ZIP",
    "missing_distance_item_count": "Số item thiếu tọa độ ZIP",
    "mean_unique_seller_distance_km": "Khoảng cách Haversine trung bình theo seller duy nhất",
    "weight_coverage_rate": "Tỷ lệ item có khối lượng hợp lệ trong đơn",
    "volume_coverage_rate": "Tỷ lệ item có thể tích hợp lệ trong đơn",
    "has_complete_weight": "Cờ đủ 100% khối lượng các item",
    "has_complete_volume": "Cờ đủ 100% thể tích các item",
    "primary_category_english": "Danh mục tiếng Anh của item đại diện (snapshot danh mục)",
    "primary_seller_state": "Bang của seller đại diện (snapshot seller)",
    "primary_seller_distance_km": "Khoảng cách Haversine seller đại diện -> khách (ZIP centroid proxy)",
    "primary_item_price": "Giá item đại diện (snapshot)",
    "total_payment_value": "Tổng thanh toán ghi nhận; giả định giao dịch đã chốt khi duyệt thanh toán T1",
    "payment_count": "Số bút toán thanh toán (snapshot tại T1)",
    "n_distinct_payment_types": "Số loại hình thanh toán (snapshot tại T1)",
    "max_payment_installments": "Số kỳ trả góp tối đa (snapshot tại T1)",
    "has_voucher": "Cờ có dùng voucher (snapshot tại T1)",
    "is_multi_payment_type": "Cờ dùng nhiều hình thức thanh toán (snapshot tại T1)",
    "primary_payment_type": "Phương thức thanh toán giá trị cao nhất (snapshot tại T1)",
}

IDENTIFIERS = {
    "order_id", "customer_id", "customer_unique_id", "primary_order_item_id",
    "primary_product_id", "primary_seller_id", "selected_review_id",
}

TARGET_LEAKAGE_COLS = {
    "review_count", "has_multi_review", "has_review_score_conflict",
    "has_review_binary_conflict", "review_time_tie_or_missing_flag",
    "selected_review_score", "selected_review_creation_date",
    "selected_review_answer_timestamp", "has_review_comment", "review_score", "has_review",
}

POST_EVENT_COLS = {
    "order_status", "order_status_raw", "is_delivered", "is_canceled",
    "order_delivered_carrier_date", "order_delivered_customer_date",
    "has_actual_delivery_date", "has_delivery_date_pair", "delivery_delay_days",
    "is_late", "late_days", "early_days", "carrier_before_approval",
    "carrier_before_purchase", "delivery_before_carrier", "delivery_before_purchase",
    "invalid_processing_duration", "invalid_transit_duration", "invalid_total_delivery_duration",
    "processing_time_hours", "transit_time_hours", "total_delivery_time_hours",
    "eligible_for_delivery_kpi", "eligible_for_processing_kpi", "eligible_for_transit_kpi",
    "eligible_for_post_delivery_review_analysis",
}

REQUIRES_VERIFICATION_COLS = {
    "min_shipping_limit_date": "116 đơn có min_shipping_limit_date < order_approved_at; không đủ chứng cứ thời điểm thiết lập tại T1",
    "max_shipping_limit_date": "Không đủ chứng cứ thời điểm thiết lập so với T1",
    "shipping_limit_anomaly": "Cờ phát sinh từ shipping_limit_date chưa xác minh tại T1",
    "payment_vs_order_value_diff": "Chênh lệch tổng thanh toán vs item; cần kiểm tra ngoại lệ hủy/điều chỉnh sau duyệt",
    "order_items_total_amount": "Trùng tổng giá + freight; dư thừa cấu trúc",
    "zero_payment_value_count": "Hiếm (9 đơn) & nhạy cảm với trạng thái giao dịch",
    "zero_installment_count": "Hiếm & phụ thuộc lỗi log trả góp",
}

BUSINESS_ANALYSIS_ONLY_COLS = {
    "purchase_year": "Không đưa năm tuyệt đối làm feature để tránh model ghi nhớ năm trên temporal split",
    "purchase_year_month": "Chỉ dùng cho EDA/Temporal Split/Dashboard",
    "purchase_quarter": "Chỉ dùng tổng hợp theo quý (EDA/Dashboard)",
    "is_stable_analysis_period": "Cờ cửa sổ Dashboard mặc định (2017-01..2018-08) — không dùng lọc mô hình",
    "boundary_period_flag": "Cờ tháng biên EDA",
    "low_sample_period_flag": "Cờ tháng ít mẫu DEC-012",
    "customer_zip_code_prefix": "High-cardinality ZIP; giữ cho phân tích/hậu cần, tránh overfit ở baseline",
    "customer_city": "Chuỗi gốc chưa chuẩn hóa; dùng customer_city_clean cho Dashboard",
    "customer_state": "Chuỗi gốc; dùng customer_state_clean",
    "customer_city_clean": "Cardinality >4,000; phục vụ Dashboard (DEC-013) & chỉ cân nhắc encoding cẩn thận nếu dùng",
    "primary_seller_city": "Cardinality cao; phục vụ Dashboard & phân tích địa lý",
    "customer_lat": "Tọa độ thô dễ gây spatial overfit; đã tóm tắt qua khoảng cách Haversine",
    "customer_lng": "Tọa độ thô dễ gây spatial overfit; đã tóm tắt qua khoảng cách Haversine",
    "customer_geo_quality_flag": "Trùng thông tin với customer_has_valid_geo & customer_geo_high_dispersion",
    "primary_category_original": "Tiếng Bồ Đào Nha; trùng với primary_category_english",
    "n_distinct_raw_categories": "Trùng khái niệm với n_distinct_categories",
    "is_multi_raw_category": "Trùng khái niệm với is_multi_category",
    "has_items": "Hằng số (=True) trên quần thể delivered có T1",
    "has_payment_record": "Gần hằng số (chỉ 1 đơn toàn dataset thiếu payment)",
    "has_estimated_delivery_date": "Hằng số (=True)",
    "approval_before_purchase": "Hằng số (=False) trên mọi đơn hợp lệ",
    "invalid_approval_duration": "Hằng số (=False) trên mọi đơn hợp lệ",
    "estimated_before_purchase": "Hằng số (=False) trên toàn bộ dataset",
}


def run_feature_availability_audit(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Audit all 126 columns of clean_orders, generate v2 registry, whitelist, blacklist, and prediction cutoff contract."""
    meta_dir = resolve_project_path("data/metadata")
    tbl_dir = resolve_project_path("artifacts/tables/feature_engineering")
    meta_dir.mkdir(parents=True, exist_ok=True)
    tbl_dir.mkdir(parents=True, exist_ok=True)

    v1_reg = pd.read_csv(meta_dir / "feature_availability_registry.csv").set_index("Column_Name")

    rows = []
    whitelist_rows = []
    blacklist_rows = []

    for col in df.columns:
        src_tbl = str(v1_reg.loc[col, "Source_Table"]) if col in v1_reg.index else "clean_orders"
        src_col = str(v1_reg.loc[col, "Source_Columns"]) if col in v1_reg.index else col
        b_def = str(v1_reg.loc[col, "Transformation"]) if col in v1_reg.index else col
        dtype = str(df[col].dtype)

        if col in IDENTIFIERS:
            status = "EXCLUDED_IDENTIFIER"
            avail_t1 = "YES_AS_KEY_ONLY"
            earliest = "AT_PURCHASE"
            risk = "IDENTIFIER"
            t_rel = False
            inf_avail = "KEY_ONLY"
            fset = "NONE"
            reason = "Định danh bản ghi/thực thể; chỉ dùng JOIN/GroupBy/Historical Lookup, cấm đưa trực tiếp vào feature matrix."
        elif col in TARGET_LEAKAGE_COLS:
            status = "EXCLUDED_TARGET_LEAKAGE"
            avail_t1 = "NO"
            earliest = "POST_REVIEW_T4"
            risk = "CRITICAL_TARGET_LEAKAGE"
            t_rel = True
            inf_avail = "NEVER"
            fset = "TARGET_METADATA_ONLY"
            reason = "Phát sinh cùng hoặc sau review; rò rỉ trực tiếp target_low_review."
        elif col in POST_EVENT_COLS:
            status = "EXCLUDED_POST_EVENT"
            avail_t1 = "NO"
            earliest = "POST_T1_OR_DELIVERY"
            risk = "CRITICAL_FUTURE_LEAKAGE"
            t_rel = False
            inf_avail = "NEVER"
            fset = "NONE"
            reason = "Sự kiện giao vận hoặc trạng thái cuối chỉ biết sau T1; cấm tuyệt đối."
        elif col in REQUIRES_VERIFICATION_COLS:
            status = "REQUIRES_VERIFICATION"
            avail_t1 = "UNKNOWN"
            earliest = "UNKNOWN"
            risk = "UNVERIFIED_TIMING"
            t_rel = False
            inf_avail = "UNVERIFIED"
            fset = "NONE"
            reason = REQUIRES_VERIFICATION_COLS[col]
        elif col in BUSINESS_ANALYSIS_ONLY_COLS:
            status = "BUSINESS_ANALYSIS_ONLY" if col not in {"customer_lat", "customer_lng", "primary_category_original", "n_distinct_raw_categories", "is_multi_raw_category", "order_items_total_amount"} else "EXCLUDED_REDUNDANT"
            avail_t1 = "CONDITIONAL"
            earliest = "AT_PURCHASE_OR_STATIC"
            risk = "LOW_OR_DRIFT"
            t_rel = False
            inf_avail = "EDA_OR_METADATA_ONLY"
            fset = "METADATA_ONLY" if col in {"purchase_year_month"} else "NONE"
            reason = BUSINESS_ANALYSIS_ONLY_COLS[col]
        elif col in ALLOWED_T1_EXACT:
            earliest, risk, reason = ALLOWED_T1_EXACT[col]
            if col in {"order_purchase_timestamp", "order_approved_at", "order_estimated_delivery_date"}:
                status = "BUSINESS_ANALYSIS_ONLY"
                avail_t1 = "YES_TIMESTAMP_SOURCE"
                fset = "METADATA_AND_DERIVATION_SOURCE"
                inf_avail = "USER_RAW_INPUT"
            else:
                status = "ALLOWED_AT_T1"
                avail_t1 = "YES"
                fset = "FEATURE_SET_A_AND_B"
                inf_avail = "DERIVED_AT_T1"
            t_rel = False
        elif col in ALLOWED_WITH_CONDITIONS_COLS:
            status = "ALLOWED_WITH_CONDITIONS"
            earliest = "ASSUMED_AT_OR_BEFORE_T1_SNAPSHOT"
            avail_t1 = "YES_WITH_SNAPSHOT_ASSUMPTION"
            risk = "LOW_SNAPSHOT_CAVEAT"
            t_rel = False
            inf_avail = "USER_INPUT_OR_LOOKUP"
            fset = "FEATURE_SET_A_AND_B"
            reason = ALLOWED_WITH_CONDITIONS_COLS[col]
        else:
            status = "REQUIRES_VERIFICATION"
            avail_t1 = "UNKNOWN"
            earliest = "UNKNOWN"
            risk = "UNAUDITED"
            t_rel = False
            inf_avail = "UNVERIFIED"
            fset = "NONE"
            reason = "Chưa có xác minh nguồn thời gian."

        rows.append(
            {
                "Feature_Name": col,
                "Source_Table": src_tbl,
                "Source_Columns": src_col,
                "Business_Definition": b_def,
                "Data_Type": dtype,
                "Earliest_Availability": earliest,
                "Availability_At_T1": avail_t1,
                "Evidence": f"Schema TASK 02 + T1 audit (order_approved_at)",
                "Transformation": b_def,
                "Leakage_Risk": risk,
                "Target_Related": t_rel,
                "Missing_Handling": "Keep missing/NaN for TASK 05 preprocessing",
                "Inference_Availability": inf_avail,
                "Feature_Set": fset,
                "Final_Status": status,
                "Reason": reason,
            }
        )

        if status in {"ALLOWED_AT_T1", "ALLOWED_WITH_CONDITIONS"}:
            whitelist_rows.append({"Feature_Name": col, "Source_Kind": "CLEAN_ORDERS_T1", "Status": status, "Reason": reason})
        else:
            blacklist_rows.append({"Column_Name": col, "Status": status, "Leakage_Risk": risk, "Reason": reason})

    reg_v2 = pd.DataFrame(rows)
    reg_v2.to_csv(meta_dir / "feature_availability_registry_v2.csv", index=False, encoding="utf-8")

    summary_df = reg_v2.groupby("Final_Status").size().reset_index(name="Column_Count").sort_values("Column_Count", ascending=False)
    summary_df.to_csv(tbl_dir / "feature_availability_summary.csv", index=False, encoding="utf-8")

    wl_df = pd.DataFrame(whitelist_rows)
    bl_df = pd.DataFrame(blacklist_rows)
    wl_df.to_csv(meta_dir / "feature_whitelist.csv", index=False, encoding="utf-8")
    bl_df.to_csv(meta_dir / "feature_blacklist.csv", index=False, encoding="utf-8")

    # Prediction Cutoff Contract YAML
    contract = {
        "contract_version": "1.0",
        "prediction_objective": "Estimate risk of customer submitting low review (review_score <= 2) after order delivery, based strictly on facts observable at T1.",
        "prediction_timestamp": "order_approved_at (T1)",
        "business_event": "Order confirmed / approved for seller fulfillment",
        "target_definition": {"column": "target_low_review", "positive": "review_score in [1, 2]", "negative": "review_score in [3, 4, 5]", "proxy_note": "NOT physical return"},
        "target_availability": "selected_review_answer_timestamp (strictly > T1)",
        "eligible_prediction_population": "Orders confirmed at T1 (order_approved_at >= order_purchase_timestamp) prior to carrier handoff and customer delivery",
        "training_population": "Delivered orders with valid review (1-5), valid T1, label_available_at > T1, not delivered <= T1, and not carrier-handed <= T1",
        "exclusion_rules": [
            "Non-delivered orders (no observed delivery completion outcome)",
            "Missing or invalid review_score",
            "Missing order_approved_at or T1 < T0",
            "label_available_at <= T1 (target observed before cutoff)",
            "order_delivered_customer_date <= T1 (already delivered before cutoff)",
            "order_delivered_carrier_date <= T1 (already handed to carrier before cutoff)",
        ],
        "allowed_feature_availability": ["ALLOWED_AT_T1", "ALLOWED_WITH_CONDITIONS", "HISTORICAL_ASOF_ONLY"],
        "forbidden_information": ["EXCLUDED_TARGET_LEAKAGE", "EXCLUDED_POST_EVENT", "EXCLUDED_IDENTIFIER", "GLOBAL_DATASET_AGGREGATION"],
        "historical_data_requirements": "Source_Event_Available_At < Prediction_Timestamp AND Source_Order_ID != Current_Order_ID",
        "inference_limitations": [
            "Model trained only on eventually-delivered & reviewed orders; not validated on canceled or unreviewed orders.",
            "Static Olist product/item/payment snapshots lack historical mutation logs and are assumed fixed at T1.",
            "Olist historical lookup ends in 2018 and cannot reflect live post-2018 seller operations.",
        ],
    }
    with open(meta_dir / "prediction_cutoff_contract.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(contract, f, allow_unicode=True, sort_keys=False)

    return {"registry_v2": reg_v2, "whitelist": wl_df, "blacklist": bl_df, "summary": summary_df}
