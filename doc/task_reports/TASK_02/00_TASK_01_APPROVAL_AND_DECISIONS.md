# 00 — XÁC NHẬN NGHIỆM THU TASK 01 VÀ CÁC QUYẾT ĐỊNH ĐÃ DUYỆT

## 1. Xác nhận trạng thái các task
- `TASK_PRE-00`: `PASS — APPROVED`.
- `TASK_00`: `PASS — APPROVED`.
- `TASK_01`: `PASS — APPROVED`.
- `TASK_02`: `IN_PROGRESS`.
- `TASK_03` – `TASK_14`: `PENDING`.

## 2. Bốn quyết định vận hành đã được người dùng phê duyệt (DECISION 01–04)
1. **DECISION 01 — Xử lý nhiều review (`547` đơn):** Giữ bản ghi mới nhất theo thứ tự tái lập (`review_creation_date`, `review_answer_timestamp`, `review_id`); giữ chi tiết review; gắn cờ đa review, khác biệt điểm và xung đột nhãn nhị phân (`96` đơn); không tự lấy trung bình và không loại bỏ khỏi dataset tích hợp.
2. **DECISION 02 — Đơn đa seller/category:** Chọn item có `price` cao nhất (hòa chọn `order_item_id` nhỏ nhất) làm item đại diện; lấy `primary_seller_id` và `primary_category` từ cùng item; gắn cờ `is_multi_seller` và `is_multi_category`; giữ đầy đủ bảng chi tiết và bảng cầu nối (`order_seller_bridge`, `order_category_bridge`).
3. **DECISION 03 — Phạm vi đơn hàng:** Giữ toàn bộ `99,441` đơn hàng từ `olist_orders_dataset.csv`; không xóa đơn hủy, thiếu review, chưa giao hoặc bất thường chất lượng; sử dụng cờ chất lượng/đủ điều kiện phân tích để phân tách nhóm.
4. **DECISION 04 — Phạm vi thời gian:** Giữ toàn bộ giai đoạn `09/2016–10/2018`, gắn cờ tháng biên/ít mẫu; cấu hình giai đoạn hoạt động ổn định mặc định của Dashboard là `2017-01` đến `2018-08`.

## 3. Tám yêu cầu bổ sung W01–W08 đã phê duyệt
- `W01`: Khử trùng `geolocation` trước khi tính tọa độ đại diện (`median`).
- `W02`: Không xem thời lượng âm là thời lượng hợp lệ.
- `W03`: Đơn thiếu ngày giao không được mặc định `is_late = 0`.
- `W04`: Giữ dữ liệu chi tiết cho đơn đa seller/category.
- `W05`: Đối chiếu 19 câu hỏi TASK 01 với 28 câu hỏi nghiệp vụ (`Q01–Q28`).
- `W06`: Kiểm tra và thống nhất tổng dung lượng dataset (`126,186,995` bytes).
- `W07`: Kiểm soát rò rỉ dữ liệu đối với toàn bộ cờ review và kết quả giao hàng.
- `W08`: Chạy lại toàn bộ pipeline kiểm toán TASK 01 ở chế độ offline vào thư mục đối chiếu riêng.

## 4. Tài liệu đã cập nhật tại TASK 02.0
- Ban hành [PROJECT_REQUIREMENTS_V1.3.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.3.md) (giữ nguyên V1.1 và V1.2).
- Tạo [data_integration_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/data_integration_config.yaml).
- Cập nhật [project_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/project_config.yaml), [PROJECT_STATUS.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_STATUS.csv), [REQUIREMENTS_TRACEABILITY_MATRIX.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.csv), [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md).
