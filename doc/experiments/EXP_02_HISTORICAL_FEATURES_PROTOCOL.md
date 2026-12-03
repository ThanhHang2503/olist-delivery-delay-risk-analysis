# GIAO THỨC THÍ NGHIỆM EXP-02-HISTORICAL-FEATURES (`EXP-PROP-02`)

- **Trạng thái:** `DESIGN_DIRECTION_APPROVED — DETAILED_PROTOCOL_PENDING_STUDENT_CONFIRMATION` (chưa huấn luyện mô hình trong TASK 04).
- **Câu hỏi nghiên cứu:** Việc bổ sung đặc trưng lịch sử Point-in-Time của người bán (`Seller History`) và tuyến vận chuyển (`Route History`) tại thời điểm `T1 = order_approved_at` có cải thiện khả năng dự đoán tín hiệu đánh giá thấp (`review_score <= 2`) so với chỉ dùng thuộc tính tĩnh/thông thường của đơn hàng (`Feature Set A`) hay không?
- **Nhóm đối chứng (Control Group):** `Feature Set A` (`66` đặc trưng cơ sở khả dụng tại `T1`).
- **Nhóm thực nghiệm (Experimental Group):** `Feature Set B` (`93` đặc trưng = `A` + `16` đặc trưng lịch sử Seller + `11` đặc trưng lịch sử Route).
- **Giả thuyết đề xuất:**
  - `H0`: `PR-AUC(Feature Set B) <= PR-AUC(Feature Set A)` hoặc khác biệt không có ý nghĩa thực tế/thống kê.
  - `H1`: `PR-AUC(Feature Set B) > PR-AUC(Feature Set A)` (kèm kiểm tra Recall+, F1+ và Brier Score).
- **Biến kiểm soát bắt buộc (Fair Comparison Protocol):**
  - Cùng chính xác `94,472` `order_id`, cùng `target_low_review`, cùng `T1`, cùng bộ chia Temporal `70/15/15` (`shuffle=False`, `seed=42`), cùng Time-aware CV, cùng thuật toán & giao thức tuning, giữ nguyên toàn bộ đơn cold-start ở cả A và B.
- **Kế hoạch Ablation cho TASK 09:**
  - `A`: Base Features (`66` cols)
  - `B1`: Base + Seller History (`82` cols)
  - `B2`: Base + Route History (`77` cols)
  - `B3`: Base + Seller + Route History (`93` cols)
- **Mục chờ sinh viên xác nhận trước TASK 05–09:** ngưỡng cải thiện có ý nghĩa thực tế tối thiểu (`delta PR-AUC`), phương pháp ước lượng khoảng tin cậy (ví dụ bootstrap trên Validation/Test), và danh sách phân khúc cold-start ưu tiên đánh giá.
---

## PHIÊN BẢN V2.0 — KHÓA GIAO THỨC THỰC NGHIỆM CHÍNH THỨC (TASK 05 / DEC-024..DEC-028)

- **Trạng thái:** `PROTOCOL_LOCKED_FOR_EXECUTION_IN_TASK_09` (chưa huấn luyện mô hình hoặc tính bootstrap trong TASK 05).
- **Metric chính & Ngưỡng thực tế (`DEC-025`):** `Average Precision (PR-AUC / AP)` với mức cải thiện có ý nghĩa thực tế tối thiểu **`ΔAP = AP(B3) - AP(A) >= 0.005`**.
- **Phân tách kết luận thống kê vs thực tế:** Báo cáo riêng p-value/Bootstrap CI 95% với ngưỡng thực tế `ΔAP >= 0.005`; không ép `Feature Set B` phải vượt `Feature Set A`.
- **Hai chế độ so sánh tách bạch:**
  - *A. Controlled Ablation:* Giữ cố định hyperparameters để cô lập tác động thuần của nhóm lịch sử Seller (`B1=82`), Route (`B2=77`), cả hai (`B3=93`) so với Base (`A=66`).
  - *B. Optimized Feature-set Comparison:* Mỗi tập đặc trưng được tinh chỉnh công bằng với cùng ngân sách search & 5 expanding folds.
- **Giao thức Paired Bootstrap (`DEC-028`):** `n_replicates = 2,000`, `CI = 95% (percentile)`, `random_seed = 42`, resampling theo **block ngày dự đoán (`prediction_date`)** để kiểm soát phụ thuộc thời gian; loại bỏ & ghi log nếu có replicate đơn lớp.
- **Phân khúc lịch sử bắt buộc (`DEC-026`):** `Seller cold-start (0)`, `Seller thin history (1–4)`, `Seller sufficient history (>=5)`, `Route cold-start (0)`, `Route thin history (1–4)`, `Route sufficient history (>=5)`, `Multi-seller`. Giữ nguyên đơn cold-start ở cả A và B.
- **Bốn kịch bản diễn giải khóa trước:** (1) `ΔAP >= 0.005` & `CI > 0`; (2) `0 < ΔAP < 0.005`; (3) `ΔAP >= 0.005` nhưng `CI` chứa `0`; (4) `ΔAP <= 0`.