# 01 — INPUT DATA INTEGRITY & ANALYTICAL FRAMEWORK (TASK 03.1–03.3)

## 1. Kiểm chứng tính toàn vẹn dữ liệu đầu vào
Pipeline TASK 03 xác minh trực tiếp SHA-256 của toàn bộ tệp nguồn (`data/raw_data/`) và dữ liệu đã làm sạch (`data/interim/`) trước khi chạy mọi phân tích (`src/business_analysis/population.py -> verify_task03_inputs()`):
- **Raw Data (`9` CSVs):** Khớp SHA-256 `9/9` tệp (`1,550,922` dòng, `126,186,995` bytes).
- **Interim Data (`12` files):** Khớp SHA-256 `12/12` tệp; tệp chính [clean_orders.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/interim/clean_orders.parquet) có `99,441` dòng × `126` cột (`SHA256: 4736cc5f164d8ed159795b3ef7ce36a511cfb48b2361e9229510bf62d2a7cb36`), khóa chính `order_id` duy nhất 100%.
- **Baseline TASK 02 khớp tuyệt đối:** `delivered = 96,478`, `canceled = 625`, `has_review = 98,673` (`review <= 2 = 14,495`), `missing review = 768`, `eligible_delivery_kpi = 96,447`, `is_late = 6,534` (`6.7747%`).

## 2. Population Registry (W13)
Tất cả `15` quần thể phân tích chuẩn được chuẩn hóa tại [population_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/population_registry.csv):
- `POP_ALL_ORDERS`: `99,441` (`100%`) — tổng sản lượng & cơ cấu trạng thái đơn hàng.
- `POP_DELIVERED`: `96,478` (`97.02%`) — đơn có trạng thái `delivered` (bao gồm `8` đơn thiếu ngày giao thực tế).
- `POP_DELIVERY_KPI`: `96,447` (`96.99%`) — quần thể chuẩn duy nhất cho tỷ lệ giao trễ (chống lỗi chia nhầm cho `99,441`).
- `POP_HAS_REVIEW`: `98,673` (`99.23%`) — đơn có review hợp lệ (không gộp `768` đơn thiếu review).
- `POP_DELIVERY_REVIEW`: `95,801` (`96.34%`) — giao của `POP_DELIVERY_KPI` & `POP_HAS_REVIEW`, dùng cho kiểm định `H01–H03`.
- `POP_STABLE_PERIOD`: `99,092` (`99.65%`) — giai đoạn mặc định `2017-01..2018-08` (`20` tháng đủ mẫu >=500 theo `DEC-012`).

## 3. KPI Registry (30 KPIs) & Quy tắc mẫu số
Danh mục `30` KPI định nghĩa tường minh tử số, mẫu số, xử lý giá trị thiếu và giới hạn tại [kpi_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/kpi_registry.csv), thực thi qua hàm độc lập `compute_kpis()` trong [kpi.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/kpi.py):
- Khi mẫu số `== 0`, hàm trả về `np.nan` thay vì `0%` hoặc lỗi chia cho 0.
- Tỷ lệ tổng hợp luôn tính trên tổng tử số / tổng mẫu số gộp (weighted), không lấy trung bình cộng đơn giản của các tỷ lệ nhóm.
- `review_score <= 2` chỉ được gọi là tín hiệu trải nghiệm tiêu cực đại diện (`proxy`), tuyệt đối không gọi là hoàn trả vật lý thực tế; `total_payment_value` không gọi là doanh thu thuần.
