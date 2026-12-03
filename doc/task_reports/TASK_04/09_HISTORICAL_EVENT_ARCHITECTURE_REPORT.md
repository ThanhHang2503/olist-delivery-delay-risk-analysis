# 09 — HISTORICAL EVENT ARCHITECTURE REPORT (TASK 04.12)

Kiến trúc Point-in-Time Historical Engine được cài đặt tại [historical_events.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/historical_events.py) và [point_in_time.py](file:///D:/olist-delivery-delay-risk-analysis/src/feature_engineering/point_in_time.py):

## 1. Cấu trúc Event Store tách biệt theo thời điểm khả dụng thực tế
Thay vì chỉ lọc `historical_order_purchase_timestamp < T1` (vốn gây rò rỉ nặng với các đơn đặt trước `T1` nhưng giao sau `T1`), Event Store tách thành hai luồng sự kiện độc lập cho cả `SELLER` (qua `order_seller_bridge` không trùng item) và `ROUTE` (`primary_seller_state -> customer_state_clean`):
- **`ORDER_APPROVED`:** `Event_Timestamp = Available_At = order_approved_at` — chỉ dùng đếm khối lượng đơn đã xác nhận (`expanding`, `30d`, `90d`).
- **`DELIVERY_OUTCOME`:** `Event_Timestamp = Available_At = order_delivered_customer_date` (chỉ trên đơn `eligible_for_delivery_kpi`) — dùng tính số đơn hoàn thành giao, số đơn trễ, tỷ lệ trễ, trung bình ngày trễ và thời lượng giao lịch sử.
- **Sự kiện Review:** Không đưa vào `Feature Set B` theo đúng nguyên tắc thận trọng Mục 14.2 (vì review snapshot không lưu lịch sử sửa đổi).

## 2. Thuật toán Vectorized As-Of Prefix Lookup (`O(N log N)`)
Với từng thực thể `Entity_ID`, sự kiện được sắp xếp theo `Available_At` cùng mảng cộng dồn (`np.cumsum`). Truy vấn tại thời điểm `prediction_timestamp = t` sử dụng **`np.searchsorted(ev_t, t, side="left")`** để bảo đảm điều kiện nghiêm ngặt **`Available_At < t`** (loại bỏ tự động mọi sự kiện tương lai và mọi sự kiện trùng timestamp `== t`), đồng thời đối chiếu thêm `Source_Order_ID != Current_Order_ID`. Toàn bộ bước chạy mất `~17–22` giây cho `94,472` đơn trên CPU với Peak RAM `< 580 MB`.
