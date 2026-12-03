# 03 — BÁO CÁO CHUẨN HÓA SCHEMA VÀ KIỂU DỮ LIỆU (TASK 02.3)

Minh chứng tại [integrated_dataset_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_dataset_schema.json) và [integrated_data_dictionary.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_data_dictionary.csv).

## 1. Chuẩn hóa ID, ZIP và Timestamp
- **ID & khóa (`order_id`, `customer_id`, `customer_unique_id`, `seller_id`, `product_id`, `review_id`):** Giữ nguyên chuỗi định danh gốc, không chuyển đổi thành số định lượng.
- **Mã ZIP (`customer_zip_code_prefix`, `seller_zip_code_prefix`, `geolocation_zip_code_prefix`):** Chuẩn hóa sang chuỗi 5 ký tự có padding số `0` ở đầu (`zfill(5)`), kiểm tra `^\d{5}$`; giá trị thiếu không bị biến thành `"nan"` hay `"00000"`.
- **8 trường Timestamp:** Parse về `datetime64[ns]` đạt `100%` ở các bản ghi có giá trị; giữ nguyên `NaT` với bản ghi thiếu; không tự gán múi giờ và không tự sửa các timestamp có thứ tự bất thường.

## 2. Chuẩn hóa phân loại và đơn vị
- **Phân loại (`city`, `state`, `product_category`, `payment_type`, `order_status`):**
  - `city`, `product_category`, `payment_type`, `order_status`: loại khoảng trắng thừa, chuyển chữ thường (`lower`); giữ nguyên các cột gốc `customer_city`, `customer_state`, `order_status_raw`, `primary_category_original` để truy vết.
  - `state`: loại khoảng trắng thừa, chuẩn hóa chữ in hoa 2 ký tự (`upper`).
- **Đơn vị chuẩn hóa xuyên suốt:**
  - Tiền tệ (`price`, `freight_value`, `payment_value`): `BRL` (không quy đổi sang VND).
  - Khối lượng: `gram`; Kích thước: `cm`; Thể tích ước tính: `cm³`; Khoảng cách ước lượng: `km`; Thời lượng: `hours` / `days` thể hiện rõ trong tên cột.
