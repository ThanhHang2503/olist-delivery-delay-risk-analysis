# 00 — TIẾP NHẬN PHÊ DUYỆT TASK 03 & CÁC QUYẾT ĐỊNH KỸ THUẬT CHO TASK 04

- **Ngày thực hiện:** `2026-12-03`
- **Trạng thái phê duyệt từ người dùng:**
  - `TASK PRE-00`: `PASS — APPROVED`
  - `TASK 00`: `PASS — APPROVED`
  - `TASK 01`: `PASS — APPROVED`
  - `TASK 02`: `PASS — APPROVED`
  - `TASK 03`: `PASS — APPROVED`
  - `TASK 04`: `IN_PROGRESS` (`TASK 05–14`: `PENDING`)

## 1. Các quyết định đã được phê duyệt chính thức
1. **DEC-015 (Sample Size):** Ngưỡng tối thiểu `n >= 30` cho xếp hạng Seller/Category/City/Route, kèm độ nhạy `30/50/100`, Wilson 95% CI, không xóa nhóm nhỏ; giữ `DEC-012` (`< 500`) cho tháng ít mẫu.
2. **DEC-016 (Business Segmentation):** Giữ 7 nhóm mức độ trễ và 5 nhóm khoảng cách với biên đóng/mở rõ ràng cho phân tích nghiệp vụ (không bắt buộc rời rạc hóa feature mô hình).
3. **DEC-017 (Statistical Analysis):** `alpha = 0.05`, `CI = 95%`, hiệu chỉnh `Holm-Bonferroni`, báo cáo effect size và kiểm tra giả định, không suy diễn nhân quả.
4. **Prediction Cutoff (`T1`):** Thời điểm dự đoán chính thức là `T1 = order_approved_at` (thời điểm xác nhận đơn hàng).
5. **Target (`target_low_review`):** `1` nếu `review_score in [1, 2]`, `0` nếu `review_score in [3, 4, 5]`, `NA` nếu thiếu/ngoài miền `[1, 5]`; giữ quy tắc review mới nhất (`selected_review_*`) và giữ 96 đơn xung đột review kèm cờ.
6. **Thí nghiệm chính thức (`EXP-PROP-02` / `EXP-02-HISTORICAL-FEATURES`):** Đánh giá giá trị bổ sung của đặc trưng lịch sử người bán và tuyến vận chuyển (`Feature Set B` vs `Feature Set A`) ở trạng thái `DESIGN_DIRECTION_APPROVED — DETAILED_PROTOCOL_PENDING_STUDENT_CONFIRMATION`.
7. **Yêu cầu bổ sung `W15–W21`:** Đã ghi nhận toàn bộ vào [PROJECT_REQUIREMENTS_V1.5.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.5.md) và [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md).

## 2. Đối soát tài liệu nguồn đầu vào (Section 4.1)
Đã kiểm tra toàn bộ các tệp cấu hình, metadata, mã nguồn tiền xử lý/EDA/phân tích nghiệp vụ và báo cáo TASK 00–03 hiện hữu để bảo đảm không mặc định số liệu nếu chưa đối chiếu với artifact thực tế.
