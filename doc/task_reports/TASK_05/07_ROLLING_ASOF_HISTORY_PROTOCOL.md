# 07 — ROLLING AS-OF HISTORY PROTOCOL (`DEC-024` & `W29` — TASK 05.9)

Xem cấu hình tại [historical_experiment_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/historical_experiment_config.yaml) và sơ đồ minh họa tại [13_rolling_asof_history_workflow.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/13_rolling_asof_history_workflow.png).

## 1. Phân tách bốn thành phần trạng thái (`W29`)

1. **`Historical Feature State` (được phép cập nhật Rolling `< T1`):** Các biến đếm và tỷ lệ lịch sử của người bán (`16` cột) và tuyến (`11` cột) mô phỏng trạng thái vận hành thực sự quan sát được trước thời điểm `prediction_timestamp` của mỗi đơn mới.
2. **`Fitted Preprocessing State` (KHÓA ở `Effective Train`):** Giá trị `median` imputation, danh mục `OneHotEncoder` và `mean/scale` của `StandardScaler` chỉ fit trên `Effective Train` (hoặc `Fold Train`); không cập nhật bằng Validation/Test.
3. **`Model Parameters` (KHÓA trước Test):** Trọng số và cấu trúc cây chỉ học trên `Effective Train` (hoặc `Refit Candidates` nếu duyệt `Option B`).
4. **`Decision Threshold` (KHÓA trên Validation):** Chọn trên `Effective Validation` trước khi mở Test tại TASK 08.

## 2. Quy tắc `Rolling As-of History` theo từng giai đoạn (`DEC-024`)

- **Train:** Đơn ở thời điểm $T_1$ chỉ sử dụng các sự kiện giao/duyệt thực sự hoàn tất trước $T_1$ (không join thống kê toàn bộ Train ngược lại đầu Train).
- **Validation & Test:** Khi đánh giá tuần tự, cho phép sử dụng các sự kiện giao hàng đã hoàn tất trước $T_1$ của đơn đang dự đoán (gồm cả các đơn đã hoàn tất giao trước đó trong giai đoạn Validation/Test), với điều kiện: `Source_Event_Available_At < T1`, `Source_Order_ID != Current_Order_ID`, tuyệt đối **không** dùng `review_score` làm lịch sử, **không** dùng trạng thái tương lai của một đơn để lọc sự kiện quá khứ, và **không** cập nhật tham số mô hình hay preprocessing từ Test.
- **Kế hoạch độ nhạy TASK 09:** Giữ **`Rolling As-of History`** làm phương án chính thức và chuẩn bị **`Frozen History`** (đóng băng trạng thái lịch sử tại mốc Train/Val cutoff) làm thí nghiệm độ nhạy so sánh tại TASK 09.
- **Giới hạn độ tươi khi inference:** Dữ liệu lịch sử Olist thuộc giai đoạn `2016–2018` (kết thúc `10/2018`); không mô tả số liệu lịch sử seller là SLA vận hành hiện tại sau `2018`.
