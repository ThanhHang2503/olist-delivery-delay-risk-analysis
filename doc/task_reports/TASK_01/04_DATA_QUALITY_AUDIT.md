# 04 — BÁO CÁO KIỂM TOÁN CHẤT LƯỢNG DỮ LIỆU (TASK 01.5)

Chi tiết số liệu đầy đủ nằm tại `artifacts/tables/data_audit/` ([missing_values.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/missing_values.csv), [duplicate_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/duplicate_profile.csv), [invalid_values.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/invalid_values.csv), [statistical_outliers.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/statistical_outliers.csv), [datetime_quality.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/datetime_quality.csv), [order_status_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/order_status_profile.csv)).

## 1. Giá trị thiếu (Missing Values)
- **Bảng `olist_orders_dataset.csv` (`99,441` dòng, `2,980` dòng thiếu ít nhất 1 cột):**
  - `order_approved_at`: thiếu `160` (`0.16%`) — chủ yếu ở đơn `canceled` (`141`), `delivered` (`14`), `created` (`5`).
  - `order_delivered_carrier_date`: thiếu `1,783` (`1.79%`) — chủ yếu đơn chưa giao vận chuyển (`unavailable: 609`, `canceled: 550`, `invoiced: 314`, `processing: 301`, `created: 5`, `approved: 2`, `delivered: 2`).
  - `order_delivered_customer_date`: thiếu `2,965` (`2.98%`) — gồm đơn `shipped` (`1,107`), `canceled` (`619`), `unavailable` (`609`), `invoiced` (`314`), `processing` (`301`), `created` (`5`), `approved` (`2`), và `8` đơn `delivered`.
  - **Ý nghĩa:** Đây là missing có ý nghĩa nghiệp vụ theo vòng đời đơn hàng, **không** tự ý điền median/mean hay xóa bỏ bừa bãi.
- **Bảng `olist_order_reviews_dataset.csv` (`99,224` dòng):** `review_comment_title` thiếu `87,656` (`88.34%`), `review_comment_message` thiếu `58,247` (`58.70%`); các trường `review_id`, `order_id`, `review_score`, timestamps thiếu `0`.
- **Bảng `olist_products_dataset.csv` (`32,951` dòng):** `610` sản phẩm (`1.85%`) thiếu đồng thời `product_category_name`, `product_name_lenght`, `product_description_lenght`, `product_photos_qty`; `2` sản phẩm thiếu `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm`.
- **6 bảng còn lại** (`order_items`, `payments`, `customers`, `sellers`, `geolocation`, `translation`): **0 giá trị thiếu**.

## 2. Trùng lặp (Duplicates)
- **8/9 bảng có `0` dòng trùng hoàn toàn**. Riêng `olist_geolocation_dataset.csv` (`1,000,163` dòng) có **`261,831` dòng trùng hoàn toàn** và nhiều tọa độ lặp trên cùng `geolocation_zip_code_prefix` (`19,015` ZIP duy nhất).
- `olist_order_reviews_dataset.csv`: `0` dòng trùng hoàn toàn, nhưng có `814` bản ghi lặp `review_id` (`789` `review_id` xuất hiện trên nhiều `order_id` với `0` xung đột điểm số) và `547` `order_id` có nhiều hơn 1 bản ghi review.
- `olist_order_items_dataset.csv` (`13,984` dòng phụ thêm trên cùng `order_id`) và `olist_order_payments_dataset.csv` (`4,446` dòng phụ thêm trên cùng `order_id`) là quan hệ **1-N hợp lệ**, không phải lỗi trùng cần xóa.

## 3. Giá trị bất thường (Invalid Values) vs Ngoại lai thống kê (Statistical Outliers)
- **Giá trị không hợp lệ / cần kiểm tra nghiệp vụ (`invalid_values.csv`):**
  - `olist_products_dataset.csv`: `4` sản phẩm có `product_weight_g == 0` (`0.012%`); không có giá trị âm.
  - `olist_order_payments_dataset.csv`: `9` giao dịch có `payment_value == 0` và `2` giao dịch có `payment_installments == 0`; không có giá trị âm.
  - `olist_order_items_dataset.csv`: `0` giá trị `price <= 0` hay `freight_value < 0`; có `383` dòng `freight_value == 0` (`0.34%`, khả năng miễn phí vận chuyển).
  - `olist_order_reviews_dataset.csv`: `0` điểm ngoài miền `[1..5]`; `0` dòng `answer < creation`.
  - `olist_geolocation_dataset.csv`: `0` tọa độ vượt khung Trái Đất `[-90, 90] / [-180, 180]`, nhưng có **`31` bản ghi nằm ngoài khung địa lý Brazil** (`lat in [-34, 6]`, `lng in [-74.5, -28]`) — cần lọc trước khi tính tọa độ đại diện ở TASK 02.
- **Ngoại lai thống kê theo IQR (`statistical_outliers.csv`):**
  - `price`: min `0.85`, median `74.99`, P99 `890.00`, max `6,735.00` (`8,427` IQR outliers — `7.48%`, hợp lệ theo phân phối lệch phải của TMĐT).
  - `freight_value`: median `16.26`, P99 `84.52`, max `409.68` (`12,134` IQR outliers — `10.77%`).
  - `product_weight_g`: median `700 g`, P99 `22,538 g`, max `40,425 g` (`4,551` IQR outliers — `13.81%`).

## 4. Tính hợp lệ thời gian & Trạng thái đơn hàng
- Tỷ lệ chuyển đổi `datetime` thành công ở cả 8 cột thời gian đạt **`100.0%` (`Parse_Success_Rate = 1.0`)**.
- Khoảng thời gian đặt hàng (`order_purchase_timestamp`): từ `2016-09-04 21:15:19` đến `2018-10-17 17:30:18` (`772.84` ngày). Lưu ý `shipping_limit_date` trong `order_items` có giá trị tối đa tới `2020-04-09 22:35:08` (ngoại lai xa so với kỳ mua).
- **Bất thường thứ tự mốc thời gian (`orders`):**
  - `order_delivered_carrier_date < order_approved_at`: **`1,359` đơn (`1.39%`)**.
  - `order_delivered_carrier_date < order_purchase_timestamp`: **`166` đơn (`0.17%`)**.
  - `order_delivered_customer_date < order_delivered_carrier_date`: **`23` đơn (`0.024%`)**.
  - `order_approved_at < order_purchase_timestamp`, `delivered_customer < purchase`, `estimated < purchase`: đều **`0` đơn**.
- **Trạng thái đơn hàng (`order_status_profile.csv`):** `delivered` = `96,478` (`97.02%`), `shipped` = `1,107` (`1.11%`), `canceled` = `625` (`0.63%`), `unavailable` = `609` (`0.61%`), `invoiced` = `314`, `processing` = `301`, `created` = `5`, `approved` = `2`. Đáng chú ý có `6` đơn `canceled` vẫn có `order_delivered_customer_date` và `8` đơn `delivered` bị thiếu `order_delivered_customer_date`.
