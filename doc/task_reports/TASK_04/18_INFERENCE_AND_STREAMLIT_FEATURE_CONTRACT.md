# 18 — INFERENCE & STREAMLIT FEATURE CONTRACT (TASK 04.18)

Xem hợp đồng chi tiết tại [inference_feature_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/inference_feature_contract.yaml) và bản đồ nguồn gốc từng cột tại [model_feature_lineage.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/model_feature_lineage.csv).

## 1. Hợp đồng đầu vào tại `T1` (`Trang 04 — Ứng dụng thực tế`)

- **Thời điểm suy diễn chính thức:** `T1 = order_approved_at`.
- **Trường đầu vào thô người dùng/CSV cần cung cấp:**
  - *Bắt buộc (`8` trường):* `order_purchase_timestamp`, `order_approved_at`, `order_estimated_delivery_date`, `customer_state_clean`, `primary_seller_state`, `n_items`, `total_price`, `total_freight`.
  - *Tùy chọn (`6` trường):* `primary_seller_id` (chỉ dùng cho tra cứu `Feature Set B`; tự động xử lý cold-start nếu trống hoặc seller mới), `total_product_weight_g`, `total_product_volume_cm3`, `primary_category_english`, `primary_payment_type`, `primary_seller_distance_km`.
- **Đặc trưng do hệ thống tự tính tại suy diễn (`14` nhóm công thức):** `approval_time_hours`, `remaining_promised_delivery_time_at_t1_days`, các cặp sin/cos thời gian, `freight_ratio`, `freight_per_item`, `value_per_item`, `freight_per_kg`, `weight_per_item`, `volume_per_item`, `distance_x_weight_kg`, `distance_x_freight`, `promised_days_per_100km`, `is_interstate_route`, `route_pair`.

## 2. Hàm tái sử dụng Point-in-Time & Xử lý Cold-Start

- Hàm chính thức trong [point_in_time.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/point_in_time.py): `compute_single_order_historical_features(prediction_timestamp, seller_id, route_pair, event_store, low_history_threshold=5, order_id="NEW_INFERENCE_ORDER")`.
- Quy tắc bất biến: `Source_Event_Available_At < query prediction_timestamp AND Source_Order_ID != query order_id`.
- Với người bán/tuyến chưa có lịch sử hoàn tất trước `prediction_timestamp`: `*_hist_completed_delivery_count = 0`, `*_hist_late_rate = None`, `*_cold_start_flag = 1`.

## 3. Danh sách trường bị cấm nhập lúc suy diễn & giới hạn thực tế

- **Trường cấm tuyệt đối (`8` nhóm):** `order_status`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `delivery_delay_days`, `is_late`, `processing_time_hours`, `transit_time_hours`, `review_score`.
- **Giới hạn độ tươi dữ liệu (`data_freshness_limitation`):** Dữ liệu lịch sử Olist kết thúc vào tháng `10/2018`; các lần dự đoán kịch bản sau mốc này trên Streamlit chỉ phản ánh mẫu lịch sử hồi cứu Olist hoặc tình huống minh họa người dùng nhập, không phản ánh SLA vận hành hiện tại của người bán thực tế sau `2018`.
