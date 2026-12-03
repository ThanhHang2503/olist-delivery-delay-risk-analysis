# 16 — EXPERIMENTAL DESIGN REPORT FOR EXP-PROP-02 / EXP-02-HISTORICAL-FEATURES (TASK 04.16)

Xem bản giao thức chuẩn tại [EXP_02_HISTORICAL_FEATURES_PROTOCOL.md](file:///D:/olist-delivery-delay-risk-analysis/doc/experiments/EXP_02_HISTORICAL_FEATURES_PROTOCOL.md) và cấu hình tại [feature_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/feature_config.yaml).

## 1. Trạng thái & Phạm vi trong TASK 04

- **Trạng thái hiện tại:** `DESIGN_DIRECTION_APPROVED — DETAILED_PROTOCOL_PENDING_STUDENT_CONFIRMATION`.
- **Tuân thủ phạm vi TASK 04:** Hoàn toàn **KHÔNG** huấn luyện mô hình học máy, **KHÔNG** tuning siêu tham số và **KHÔNG** báo cáo chỉ số dự đoán trên Validation/Test trong TASK 04. Mọi dữ liệu đầu vào của thí nghiệm đã được dựng sẵn công bằng tại `data/processed/`.

## 2. Thiết kế thí nghiệm đối chứng (`Feature Set B` vs `Feature Set A`)

1. **Câu hỏi nghiên cứu:** Việc bổ sung `27` đặc trưng lịch sử Point-in-Time (`16` Seller History + `11` Route History, tính nghiêm ngặt bằng toán tử `< T1`) tại thời điểm dự đoán `T1 = order_approved_at` có cải thiện khả năng phân loại tín hiệu đánh giá thấp (`target_low_review`: `review_score <= 2`) so với chỉ sử dụng `66` đặc trưng cơ sở tại `T1` (`Feature Set A`) hay không?
2. **Giả thuyết kiểm định:**
   - $H_0$: $\text{PR-AUC}(\text{Feature Set B}) \le \text{PR-AUC}(\text{Feature Set A})$ hoặc chênh lệch không có ý nghĩa thực tế/thống kê.
   - $H_1$: $\text{PR-AUC}(\text{Feature Set B}) > \text{PR-AUC}(\text{Feature Set A})$ (kèm theo dõi `Recall+`, `F1+`, `ROC-AUC` và `Brier Score`).
3. **Biến kiểm soát công bằng (Fair Comparison Protocol):**
   - Cùng chính xác `94,472` `order_id` (`model_eligibility.parquet`).
   - Cùng `target_low_review` (`12,140` dương = `12.8504%`) và cùng thời điểm cắt `T1 = order_approved_at`.
   - Cùng chỉ số chia tập thời gian `70% Train / 15% Validation / 15% Test` (`66,130 / 14,171 / 14,171`), `shuffle=False`, `seed=42`, cùng Time-aware CV và cùng cấu hình mô hình/tuning ở TASK 05–09.
   - Giữ nguyên toàn bộ đơn cold-start (`5,008` seller cold-start, `726` route cold-start) ở cả Set A và Set B.
4. **Lộ trình Ablation cho TASK 09:**
   - `A`: Base Features (`66` cols)
   - `B1`: Base + Seller History (`82` cols)
   - `B2`: Base + Route History (`77` cols)
   - `B3`: Base + Seller + Route History (`93` cols)

## 3. Các điểm cần sinh viên xác nhận trước TASK 05–09

1. Ngưỡng chênh lệch $\Delta\text{PR-AUC}$ tối thiểu có ý nghĩa thực tế (ví dụ $\ge +0.005$ hoặc $+0.010$).
2. Phương pháp ước lượng khoảng tin cậy (ví dụ `paired bootstrap` trên Validation/Test, `seed=42`).
3. Nhóm phân khúc đánh giá sâu (ví dụ: đơn `seller_cold_start_flag == 1` vs đơn `seller_hist_completed_delivery_count >= 5`).
