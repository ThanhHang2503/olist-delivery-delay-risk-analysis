# 09 — KẾ HOẠCH TÍCH HỢP VÀ LÀM SẠCH DỮ LIỆU CHO TASK 02 (TASK 01.10)

Bảng quy tắc JOIN từng bước được lưu tại [integration_plan.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integration_plan.csv).

## 1. Bảng trung tâm và nguyên tắc đích
- **Bảng trung tâm:** `olist_orders_dataset.csv` (`99,441` dòng, `order_id` duy nhất `100%`, không null).
- **Lý do chọn:** Mọi bảng giao dịch (`order_items`, `order_payments`, `order_reviews`) và bảng khách hàng (`customers`) đều liên kết 100% về `orders`; tổng hợp mọi nguồn về cấp `order_id` đảm bảo đầu ra tối đa 1 dòng/đơn hàng.

## 2. Phương án xử lý các bảng có quan hệ 1-N / N-M

### 2.1. Tổng hợp `olist_geolocation_dataset.csv` (`1,000,163` dòng -> `~19,015` ZIP prefix)
- Tuyệt đối **không** JOIN thô vì gây nhân bản bùng nổ (`max = 1,146` tọa độ/ZIP).
- **Quy trình đề xuất ở TASK 02:**
  1. Chuẩn hóa ZIP prefix thành chuỗi 5 ký tự (`zfill(5)`).
  2. Loại bỏ `31` tọa độ ngoài khung địa lý Brazil (`lat` ngoài `[-34, 6]` hoặc `lng` ngoài `[-74.5, -28]`).
  3. Lấy `median(geolocation_lat)`, `median(geolocation_lng)` và giá trị phổ biến nhất (`mode`) cho `city`/`state` theo từng `geolocation_zip_code_prefix` (giúp kháng nhiễu với `219` ZIP có độ phân tán cao).
  4. Khoảng cách Haversine tính từ tọa độ đại diện chỉ ghi nhận là **khoảng cách ước lượng**, không phải quãng đường vận chuyển thực.

### 2.2. Tổng hợp `olist_order_items_dataset.csv` (`112,650` dòng -> `98,666` đơn có item)
- Trước khi groupby `order_id`, `LEFT JOIN` `products` (kèm `category_translation`) và `sellers` vào `order_items` (`validate='many_to_one'`).
- **Tổng hợp về cấp `order_id`:**
  - `n_items`, `n_distinct_products`, `n_distinct_sellers`, `n_distinct_categories`.
  - `total_price = sum(price)`, `total_freight = sum(freight_value)`, `max_item_price`, `min_shipping_limit_date`, `max_shipping_limit_date`.
  - `total_product_weight_g`, `total_product_volume_cm3` (với quy tắc xử lý rõ ràng giá trị `0`/thiếu).
- **Xử lý `1,278` đơn nhiều seller và `727` đơn nhiều danh mục (cần người dùng duyệt quy tắc):**
  - Đề xuất gắn cờ `is_multi_seller`, `is_multi_category`; với thông tin đại diện (ví dụ `primary_seller_id`, `primary_category_english`), đề xuất chọn theo **item có giá trị (`price`) cao nhất** (nếu hòa chọn item đầu tiên theo `order_item_id`), đồng thời lưu biến số lượng seller/category để phân tích riêng hoặc làm đặc trưng.

### 2.3. Tổng hợp `olist_order_payments_dataset.csv` (`103,886` dòng -> `99,440` đơn có payment)
- Tổng hợp theo `order_id`: `total_payment_value = sum(payment_value)`, `payment_count = count(payment_sequential)`, `max_payment_installments`, `primary_payment_type` (theo `payment_value` lớn nhất), cờ dùng nhiều phương thức (`is_multi_payment_type`) và cờ `has_voucher`.

### 2.4. Xử lý đa đánh giá ở `olist_order_reviews_dataset.csv` (`99,224` dòng -> `98,673` đơn có review)
- Có `547` đơn nhiều hơn 1 review (`202` khác điểm, `96` xung đột nhãn nhị phân `<=2` vs `>2`).
- **Đề xuất (cần người dùng duyệt):** Giữ bản ghi đánh giá mới nhất theo `(review_creation_date, review_answer_timestamp, review_id)` để phản ánh trải nghiệm cuối cùng của khách hàng, đồng thời lưu 2 cờ `has_multi_review` và `has_review_binary_conflict` để tách kiểm định độ nhạy ở TASK 09. `768` đơn không có review giữ nhãn thiếu (`has_review=0`) để xử lý riêng.

## 3. Kế hoạch làm sạch dữ liệu ở TASK 02
1. **Ép kiểu dữ liệu:** Chuyển 8 cột timestamp sang `datetime64[ns]`; ép mã ZIP 5 ký tự; chuẩn hóa chuỗi tên thành phố (`lower`, bỏ khoảng trắng dư, chuẩn hóa dấu nếu cần đối chiếu).
2. **Xử lý thiếu có kiểm soát:** Không xóa đơn hủy (`625`) và đơn thiếu review (`768`), tạo cờ phân loại rõ để tách riêng theo từng bài toán; sản phẩm thiếu danh mục (`610`) gán `'unknown'`; `13` sản phẩm (2 danh mục) chưa có bản dịch giữ tên gốc hoặc ánh xạ bổ sung có ghi chú.
3. **Đánh dấu bất thường (flagging, không tự ý xóa mù quáng):** Gắn cờ `1,359` đơn `carrier < approved`, `166` đơn `carrier < purchase`, `23` đơn `customer < carrier`, `4` sản phẩm `weight == 0`, `9` thanh toán `value == 0`, `2` thanh toán `installments == 0`, và chuẩn hóa cách tính `delivery_delay_days` theo ngày lịch (`.dt.normalize()`).

## 4. Các quyết định cần người dùng phê duyệt trước TASK 02
1. **Quy tắc chọn bản ghi khi 1 đơn hàng có nhiều review (`547` đơn, `96` xung đột nhị phân):** Giữ đánh giá mới nhất theo thời gian + gắn cờ xung đột (khuyến nghị), hay giữ đánh giá đầu tiên, hay loại bỏ `96` đơn xung đột khỏi tập huấn luyện?
2. **Quy tắc chọn người bán / danh mục đại diện cho đơn đa seller (`1,278` đơn) và đa danh mục (`727` đơn):** Chọn theo mặt hàng có `price` lớn nhất (khuyến nghị) + gắn cờ `is_multi_seller`/`is_multi_category`, hay tách riêng?
3. **Phạm vi đơn hàng đưa vào tập phân tích chính:** Giữ toàn bộ `99,441` đơn trong `data/interim/` với cờ `order_status` và `has_review`, sau đó ở TASK 04 tách riêng tập `delivered & has_review` cho mô hình chính và phân tích riêng đơn `canceled` (`625`) / thiếu review (`768`).
4. **Cửa sổ thời gian:** Có giữ toàn bộ giai đoạn `2016-09` – `2018-10` trong `data/interim/` và chỉ chú thích các tháng biên ít mẫu khi phân tích chuỗi thời gian hay không?
