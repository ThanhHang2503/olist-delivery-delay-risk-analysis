# 04 — TEMPORAL SPLIT REPORT (`DEC-022` & `W24` — TASK 05.5)

Xem bảng số liệu tại [temporal_split_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/temporal_split_summary.csv), [split_boundary_report.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/split_boundary_report.csv), [timestamp_tie_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/timestamp_tie_audit.csv), [split_overlap_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/split_overlap_audit.csv) và biểu đồ [01_temporal_split_timeline.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/01_temporal_split_timeline.png).

## 1. Lý do chuyển trục chia dữ liệu (`DEC-022`)

Trong bản đặc tả V1.1–V1.5, trục thời gian chia tập được đăng ký là `order_purchase_timestamp` (`T0`). Kiểm toán TASK 04 cho thấy `15,809` đơn có độ trễ duyệt `T1 - T0 > 24h` (`93,833` đơn đổi thứ tự tương đối giữa `T0` và `T1`), tạo ra **`96` đơn Train có `prediction_timestamp` rơi sau mốc bắt đầu Validation** nếu chia theo `T0`. Vì vậy theo **`DEC-022`**, trục chia tập chính thức được chuyển sang **`prediction_timestamp = order_approved_at` (`T1`)**, `shuffle = False`, không dùng `order_id` để suy thứ tự nghiệp vụ.

## 2. Kết quả chia tập danh nghĩa (`Nominal Split 70/15/15`) & Ranh giới

| Split | Số lượng danh nghĩa | Tỷ lệ thực tế | Chênh lệch so với index 70%/85% | Mốc `T1` bắt đầu | Mốc `T1` kết thúc | `Order_ID` List SHA-256 (16 ký tự đầu) |
|---|---:|---:|---:|---|---|---|
| **Train** | `66,130` | `69.9996%` | `0` | `2016-09-15 12:16:38` | `2018-04-12 15:35:24` | `77b5e65095966a61...` |
| **Validation** | `14,171` | `15.0002%` | `0` | `2018-04-12 15:35:25` | `2018-06-19 08:36:58` | `bcbddf623a321cbe...` |
| **Test (Locked)** | `14,171` | `15.0002%` | `0` | `2018-06-19 08:56:46` | `2018-08-29 15:10:26` | `987e135134bd475a...` |
| **Tổng** | **`94,472`** | `100.0000%` | `0` | `2016-09-15 12:16:38` | `2018-08-29 15:10:26` | Khớp 1-1 (`0` trùng, `0` sót) |

## 3. Xử lý timestamp trùng tại ranh giới (`W24`)

- Trong toàn bộ `94,472` đơn có `86,781` mốc `T1` duy nhất; `6,417` mốc có `>= 2` đơn trùng giây (`14,108` đơn = `14.93%`, tối đa `9` đơn cùng giây).
- Tại mốc chỉ số `70%` (`66,130`): timestamp `2018-04-12 15:35:24` có **nhóm trùng cỡ `2` đơn**, và phần tử thứ `66,130` vừa đúng cuối nhóm này → cả `2` đơn trùng cùng thuộc `Train`, khoảng cách tới `Validation.min(T1)` (`2018-04-12 15:35:25`) là `1.0 giây` (`Strict_Order_Satisfied = True`).
- Tại mốc chỉ số `85%` (`80,301`): timestamp `2018-06-19 08:36:58` có nhóm cỡ `1`, khoảng cách tới `Test.min(T1)` (`2018-06-19 08:56:46`) là `1,188.0 giây` (`Strict_Order_Satisfied = True`).
- **Số timestamp bị chia đôi qua hai phía ranh giới:** **`0`**; số `order_id` giao nhau giữa bất kỳ cặp split nào: **`0`**.
