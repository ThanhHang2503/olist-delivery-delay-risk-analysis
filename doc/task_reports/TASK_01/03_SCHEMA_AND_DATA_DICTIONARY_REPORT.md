# 03 — BÁO CÁO SCHEMA VÀ DATA DICTIONARY (TASK 01.4 & 01.5)

## 1. Tổng quan cấu trúc dữ liệu
- Đã kiểm tra tự động toàn bộ **9 bảng** với tổng cộng **52 cột** (`schema_profile.csv` khớp 100% với `data_dictionary.csv`).
- Không có tên cột trùng lặp, không có cột toàn giá trị thiếu (`All_Null = False`) và không có cột chỉ có một giá trị duy nhất (`Single_Value = False`).
- Chi tiết đầy đủ từng cột xem tại [data_dictionary.md](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/data_dictionary.md), [data_dictionary.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/data_dictionary.csv) và [schema_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/schema_profile.csv).

## 2. Lưu ý về kiểu dữ liệu thực tế vs kỳ vọng
- Các trường thời gian (`order_purchase_timestamp`, `order_approved_at`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `order_estimated_delivery_date`, `shipping_limit_date`, `review_creation_date`, `review_answer_timestamp`) khi đọc mặc định từ CSV có kiểu chuỗi (`str`), cần chuyển sang `datetime64[ns]` ở TASK 02.
- Các trường mã bưu chính (`customer_zip_code_prefix`, `seller_zip_code_prefix`, `geolocation_zip_code_prefix`) được pandas suy luận là `int64` khi đọc mặc định; ở TASK 02 cần ép kiểu chuỗi 5 ký tự có padding số `0` ở đầu (`zfill(5)`) để tránh mất số `0` đầu mã ZIP Brazil.
- Hai cột trong `olist_products_dataset.csv` giữ nguyên chính tả gốc của Olist: `product_name_lenght` và `product_description_lenght`.

## 3. Phân nhóm các trường quan trọng và nguy cơ Data Leakage (Sơ bộ cho TASK 04)

| Nhóm thời điểm xuất hiện | Các trường tiêu biểu | Rủi ro Data Leakage với dự báo sớm |
|---|---|---|
| `AVAILABLE_AT_PURCHASE` | `order_purchase_timestamp`, `order_estimated_delivery_date`, `price`, `freight_value`, `shipping_limit_date`, `payment_type`, `payment_installments`, `payment_value`, `customer_state`, `customer_zip_code_prefix` | Thấp (hợp lệ tại thời điểm đặt hàng; lưu ý các thống kê tổng hợp seller/customer nếu tính phải chỉ dùng quá khứ) |
| `STATIC_REFERENCE` | Thuộc tính sản phẩm (`product_weight_g`, kích thước, `product_category_name`), `seller_state`, tọa độ `geolocation` | Thấp (thuộc tính tĩnh; cần kiểm tra tính chất cập nhật sản phẩm nếu có) |
| `AVAILABLE_AFTER_APPROVAL` | `order_approved_at` | Phụ thuộc điểm cắt dự báo (cutoff) chọn tại TASK 04 |
| `AVAILABLE_AFTER_HANDOFF` | `order_delivered_carrier_date` | Rò rỉ nếu cutoff trước thời điểm bàn giao vận chuyển |
| `AVAILABLE_AFTER_DELIVERY` | `order_delivered_customer_date`, `order_status` | **NGUY HIỂM CAO:** Cấm tuyệt đối đưa vào mô hình dự báo sớm trước khi giao hàng hoàn tất |
| `AVAILABLE_AFTER_REVIEW` | `review_score` (Target), `review_comment_title`, `review_comment_message`, `review_creation_date`, `review_answer_timestamp` | **RÒ RỈ NHÃN TUYỆT ĐỐI:** Cấm dùng làm biến đầu vào cho mọi mô hình |

> Không chốt danh sách feature cuối cùng tại TASK 01; thời điểm dự báo và bộ đặc trưng hợp lệ sẽ được xác định chính thức tại **TASK 04**.
