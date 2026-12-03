# ĐỀ XUẤT GIAO THỨC CHIA TẬP THỜI GIAN CHO TASK 05 (TEMPORAL SPLIT PROTOCOL PROPOSAL)

- **Tỷ lệ bắt buộc giữ nguyên:** `70% Train / 15% Validation / 15% Test`, `shuffle=False`, `seed=42`.
- **Phát hiện đối soát (`purchase_timestamp` vs `prediction_timestamp`):** Có `15,809` đơn có độ trễ duyệt `> 24h` (và `1,770` đơn `> 72h`). Khi sắp xếp theo `order_purchase_timestamp`, tập Train chứa **`96`** đơn mà `prediction_timestamp (T1)` thực tế rơi sau mốc bắt đầu Validation!
- **Khuyến nghị kỹ thuật chuyển TASK 05:**
  1. Duy trì trục thời gian chính thức theo đăng ký (`order_purchase_timestamp`) **hoặc** đề xuất người dùng phê duyệt chuyển trục sắp xếp sang `order_approved_at (T1)` để đảm bảo tuyệt đối `max(Train.prediction_timestamp) <= min(Val.prediction_timestamp)` (`0` chồng lấn `T1`).
  2. Đối với kiểm soát `label_available_at` (chống label spillover): khi chia Train → Validation (theo trục `T1`), có `3,476` đơn Train có review xuất hiện sau ngày bắt đầu Validation; trong TASK 05 có thể áp dụng purge/embargo (`label_available_at < val_start_t1`) cho tập Train hoặc kiểm chứng độ nhạy.
  3. Về cuối dataset (right-censoring): vẫn giữ quy tắc review mới nhất đã duyệt; cảnh báo hạn chế right-censoring ở 30–60 ngày cuối dataset trong phân tích kết quả Test.
  4. Không xóa các tháng biên (`2016-09..12`, `2018-09..10`) khỏi quần thể mô hình nếu đáp ứng đủ điều kiện `T1`.