# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.4

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1, V1.2 Visibility `Public`, V1.3 `DECISION 01–04` & `W01–W08`, và V1.4 bổ sung `DEC-012`, `DEC-013`, `W09–W14` sau nghiệm thu TASK 02)**.

> Lưu ý: Bản V1.4 giữ nguyên toàn bộ 18 nhóm yêu cầu cốt lõi và bảo toàn nguyên vẹn các bản V1.1, V1.2, V1.3 cùng báo cáo lịch sử TASK 00–02.

---

## Phụ lục Quyết định vận hành bổ sung từ TASK 03

### 1. DEC-012 — Ngưỡng xác định tháng ít mẫu
- Một tháng bị gắn cờ ít mẫu (`low_sample_period_flag`) khi thỏa điều kiện **OR**:
  - `Total_Orders < 500`, **hoặc**
  - `Eligible_Delivery_KPI_Orders < 500`.
- Dùng để cảnh báo, đánh giá độ tin cậy và trình bày kết quả theo tháng; không tự động xóa tháng ít mẫu khỏi dataset và không áp dụng máy móc ngưỡng `500` cho seller, category, city hay route.

### 2. DEC-013 — Chuẩn hóa tên thành phố
- Chuẩn hóa khoảng trắng và kiểu chữ (`trim`, `lowercase`, gộp khoảng trắng lặp), giữ cột gốc để truy vết.
- Không dùng fuzzy matching để tự động gộp địa danh gần giống; khi phân tích cấp thành phố phải kết hợp khóa `(state, city)`.

### 3. Yêu cầu bổ sung W09–W14 đã được duyệt
- **W09 — Ánh xạ câu hỏi nghiệp vụ:** Rà soát và chuẩn hóa đúng nội dung `Q01–Q28` theo đặc tả gốc, tách riêng `Q22–Q28` ở trạng thái phụ thuộc mô hình (`PENDING_MODEL`).
- **W10 — Độ tin cậy Geolocation:** Đánh giá độ nhạy giữa tập toàn bộ khoảng cách hợp lệ và tập loại bỏ `215` ZIP có độ phân tán tọa độ cao.
- **W11 — Kích thước mẫu:** Không xếp hạng nhóm quá ít đơn như kết quả chắc chắn; luôn hiển thị tử số, mẫu số, khoảng tin cậy và cờ ít mẫu.
- **W12 — Đơn đa seller/category:** Phân biệt rõ phân tích theo nhóm đại diện (không trùng đơn), nhóm tham gia (qua bridge) và cấp item.
- **W13 — Phạm vi KPI:** Thống nhất Population Registry và KPI Registry (tử số, mẫu số, điều kiện đủ dữ liệu, bộ lọc).
- **W14 — Thiên lệch dữ liệu:** Phân tích định lượng chênh lệch giữa các quần thể (có/thiếu review, delivered/canceled, đủ/thiếu điều kiện KPI, thời gian, địa lý và độ nhạy 96 đơn xung đột review).
