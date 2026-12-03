# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.6

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1, V1.2 Visibility `Public`, V1.3 `DECISION 01–04` & `W01–W08`, V1.4 `DEC-012..013` & `W09–W14`, V1.5 `DEC-015..021` & `W15–W21`, và V1.6 bổ sung phê duyệt `TASK 04`, `DEC-022..DEC-028` và `W22–W30`)**.

> Lưu ý: Bản V1.6 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1–V1.5 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–04`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 05 trở đi

1. **DEC-022 — Trục chia tập thời gian (`Temporal Split`):**
   - Chuyển trục chia dữ liệu chính thức từ `order_purchase_timestamp` (bản đăng ký ban đầu V1.1–V1.5) sang **`prediction_timestamp = order_approved_at`** (`T1`), tỷ lệ danh nghĩa **`70% Train / 15% Validation / 15% Test`**, `shuffle = False`, `seed = 42`, không chia ngẫu nhiên và kiểm soát timestamp trùng theo nhóm thời gian (`W24`).
   - Lý do thay đổi: đã đối soát tại TASK 04 (`15,809` đơn trễ duyệt `>24h`, `93,833` đơn đổi hạng tương đối); chia theo `T1` loại bỏ hoàn toàn `96` đơn chồng lấn `prediction_timestamp` giữa Train và Validation.

2. **DEC-023 — Loại bỏ nhãn phát sinh muộn (`Label Availability Purging`):**
   - Chỉ sử dụng nhãn đã thực sự khả dụng trước mốc thời gian tương ứng (`prediction_timestamp < Cutoff AND label_available_at < Cutoff`).
   - Áp dụng bắt buộc tại Outer Train/Validation, từng CV fold, lựa chọn hyperparameters, threshold, thí nghiệm A/B (`EXP-PROP-02`), Ablation và mọi lần refit hợp lệ ở các task sau. Không áp dụng khoảng đệm cố định `30 ngày` làm điều kiện bắt buộc vì đã áp dụng Label Availability Purging trực tiếp.

3. **DEC-024 — Lịch sử trượt Point-in-Time (`Rolling As-of History`):**
   - Lịch sử người bán (`Seller History`) và tuyến (`Route History`) cập nhật theo sự kiện đã thực sự khả dụng (`Source_Event_Available_At < prediction_timestamp`, `Source_Order_ID != Current_Order_ID`, từ chối event cùng timestamp khi chưa xác định thứ tự thực tế).
   - Không huấn luyện lại model bằng Test; không fit lại preprocessing bằng Validation/Test ngoài giao thức refit đã khóa.

4. **DEC-025 — Ngưỡng ý nghĩa thực tế (`Practical Improvement`):**
   - Metric chính của `EXP-PROP-02`: **`Average Precision` (`PR-AUC / AP`)**.
   - Ngưỡng cải thiện có ý nghĩa thực tế: **`ΔAP >= 0.005`**. Phân biệt rạch ròi ý nghĩa thực tế và ý nghĩa thống kê; không ép `Feature Set B` phải thắng `Feature Set A`.

5. **DEC-026 — Lịch sử mỏng & Cold-start (`Thin History`):**
   - Cold-start: `0` đơn giao hoàn tất hợp lệ trước `T1`.
   - Lịch sử mỏng (`Thin History`): `1–4` đơn (`< 5`).
   - Lịch sử đủ (`Sufficient History`): `>= 5` đơn.
   - Giữ nguyên toàn bộ đơn cold-start trong quần thể mô hình, không tự động loại bỏ.

6. **DEC-027 — Giữ bộ đặc trưng A/B và kiểm soát giả định snapshot:**
   - Giữ **`Feature Set A` (`66` features)** và **`Feature Set B` (`93` features = `66 + 16 Seller PIT + 11 Route PIT`)**, chấp nhận giả định snapshot có điều kiện kèm kiểm toán W25 cho TASK 09. Nếu phát hiện lỗi rò rỉ hoặc không thể tái tạo lúc inference, ghi rõ minh chứng và đề xuất correction thay vì giữ bằng mọi giá.

7. **DEC-028 — Khóa giao thức thí nghiệm `EXP-PROP-02`:**
   - Metric chính `Average Precision`; metric hỗ trợ `Recall+`, `F1+`, `ROC-AUC`, `Brier Score`.
   - `Paired Bootstrap CI 95%` (`seed=42`, ưu tiên cluster/block bootstrap theo thời gian/cụm), Ablation `A / B1 / B2 / B3`, phân khúc `cold-start / thin / sufficient` cho cả Seller & Route, và so sánh công bằng trên cùng Split Registry & CV Registry.

8. **Yêu cầu bổ sung `W22–W30`:**
   - `W22`: Chuẩn hóa phân nhóm `Single-seller`, `Multi-seller`, `No-item/Unknown-seller` (không gộp 756 đơn không có item vào single-seller).
   - `W23`: Triển khai `Label Availability Purging` ở Outer Split & từng CV fold.
   - `W24`: Xử lý timestamp trùng tại ranh giới split theo timestamp group (không chia đôi một timestamp qua hai split).
   - `W25`: Kiểm toán giả định snapshot của các feature `ALLOWED_WITH_CONDITIONS` và lập kế hoạch sensitivity TASK 09.
   - `W26`: Mở rộng `Truncation Test` và `Future Perturbation Test` cho toàn bộ **27 đặc trưng lịch sử** (`16` Seller + `11` Route).
   - `W27`: Kiểm chứng **Training–Serving Parity** trên toàn bộ logic biến đổi & dữ liệu Train thực tế (không tạo giá trị mặc định giả).
   - `W28`: Đo **Peak RSS** thực tế bằng `psutil`, tách bạch với `tracemalloc`, báo cáo kích thước sparse/dense matrix và runtime.
   - `W29`: Khóa giao thức cập nhật `Rolling As-of History` phân biệt `Historical State`, `Fitted Preprocessing`, `Model Parameters`, `Threshold`.
   - `W30`: Hoàn thiện kiểm tra hồ sơ TASK 03/04 (`Manifests`, Git read-only status/remote/HEAD/visibility) và lập `artifacts/tables/experimental_setup/task04_correction_register.csv`.
