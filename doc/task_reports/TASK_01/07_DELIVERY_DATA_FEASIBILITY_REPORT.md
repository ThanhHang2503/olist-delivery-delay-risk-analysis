# 07 — BÁO CÁO KHẢ NĂNG PHÂN TÍCH GIAO TRỄ (TASK 01.8)

Chi tiết độ bao phủ theo tháng xem tại [delivery_data_availability.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/delivery_data_availability.csv) và hình [delivery_availability_by_month.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/data_audit/delivery_availability_by_month.png).

## 1. Tính khả dụng của 5 mốc thời gian giao hàng (`99,441` đơn hàng)
- `order_purchase_timestamp`: **`99,441`** (`100.00%`) — từ `2016-09-04 21:15:19` đến `2018-10-17 17:30:18`.
- `order_estimated_delivery_date`: **`99,441`** (`100.00%`) — luôn có phần giờ là `00:00:00`.
- `order_approved_at`: **`99,281`** (`99.84%`, thiếu `160`).
- `order_delivered_carrier_date`: **`97,658`** (`98.21%`, thiếu `1,783`).
- `order_delivered_customer_date`: **`96,476`** (`97.02%`, thiếu `2,965`).

## 2. Khả năng xác định giao trễ, thời gian xử lý và vận chuyển
- **Số đơn xác định được giao trễ** (có đủ `order_delivered_customer_date` và `order_estimated_delivery_date`): **`96,476` đơn (`97.02%`)**.
- **Số đơn KHÔNG thể xác định giao trễ:** **`2,965` đơn (`2.98%`)** — gồm đơn `shipped` (`1,107`), `canceled` (`619`), `unavailable` (`609`), `invoiced` (`314`), `processing` (`301`), `created` (`5`), `approved` (`2`), và `8` đơn `delivered` thiếu ngày giao thực tế.
- **Số đơn tính được thời gian xử lý (`purchase -> carrier`):** **`97,658` đơn** (lưu ý `166` đơn có giá trị âm).
- **Số đơn tính được thời gian vận chuyển (`carrier -> customer`):** **`96,475` đơn** (lưu ý `23` đơn có giá trị âm).

## 3. Độ bao phủ theo tháng và các tháng biên chưa đầy đủ
- Tập dữ liệu trải dài qua **25 tháng có đơn đặt hàng** (không có đơn nào trong tháng `2016-11`).
- **Các tháng biên có sản lượng rất thấp / chưa đầy đủ:**
  - `2016-09`: `4` đơn (`1` xác định giao trễ).
  - `2016-10`: `324` đơn (`270` xác định giao trễ).
  - `2016-12`: `1` đơn.
  - `2018-09`: `16` đơn (`15` canceled, `0` delivered).
  - `2018-10`: `4` đơn (`4` canceled, `0` delivered).
- **Cửa sổ hoạt động ổn định chính:** `2017-01` đến `2018-08` (20 tháng liên tiếp có `800` – `7,544` đơn/tháng và tỷ lệ xác định giao trễ `92.87%` – `98.85%`).

## 4. Phát hiện quan trọng về cách tính ngày giao trễ (Calendar Day vs Timestamp)
- Cột `order_estimated_delivery_date` luôn lưu mốc `00:00:00` trong ngày dự kiến, trong khi `order_delivered_customer_date` lưu đầy đủ giờ-phút-giây.
- Nếu so sánh trực tiếp timestamp thô (`delivered > estimated`): có **`7,827` đơn** bị gắn nhãn trễ.
- Khi chuẩn hóa theo **ngày lịch (`.dt.normalize()` / `.dt.date`)**: chỉ có **`6,535` đơn** thực sự giao sau ngày dự kiến.
- **Chênh lệch:** **`1,292` đơn hàng** giao đúng vào ngày dự kiến nhưng khác giờ trong ngày sẽ bị tính oan là giao trễ nếu không chuẩn hóa về ngày lịch!

## 5. Đề xuất công thức nghiệp vụ dự kiến (cho TASK 02–04, chưa chốt feature)
- **Delivery Delay (ngày):** `(delivered_customer_date.normalize() - estimated_delivery_date.normalize()).dt.days` (giá trị dương = trễ, `0` = đúng ngày, âm = giao sớm).
- **Is Late:** `1` nếu `delivered_customer_date.normalize() > estimated_delivery_date.normalize()`, ngược lại `0`. Tách riêng `late_days = max(delivery_delay_days, 0)` và `early_days = max(-delivery_delay_days, 0)`.
- **Processing Time (giờ/ngày):** `(order_delivered_carrier_date - order_purchase_timestamp)`.
- **Transit Time (giờ/ngày):** `(order_delivered_customer_date - order_delivered_carrier_date)`.
- **Kiểm soát Leakage:** Toàn bộ 4 đại lượng trên đều thuộc nhóm `AVAILABLE_AFTER_DELIVERY` (hoặc `HANDOFF`) — **tuyệt đối không dùng** làm đặc trưng đầu vào cho mô hình dự báo sớm trước giao hàng.
