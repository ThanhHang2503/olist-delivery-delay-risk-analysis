# INTEGRATED DATA DICTIONARY — `clean_orders` (CAP ORDER_ID)

- Số dòng: **99,441** (`order_id` duy nhất 100%)
- Số cột: **126**

| # | Column_Name | Data_Type | Missing (%) | Unit | Availability | Leakage_Risk | Description |
|---:|---|---|---:|---|---|---|---|
| 1 | `order_id` | `str` | 0 (0.00%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Định danh đơn hàng, không dùng làm feature số. |
| 2 | `customer_id` | `str` | 0 (0.00%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Định danh khách hàng; thống kê lịch sử chỉ dùng quá khứ ở TASK 04. |
| 3 | `order_status` | `string` | 0 (0.00%) | Category/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Trạng thái cuối phản ánh kết quả giao/hủy hậu nghiệm (W07). |
| 4 | `order_purchase_timestamp` | `datetime64[us]` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 5 | `order_approved_at` | `datetime64[us]` | 160 (0.16%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_APPROVAL` | `MEDIUM` | Chỉ hợp lệ nếu cutoff đặt sau bước duyệt thanh toán. |
| 6 | `order_delivered_carrier_date` | `datetime64[us]` | 1,783 (1.79%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 7 | `order_delivered_customer_date` | `datetime64[us]` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 8 | `order_estimated_delivery_date` | `datetime64[us]` | 0 (0.00%) | Timestamp/Days | `AVAILABLE_AT_PURCHASE` | `NONE` | Ngày giao dự kiến được hiển thị cho khách lúc đặt đơn. |
| 9 | `order_status_raw` | `string` | 0 (0.00%) | Category/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Trạng thái cuối phản ánh kết quả giao/hủy hậu nghiệm (W07). |
| 10 | `customer_unique_id` | `str` | 0 (0.00%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Định danh khách hàng; thống kê lịch sử chỉ dùng quá khứ ở TASK 04. |
| 11 | `customer_zip_code_prefix` | `string` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 12 | `customer_city` | `str` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 13 | `customer_state` | `str` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 14 | `customer_city_clean` | `string` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 15 | `customer_state_clean` | `string` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 16 | `customer_lat` | `float64` | 279 (0.28%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 17 | `customer_lng` | `float64` | 279 (0.28%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 18 | `customer_has_valid_geo` | `bool` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 19 | `customer_geo_high_dispersion` | `bool` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 20 | `customer_geo_quality_flag` | `str` | 0 (0.00%) | Geo/Category/Bool | `AVAILABLE_AT_PURCHASE` | `NONE` | Địa chỉ khách hàng có sẵn khi đặt đơn. |
| 21 | `n_items` | `int64` | 0 (0.00%) | Count/Category/Bool | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 22 | `n_distinct_products` | `int64` | 0 (0.00%) | Count/Category/Bool | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 23 | `n_distinct_sellers` | `int64` | 0 (0.00%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 24 | `n_distinct_categories` | `int64` | 0 (0.00%) | Flag/Category | `UNKNOWN` | `LOW_OR_UNKNOWN` | Cần kiểm tra thời điểm cắt dự báo tại TASK 04. |
| 25 | `n_distinct_raw_categories` | `int64` | 0 (0.00%) | Flag/Category | `UNKNOWN` | `LOW_OR_UNKNOWN` | Cần kiểm tra thời điểm cắt dự báo tại TASK 04. |
| 26 | `total_price` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 27 | `total_freight` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 28 | `mean_item_price` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 29 | `min_item_price` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 30 | `max_item_price` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 31 | `total_product_weight_g` | `float64` | 791 (0.80%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 32 | `max_product_weight_g` | `float64` | 791 (0.80%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 33 | `total_product_volume_cm3` | `float64` | 791 (0.80%) | cm3 | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 34 | `max_product_volume_cm3` | `float64` | 791 (0.80%) | cm3 | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 35 | `valid_weight_item_count` | `int64` | 0 (0.00%) | gram | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 36 | `missing_weight_item_count` | `int64` | 0 (0.00%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 37 | `zero_weight_item_count` | `int64` | 0 (0.00%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 38 | `valid_volume_item_count` | `int64` | 0 (0.00%) | cm3 | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 39 | `missing_volume_item_count` | `int64` | 0 (0.00%) | cm3 | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 40 | `min_seller_customer_distance_km` | `float64` | 1,265 (1.27%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 41 | `max_seller_customer_distance_km` | `float64` | 1,265 (1.27%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 42 | `mean_seller_customer_distance_km` | `float64` | 1,265 (1.27%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 43 | `valid_distance_item_count` | `int64` | 0 (0.00%) | km (estimated Haversine) | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 44 | `missing_distance_item_count` | `int64` | 0 (0.00%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 45 | `min_shipping_limit_date` | `datetime64[us]` | 775 (0.78%) | Timestamp/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần kiểm chứng ở TASK 04 thời điểm thiết lập shipping_limit_date. |
| 46 | `max_shipping_limit_date` | `datetime64[us]` | 775 (0.78%) | Timestamp/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần kiểm chứng ở TASK 04 thời điểm thiết lập shipping_limit_date. |
| 47 | `mean_unique_seller_distance_km` | `float64` | 1,265 (1.27%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 48 | `weight_coverage_rate` | `float64` | 775 (0.78%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 49 | `volume_coverage_rate` | `float64` | 775 (0.78%) | cm3 | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 50 | `has_complete_weight` | `bool` | 0 (0.00%) | gram | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 51 | `has_complete_volume` | `bool` | 0 (0.00%) | cm3 | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 52 | `is_multi_seller` | `bool` | 0 (0.00%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 53 | `is_multi_category` | `bool` | 0 (0.00%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 54 | `is_multi_raw_category` | `bool` | 0 (0.00%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 55 | `primary_order_item_id` | `float64` | 775 (0.78%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 56 | `primary_product_id` | `str` | 775 (0.78%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 57 | `primary_seller_id` | `str` | 775 (0.78%) | ID | `AVAILABLE_AT_PURCHASE` | `IDENTIFIER` | Mã sản phẩm/người bán không đưa trực tiếp dạng raw ID. |
| 58 | `primary_category_original` | `string` | 2,190 (2.20%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 59 | `primary_category_english` | `string` | 775 (0.78%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 60 | `primary_seller_state` | `string` | 775 (0.78%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 61 | `primary_seller_city` | `string` | 775 (0.78%) | Count/Category/Bool | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 62 | `primary_seller_distance_km` | `float64` | 1,265 (1.27%) | km (estimated Haversine) | `STATIC_REFERENCE` | `LOW` | Thuộc tính tham chiếu sản phẩm/người bán tại thời điểm đặt đơn. |
| 63 | `primary_item_price` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 64 | `total_payment_value` | `float64` | 1 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 65 | `payment_count` | `int64` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 66 | `n_distinct_payment_types` | `int64` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 67 | `max_payment_installments` | `float64` | 1 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 68 | `has_voucher` | `bool` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 69 | `zero_payment_value_count` | `int64` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 70 | `zero_installment_count` | `int64` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 71 | `is_multi_payment_type` | `bool` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 72 | `primary_payment_type` | `string` | 1 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 73 | `review_count` | `int64` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 74 | `has_multi_review` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 75 | `has_review_score_conflict` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 76 | `has_review_binary_conflict` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 77 | `review_time_tie_or_missing_flag` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 78 | `selected_review_id` | `str` | 768 (0.77%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 79 | `selected_review_score` | `float64` | 768 (0.77%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 80 | `selected_review_creation_date` | `datetime64[us]` | 768 (0.77%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 81 | `selected_review_answer_timestamp` | `datetime64[us]` | 768 (0.77%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 82 | `has_review_comment` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 83 | `review_score` | `float64` | 768 (0.77%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 84 | `has_items` | `bool` | 0 (0.00%) | Count/Category/Bool | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 85 | `has_payment_record` | `bool` | 0 (0.00%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 86 | `has_review` | `bool` | 0 (0.00%) | Score/Timestamp/Count/Bool | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Liên quan trực tiếp đến Target (review_score <= 2); cấm dùng làm feature (W07). |
| 87 | `order_items_total_amount` | `float64` | 775 (0.78%) | BRL | `UNKNOWN` | `LOW` | Tổng hợp giá trị/số lượng mặt hàng trong đơn; xác minh tại TASK 04. |
| 88 | `payment_vs_order_value_diff` | `float64` | 776 (0.78%) | BRL/Count/Category/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần xác minh ở TASK 04 xem thanh toán có hoàn tất trước cutoff hay không. |
| 89 | `is_delivered` | `bool[pyarrow]` | 0 (0.00%) | Category/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Trạng thái cuối phản ánh kết quả giao/hủy hậu nghiệm (W07). |
| 90 | `is_canceled` | `bool[pyarrow]` | 0 (0.00%) | Category/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Trạng thái cuối phản ánh kết quả giao/hủy hậu nghiệm (W07). |
| 91 | `has_actual_delivery_date` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 92 | `has_estimated_delivery_date` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 93 | `has_delivery_date_pair` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 94 | `delivery_delay_days` | `Int64` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 95 | `is_late` | `Int64` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 96 | `late_days` | `Int64` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 97 | `early_days` | `Int64` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 98 | `approval_before_purchase` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_APPROVAL` | `MEDIUM` | Chỉ hợp lệ nếu cutoff đặt sau bước duyệt thanh toán. |
| 99 | `carrier_before_approval` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 100 | `carrier_before_purchase` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 101 | `delivery_before_carrier` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 102 | `delivery_before_purchase` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 103 | `estimated_before_purchase` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 104 | `shipping_limit_anomaly` | `bool` | 0 (0.00%) | Timestamp/Bool | `UNKNOWN` | `LOW_CONDITIONAL` | Cần kiểm chứng ở TASK 04 thời điểm thiết lập shipping_limit_date. |
| 105 | `invalid_approval_duration` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_APPROVAL` | `MEDIUM` | Chỉ hợp lệ nếu cutoff đặt sau bước duyệt thanh toán. |
| 106 | `invalid_processing_duration` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 107 | `invalid_transit_duration` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 108 | `invalid_total_delivery_duration` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 109 | `approval_time_hours` | `float64` | 160 (0.16%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_APPROVAL` | `MEDIUM` | Chỉ hợp lệ nếu cutoff đặt sau bước duyệt thanh toán. |
| 110 | `processing_time_hours` | `float64` | 1,949 (1.96%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 111 | `transit_time_hours` | `float64` | 2,989 (3.01%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 112 | `total_delivery_time_hours` | `float64` | 2,965 (2.98%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 113 | `estimated_delivery_window_days` | `Int64` | 0 (0.00%) | Timestamp/Days | `AVAILABLE_AT_PURCHASE` | `NONE` | Ngày giao dự kiến được hiển thị cho khách lúc đặt đơn. |
| 114 | `eligible_for_delivery_kpi` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 115 | `eligible_for_processing_kpi` | `bool` | 0 (0.00%) | Timestamp/Hours/Bool | `AVAILABLE_AFTER_HANDOFF` | `HIGH` | Chỉ có sau khi bàn giao vận chuyển; cấm ở dự báo lúc đặt hàng (W07). |
| 116 | `eligible_for_transit_kpi` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 117 | `eligible_for_post_delivery_review_analysis` | `bool` | 0 (0.00%) | Timestamp/Days/Hours/Bool | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL` | Biến hậu nghiệm sau giao hàng — cấm tuyệt đối cho dự báo sớm (W07). |
| 118 | `purchase_year` | `int64` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 119 | `purchase_month` | `int64` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 120 | `purchase_year_month` | `string` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 121 | `purchase_quarter` | `string` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 122 | `purchase_day_of_week` | `int64` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 123 | `purchase_hour` | `int64` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 124 | `is_stable_analysis_period` | `bool` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 125 | `boundary_period_flag` | `bool` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |
| 126 | `low_sample_period_flag` | `bool` | 0 (0.00%) | Timestamp/Calendar | `AVAILABLE_AT_PURCHASE` | `NONE` | Có sẵn tại thời điểm đặt hàng; cờ ổn định thời gian chỉ dùng tổ chức/lọc Dashboard. |