# 00 — XÁC NHẬN NGHIỆM THU TASK 02 VÀ CÁC QUYẾT ĐỊNH ĐÃ DUYỆT

## 1. Cập nhật trạng thái lộ trình
- `TASK_PRE-00`: `PASS — APPROVED`.
- `TASK_00`: `PASS — APPROVED`.
- `TASK_01`: `PASS — APPROVED`.
- `TASK_02`: `PASS — APPROVED`.
- `TASK_03`: `IN_PROGRESS`.
- `TASK_04` – `TASK_14`: `PENDING`.

## 2. Quyết định kỹ thuật và yêu cầu bổ sung đã duyệt
- **DEC-012 (Approved):** Tháng ít mẫu khi `Total_Orders < 500` **hoặc** `Eligible_Delivery_KPI_Orders < 500` (điều kiện OR); chỉ dùng cảnh báo/trình bày, không xóa tháng ít mẫu và không áp dụng máy móc cho seller/category/city/route.
- **DEC-013 (Approved):** Chuẩn hóa chuỗi thành phố (trim, lowercase, gộp khoảng trắng), giữ cột gốc, không fuzzy merge, phân tích thành phố gắn kèm `(state, city)`.
- **W09–W14 (Approved):**
  - `W09`: Chuẩn hóa lại đúng ánh xạ `Q01–Q28` theo đặc tả gốc, phân tách `Q22–Q28` phụ thuộc mô hình.
  - `W10`: Phân tích độ nhạy khoảng cách với `215` ZIP có độ phân tán tọa độ cao.
  - `W11`: Kiểm soát kích thước mẫu, hiển thị tử số/mẫu số/khoảng tin cậy, tách nhóm ít mẫu khỏi bảng xếp hạng chính.
  - `W12`: Phân biệt nhóm đại diện, nhóm tham gia và phân tích item-level, không đếm trùng đơn.
  - `W13`: Thống nhất tử số, mẫu số, điều kiện đủ dữ liệu qua `Population Registry` và `KPI Registry`.
  - `W14`: Đánh giá thiên lệch dữ liệu (có/thiếu review, delivered/canceled, đủ/không đủ KPI, địa lý, thời gian, 96 đơn xung đột review).

## 3. Tài liệu cập nhật ở TASK 03.0
- Ban hành [PROJECT_REQUIREMENTS_V1.4.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.4.md) (bảo toàn V1.1–V1.3 và báo cáo lịch sử).
- Tạo cấu hình [eda_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/eda_config.yaml).
- Cập nhật [project_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/project_config.yaml), [PROJECT_STATUS.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_STATUS.csv), [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md).
