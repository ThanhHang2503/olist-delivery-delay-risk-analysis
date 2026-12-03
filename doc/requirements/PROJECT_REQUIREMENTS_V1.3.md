# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.3

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (cập nhật Visibility `Public` tại V1.2; bổ sung các quyết định vận hành DECISION 01–04 và W01–W08 sau nghiệm thu TASK 01)**.

> Lưu ý: Bản V1.3 giữ nguyên toàn bộ 18 nhóm yêu cầu và 10 mục A–J đã phê duyệt từ V1.1 và V1.2; không xóa hoặc ghi đè V1.1, V1.2 và báo cáo lịch sử TASK 00–01.

---

## Phụ lục Quyết định vận hành đã phê duyệt (bổ sung cho TASK 02+)

### 1. DECISION 01 — Xử lý nhiều review trên cùng `order_id`
- Giữ bản ghi review mới nhất của mỗi `order_id` theo thứ tự tái lập: `review_creation_date` → `review_answer_timestamp` → `review_id`.
- Giữ đầy đủ dữ liệu review chi tiết; không tự lấy trung bình `review_score`.
- Gắn cờ: `has_multi_review`, `has_review_score_conflict`, `has_review_binary_conflict`.
- Không loại bỏ 96 đơn xung đột nhãn nhị phân khỏi dataset tích hợp; dùng cho phân tích độ nhạy ở `TASK 09`.

### 2. DECISION 02 — Đơn hàng nhiều người bán / nhiều danh mục
- Chọn item có `price` cao nhất (hòa chọn `order_item_id` nhỏ nhất) làm item đại diện; `primary_seller_id` và `primary_category` phải lấy từ cùng item đại diện đó.
- Gắn cờ `is_multi_seller` và `is_multi_category`.
- Giữ bảng chi tiết `order_items_enriched` và các bảng cầu nối `order_seller_bridge`, `order_category_bridge` để phân tích toàn bộ seller/category mà không bỏ sót.

### 3. DECISION 03 — Phạm vi đơn hàng trong dataset tích hợp
- Giữ đầy đủ toàn bộ `99,441` đơn hàng từ `olist_orders_dataset.csv`.
- Không xóa đơn hủy, đơn thiếu review, đơn chưa giao hoặc đơn có bất thường chất lượng; sử dụng cờ chất lượng và cờ đủ điều kiện phân tích để tách nhóm.
- Tập huấn luyện mô hình chính chỉ được xác định tại `TASK 04` (theo định hướng đơn `delivered` và có review hợp lệ).

### 4. DECISION 04 — Phạm vi thời gian
- Giữ toàn bộ dữ liệu từ `09/2016` đến `10/2018`; gắn cờ tháng biên/ít mẫu.
- Cấu hình giai đoạn hoạt động ổn định mặc định của Dashboard Streamlit (`TASK 11`): **`2017-01` đến `2018-08`** (cho phép chuyển sang toàn bộ thời gian).

### 5. Yêu cầu bổ sung W01–W08
- **W01:** Khử trùng `geolocation` trước khi tính tọa độ đại diện (`median`).
- **W02:** Không xem thời lượng âm là thời lượng hợp lệ.
- **W03:** Đơn thiếu ngày giao không được mặc định `is_late = 0`.
- **W04:** Giữ dữ liệu chi tiết cho đơn đa seller/category.
- **W05:** Đối chiếu đầy đủ 19 câu hỏi TASK 01 với 28 câu hỏi nghiệp vụ (`Q01–Q28`).
- **W06:** Kiểm tra và thống nhất tổng dung lượng dataset chính xác (`126,186,995` bytes).
- **W07:** Kiểm soát rò rỉ dữ liệu (`Data Leakage`) cho tất cả cờ review và kết quả giao hàng.
- **W08:** Chạy lại toàn bộ pipeline kiểm toán TASK 01 ở chế độ offline và đối chiếu kết quả mà không ghi đè báo cáo lịch sử.
