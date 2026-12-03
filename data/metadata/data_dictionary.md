# DATA DICTIONARY — BRAZILIAN E-COMMERCE PUBLIC DATASET BY OLIST

- Tổng số bảng: **9**
- Tổng số cột được kiểm kê: **52**
- Lưu ý: Phân loại `Prediction_Availability` là phân loại sơ bộ phục vụ kiểm soát Data Leakage tại `TASK 04`; chưa chốt tập đặc trưng cuối cùng tại `TASK 01`.

## Quy ước thời điểm xuất hiện dữ liệu
1. `AVAILABLE_AT_PURCHASE`: Có tại thời điểm đặt hàng.
2. `AVAILABLE_AFTER_APPROVAL`: Xuất hiện sau khi xác nhận thanh toán.
3. `AVAILABLE_AFTER_HANDOFF`: Xuất hiện sau khi bàn giao vận chuyển.
4. `AVAILABLE_AFTER_DELIVERY`: Chỉ xuất hiện sau khi giao hàng.
5. `AVAILABLE_AFTER_REVIEW`: Chỉ xuất hiện sau khi khách hàng đánh giá.
6. `STATIC_REFERENCE`: Thông tin tham chiếu tương đối ổn định.
7. `UNKNOWN`: Chưa đủ căn cứ xác định.

## Bảng `olist_orders_dataset.csv` (8 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `order_id` | `str` | `string` | 0 (0.00%) | 99,441 | PK | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã định danh duy nhất của đơn hàng |
| `customer_id` | `str` | `string` | 0 (0.00%) | 99,441 | FK -> customers.customer_id | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã khách hàng gắn theo từng đơn hàng |
| `order_status` | `str` | `string` | 0 (0.00%) | 8 | Attribute | `AVAILABLE_AFTER_DELIVERY` | `HIGH_FOR_EARLY_PREDICTION` | Trạng thái cuối cùng ghi nhận của đơn hàng |
| `order_purchase_timestamp` | `str` | `datetime64[ns]` | 0 (0.00%) | 98,875 | Time Index | `AVAILABLE_AT_PURCHASE` | `NONE` | Thời điểm khách hàng đặt đơn |
| `order_approved_at` | `str` | `datetime64[ns]` | 160 (0.16%) | 90,733 | Event Time | `AVAILABLE_AFTER_APPROVAL` | `CONDITIONAL_ON_CUTOFF` | Thời điểm thanh toán được phê duyệt |
| `order_delivered_carrier_date` | `str` | `datetime64[ns]` | 1,783 (1.79%) | 81,018 | Event Time | `AVAILABLE_AFTER_HANDOFF` | `CONDITIONAL_ON_CUTOFF` | Thời điểm bàn giao cho đơn vị vận chuyển |
| `order_delivered_customer_date` | `str` | `datetime64[ns]` | 2,965 (2.98%) | 95,664 | Event Time | `AVAILABLE_AFTER_DELIVERY` | `CRITICAL_FOR_EARLY_PREDICTION` | Thời điểm khách hàng thực nhận hàng |
| `order_estimated_delivery_date` | `str` | `datetime64[ns]` | 0 (0.00%) | 459 | Event Time | `AVAILABLE_AT_PURCHASE` | `NONE` | Ngày giao hàng dự kiến hiển thị khi mua |

## Bảng `olist_order_items_dataset.csv` (7 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `order_id` | `str` | `string` | 0 (0.00%) | 98,666 | PK_Part + FK -> orders.order_id | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã đơn hàng chứa mặt hàng |
| `order_item_id` | `int64` | `int64` | 0 (0.00%) | 21 | PK_Part | `AVAILABLE_AT_PURCHASE` | `NONE` | Số thứ tự mặt hàng trong đơn |
| `product_id` | `str` | `string` | 0 (0.00%) | 32,951 | FK -> products.product_id | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã sản phẩm |
| `seller_id` | `str` | `string` | 0 (0.00%) | 3,095 | FK -> sellers.seller_id | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã người bán |
| `shipping_limit_date` | `str` | `datetime64[ns]` | 0 (0.00%) | 93,318 | Deadline | `AVAILABLE_AT_PURCHASE` | `NONE` | Hạn chót người bán phải bàn giao cho hãng vận chuyển |
| `price` | `float64` | `float64` | 0 (0.00%) | 5,968 | Numeric | `AVAILABLE_AT_PURCHASE` | `NONE` | Giá bán của từng mặt hàng |
| `freight_value` | `float64` | `float64` | 0 (0.00%) | 6,999 | Numeric | `AVAILABLE_AT_PURCHASE` | `NONE` | Phí vận chuyển phân bổ cho mặt hàng |

## Bảng `olist_order_payments_dataset.csv` (5 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `order_id` | `str` | `string` | 0 (0.00%) | 99,440 | PK_Part + FK -> orders.order_id | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã đơn hàng được thanh toán |
| `payment_sequential` | `int64` | `int64` | 0 (0.00%) | 29 | PK_Part | `AVAILABLE_AT_PURCHASE` | `NONE` | Số thứ tự giao dịch thanh toán trong đơn |
| `payment_type` | `str` | `string` | 0 (0.00%) | 5 | Attribute | `AVAILABLE_AT_PURCHASE` | `NONE` | Phương thức thanh toán (credit_card, boleto, voucher...) |
| `payment_installments` | `int64` | `int64` | 0 (0.00%) | 24 | Numeric | `AVAILABLE_AT_PURCHASE` | `NONE` | Số kỳ trả góp |
| `payment_value` | `float64` | `float64` | 0 (0.00%) | 29,077 | Numeric | `AVAILABLE_AT_PURCHASE` | `NONE` | Số tiền của giao dịch thanh toán |

## Bảng `olist_order_reviews_dataset.csv` (7 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `review_id` | `str` | `string` | 0 (0.00%) | 98,410 | Candidate PK | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_SIDE` | Mã đánh giá |
| `order_id` | `str` | `string` | 0 (0.00%) | 98,673 | FK -> orders.order_id | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_SIDE` | Mã đơn hàng được đánh giá |
| `review_score` | `int64` | `int64` | 0 (0.00%) | 5 | Target Source | `AVAILABLE_AFTER_REVIEW` | `TARGET_VARIABLE` | Điểm đánh giá 1-5 sao |
| `review_comment_title` | `str` | `string` | 87,656 (88.34%) | 4,527 | Attribute | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Tiêu đề bình luận của khách |
| `review_comment_message` | `str` | `string` | 58,247 (58.70%) | 36,159 | Attribute | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Nội dung bình luận của khách |
| `review_creation_date` | `str` | `datetime64[ns]` | 0 (0.00%) | 636 | Event Time | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Ngày gửi khảo sát đánh giá |
| `review_answer_timestamp` | `str` | `datetime64[ns]` | 0 (0.00%) | 98,248 | Event Time | `AVAILABLE_AFTER_REVIEW` | `CRITICAL_TARGET_LEAKAGE` | Thời điểm khách hàng trả lời đánh giá |

## Bảng `olist_customers_dataset.csv` (5 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `customer_id` | `str` | `string` | 0 (0.00%) | 99,441 | PK | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã khách hàng cấp đơn hàng |
| `customer_unique_id` | `str` | `string` | 0 (0.00%) | 96,096 | Business Key | `AVAILABLE_AT_PURCHASE` | `NONE` | Mã định danh khách hàng thực tế qua nhiều đơn |
| `customer_zip_code_prefix` | `int64` | `string` | 0 (0.00%) | 14,994 | FK -> geolocation | `AVAILABLE_AT_PURCHASE` | `NONE` | 5 chữ số đầu mã bưu chính khách hàng |
| `customer_city` | `str` | `string` | 0 (0.00%) | 4,119 | Attribute | `AVAILABLE_AT_PURCHASE` | `NONE` | Thành phố khách hàng |
| `customer_state` | `str` | `string` | 0 (0.00%) | 27 | Attribute | `AVAILABLE_AT_PURCHASE` | `NONE` | Bang khách hàng (2 ký tự) |

## Bảng `olist_sellers_dataset.csv` (4 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `seller_id` | `str` | `string` | 0 (0.00%) | 3,095 | PK | `STATIC_REFERENCE` | `NONE` | Mã người bán duy nhất |
| `seller_zip_code_prefix` | `int64` | `string` | 0 (0.00%) | 2,246 | FK -> geolocation | `STATIC_REFERENCE` | `NONE` | 5 chữ số đầu mã bưu chính người bán |
| `seller_city` | `str` | `string` | 0 (0.00%) | 611 | Attribute | `STATIC_REFERENCE` | `NONE` | Thành phố người bán |
| `seller_state` | `str` | `string` | 0 (0.00%) | 23 | Attribute | `STATIC_REFERENCE` | `NONE` | Bang người bán |

## Bảng `olist_products_dataset.csv` (9 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `product_id` | `str` | `string` | 0 (0.00%) | 32,951 | PK | `STATIC_REFERENCE` | `NONE` | Mã sản phẩm duy nhất |
| `product_category_name` | `str` | `string` | 610 (1.85%) | 73 | FK -> translation | `STATIC_REFERENCE` | `NONE` | Tên danh mục sản phẩm (tiếng Bồ Đào Nha) |
| `product_name_lenght` | `float64` | `float64` | 610 (1.85%) | 66 | Numeric | `STATIC_REFERENCE` | `NONE` | Độ dài tên sản phẩm (giữ nguyên tên cột gốc 'lenght') |
| `product_description_lenght` | `float64` | `float64` | 610 (1.85%) | 2,960 | Numeric | `STATIC_REFERENCE` | `NONE` | Độ dài mô tả sản phẩm |
| `product_photos_qty` | `float64` | `float64` | 610 (1.85%) | 19 | Numeric | `STATIC_REFERENCE` | `NONE` | Số ảnh minh họa sản phẩm |
| `product_weight_g` | `float64` | `float64` | 2 (0.01%) | 2,204 | Numeric | `STATIC_REFERENCE` | `NONE` | Khối lượng sản phẩm |
| `product_length_cm` | `float64` | `float64` | 2 (0.01%) | 99 | Numeric | `STATIC_REFERENCE` | `NONE` | Chiều dài kiện sản phẩm |
| `product_height_cm` | `float64` | `float64` | 2 (0.01%) | 102 | Numeric | `STATIC_REFERENCE` | `NONE` | Chiều cao kiện sản phẩm |
| `product_width_cm` | `float64` | `float64` | 2 (0.01%) | 95 | Numeric | `STATIC_REFERENCE` | `NONE` | Chiều rộng kiện sản phẩm |

## Bảng `olist_geolocation_dataset.csv` (5 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `geolocation_zip_code_prefix` | `int64` | `string` | 0 (0.00%) | 19,015 | Non-unique Lookup Key | `STATIC_REFERENCE` | `NONE` | 5 chữ số đầu mã bưu chính |
| `geolocation_lat` | `float64` | `float64` | 0 (0.00%) | 717,372 | Numeric | `STATIC_REFERENCE` | `NONE` | Vĩ độ |
| `geolocation_lng` | `float64` | `float64` | 0 (0.00%) | 717,615 | Numeric | `STATIC_REFERENCE` | `NONE` | Kinh độ |
| `geolocation_city` | `str` | `string` | 0 (0.00%) | 8,011 | Attribute | `STATIC_REFERENCE` | `NONE` | Tên thành phố theo ZIP |
| `geolocation_state` | `str` | `string` | 0 (0.00%) | 27 | Attribute | `STATIC_REFERENCE` | `NONE` | Tên bang theo ZIP |

## Bảng `product_category_name_translation.csv` (2 cột)

| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |
|---|---|---|---:|---:|---|---|---|---|
| `product_category_name` | `str` | `string` | 0 (0.00%) | 71 | PK | `STATIC_REFERENCE` | `NONE` | Tên danh mục tiếng Bồ Đào Nha |
| `product_category_name_english` | `str` | `string` | 0 (0.00%) | 71 | Attribute | `STATIC_REFERENCE` | `NONE` | Tên danh mục tiếng Anh |
