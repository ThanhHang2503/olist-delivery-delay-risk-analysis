# 03 — PREDICTION CUTOFF T1 REPORT (TASK 04.3)

Xem chi tiết kiểm tra và hợp đồng tại [prediction_cutoff_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/prediction_cutoff_validation.csv) và [prediction_cutoff_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/prediction_cutoff_contract.yaml).

## 1. Định nghĩa chính thức & Timeline T0–T4
- **Cutoff chính thức:** `prediction_timestamp = order_approved_at` (**T1**, thời điểm hệ thống xác nhận đơn hàng).
- **Timeline chuẩn:** `T0 (order_purchase_timestamp) <= T1 (order_approved_at) < T2 (order_delivered_carrier_date) <= T3 (order_delivered_customer_date) < T4 (label_available_at)`.
- **Phân biệt `T4`:** `selected_review_creation_date` luôn được làm tròn `00:00:00` trong ngày kích hoạt khảo sát (có `8,128` trường hợp `< T3` và `30` trường hợp `<= T1`), trong khi `selected_review_answer_timestamp` không bao giờ thiếu trên đơn có review và luôn `>= selected_review_creation_date` (`0` trường hợp ngược).

## 2. Kết quả kiểm tra timestamp bất thường (không tự sửa dữ liệu gốc)
- Thiếu `order_approved_at`: `160` đơn trên toàn bộ dataset (`14` trong nhóm `delivered`).
- `approval_before_purchase (T1 < T0)`: **`0`** trường hợp.
- `carrier_before_or_at_T1 (T2 <= T1)`: **`1,359`** đơn (`1,284` đơn còn lại trong funnel sau lọc `delivered` + `valid_review` + `label > T1` + `delivered > T1`). → Quy tắc thận trọng: **loại khỏi quần thể huấn luyện/đánh giá tiền bàn giao tại `T1`** và lưu cờ truy vết tại `model_eligibility.parquet`.
- `delivered_before_or_at_T1 (T3 <= T1)`: **`61`** đơn (`48` đơn còn lại sau lọc nhãn) → bắt buộc loại vì đã giao trước cutoff.
- `review_answer_before_or_at_T1 (T4 <= T1)`: **`17`** đơn (`14` đơn sau lọc `delivered + valid_T1`) → bắt buộc loại vì nhãn đã phát sinh tại/trước cutoff.
