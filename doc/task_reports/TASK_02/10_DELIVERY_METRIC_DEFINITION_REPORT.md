# 10 — BÁO CÁO ĐỊNH NGHĨA CHỈ SỐ GIAO TRỄ VÀ THỜI LƯỢNG (TASK 02.12, 02.13, W02, W03)

Minh chứng tại [delivery_calendar_day_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/delivery_calendar_day_validation.csv) và [datetime_anomaly_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/datetime_anomaly_summary.csv).

## 1. Chuẩn hóa giao trễ theo ngày lịch (Calendar Day) & Kiểm chứng `1,292` edge-case
- `delivery_delay_days = (order_delivered_customer_date.dt.normalize() - order_estimated_delivery_date.dt.normalize()).dt.days` (`Int64`, giữ `NA` khi thiếu cặp ngày giao).
- `is_late`: `1` nếu `delivery_delay_days > 0`, `0` nếu `delivery_delay_days <= 0`, **`NA` nếu thiếu cặp ngày giao (W03 — không mặc định `0`)**.
- **Đối chiếu 3 tập phạm vi:**
  - **Nhóm A (`has_delivery_date_pair = True`, `96,476` đơn):** Timestamp thô báo trễ `7,827` đơn; ngày lịch báo trễ **`6,535` đơn** (`6.7737%`), chênh lệch chính xác **`1,292` đơn** giao đúng ngày dự kiến nhưng khác giờ.
  - **Nhóm B (`eligible_for_delivery_kpi = True`, `96,447` đơn):** Đơn `delivered`, có đủ cặp ngày giao và không có bất thường thứ tự `delivery_before_purchase` / `delivery_before_carrier`. Có **`6,534` đơn giao trễ (`6.7747%`)**, chênh lệch timestamp vs ngày lịch là `1,292` đơn (`7,826` vs `6,534`). Đây là tập KPI giao trễ chính thức.
  - **Nhóm C (Không phải `delivered` nhưng có ngày giao thực tế, `6` đơn):** `6` đơn `canceled` có ngày giao (`1` trễ), đồng thời có `8` đơn `delivered` bị thiếu ngày giao thực tế — tất cả được giữ nguyên trong `clean_orders` nhưng loại khỏi `eligible_for_delivery_kpi`.

## 2. Xử lý thời lượng và timestamp bất thường (W02)
- Các timestamp gốc được bảo toàn 100%, không tự sửa hoặc đổi dấu.
- Ghi nhận bất thường: `carrier_before_approval = 1,359`, `carrier_before_purchase = 166` (min thô `-4,109.10` giờ), `delivery_before_carrier = 23` (min thô `-386.31` giờ), `shipping_limit_anomaly = 3`, `approval_before_purchase = 0`, `delivery_before_purchase = 0`, `estimated_before_purchase = 0`.
- **Quy tắc W02:** Đặt **`NaN`** cho các cột thời lượng phân tích hợp lệ (`processing_time_hours`, `transit_time_hours`, `approval_time_hours`, `total_delivery_time_hours`) khi giá trị thô `< 0`, kèm cờ `invalid_*_duration` và cờ đủ điều kiện riêng `eligible_for_processing_kpi`, `eligible_for_transit_kpi`.
