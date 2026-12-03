# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.5

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1, V1.2 Visibility `Public`, V1.3 `DECISION 01–04` & `W01–W08`, V1.4 `DEC-012..013` & `W09–W14`, và V1.5 bổ sung phê duyệt `TASK 03`, `DEC-015..DEC-017`, `Prediction Cutoff T1`, `Target`, `EXP-PROP-02`, và `W15–W21`)**.

> Lưu ý: Bản V1.5 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1, V1.2, V1.3, V1.4 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–03`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 04 trở đi

1. **DEC-015 — Ngưỡng cỡ mẫu (`Sample Size`):** Ngưỡng mặc định xếp hạng nhóm phù hợp tối thiểu `n >= 30` đơn đủ điều kiện KPI, kèm độ nhạy `30/50/100`, khoảng tin cậy Wilson 95%, không tự xóa nhóm ít mẫu; giữ `DEC-012` (`< 500`) cho tháng ít mẫu.
2. **DEC-016 — Phân nhóm nghiệp vụ (`Business Segmentation`):** Giữ 7 nhóm mức độ trễ (`>7d sớm`, `1–7d sớm`, `0d`, `1–3d trễ`, `4–7d trễ`, `8–14d trễ`, `>14d trễ`) và 5 nhóm khoảng cách (`0–50`, `50–200`, `200–500`, `500–1000`, `>1000` km) với biên đóng/mở rõ ràng cho phân tích nghiệp vụ (không bắt buộc rời rạc hóa feature mô hình theo các nhóm này).
3. **DEC-017 — Chuẩn kiểm định thống kê (`Statistical Analysis`):** `alpha = 0.05`, độ tin cậy `95%`, hiệu chỉnh đa kiểm định `Holm-Bonferroni`, báo cáo effect size và kiểm tra giả định; không suy diễn quan hệ nhân quả.
4. **Prediction Cutoff chính thức (`T1`):** `prediction_timestamp = order_approved_at` (thời điểm đơn hàng được xác nhận thanh toán). Dự báo rủi ro khách hàng đưa ra đánh giá thấp (`review_score <= 2`) chỉ sử dụng thông tin thực sự khả dụng tại hoặc trước `T1`.
5. **Target chính thức (`target_low_review`):** `1` nếu `review_score in {1, 2}`, `0` nếu `review_score in {3, 4, 5}`, `NA` nếu thiếu hoặc ngoài miền `[1, 5]`; giữ quy tắc review mới nhất (`selected_review_*`), giữ 96 đơn xung đột review kèm cờ truy vết; không gọi là hoàn trả vật lý thực tế.
6. **Thí nghiệm chính thức (`EXP-PROP-02` / `EXP-02-HISTORICAL-FEATURES`):** Đánh giá giá trị bổ sung của đặc trưng lịch sử người bán (`Seller History`) và tuyến vận chuyển (`Route History`) trong `Feature Set B` so với `Feature Set A` trên cùng quần thể, cùng target, cùng `T1` (`DESIGN_DIRECTION_APPROVED — DETAILED_PROTOCOL_PENDING_STUDENT_CONFIRMATION`).
7. **Yêu cầu bổ sung `W15–W21`:**
   - `W15`: Kiểm tra đầy đủ 3 tệp `18_FILE_MANIFEST.csv`, `19_REQUIREMENTS_COVERAGE.csv`, `20_EDA_ARTIFACT_MANIFEST.csv`.
   - `W16`: Giải thích định lượng tháng giao trễ thấp nhất `2018-06` (`1.16%`, `71/6,096`) bằng Kitagawa so với `2018-05` và toàn giai đoạn ổn định.
   - `W17`: Đính chính diễn giải nhân quả/kết luận vượt bằng chứng từ TASK 03 (Black Friday `2017-11`, quá tải, phí vận chuyển, đa seller, khoảng cách, thời lượng) có lưu lịch sử thay đổi.
   - `W18`: Đối soát số liệu và mẫu số (`multi-seller` & `single-seller` giữa Báo cáo 04 vs 11, ghi rõ tử số/mẫu số/population).
   - `W19`: Chuẩn hóa `data/metadata/hypothesis_registry.csv` (`Test_ID` riêng từng phép kiểm định, kiểm tra riêng danh mục vs giao trễ ở order-level).
   - `W20`: Kiểm toán khả dụng tại `T1` cho toàn bộ `126` cột (`feature_availability_registry_v2.csv`) và kiểm chứng tính snapshot của Olist.
   - `W21`: Kiểm toán Temporal & Point-in-time Leakage (`Truncation Test`, `Future Perturbation Test`, `label_available_at`).
