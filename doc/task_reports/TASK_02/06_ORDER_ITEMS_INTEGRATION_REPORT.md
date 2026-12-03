# 06 — BÁO CÁO TÍCH HỢP VÀ TỔNG HỢP ORDER ITEMS (TASK 02.7, 02.8, DECISION 02 & W04)

Minh chứng tại [order_item_aggregation_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/order_item_aggregation_summary.csv), `order_items_enriched.parquet`, `order_items_aggregated.parquet`, `order_seller_bridge.parquet`, `order_category_bridge.parquet`.

## 1. Bảng chi tiết `order_items_enriched.parquet` (`112,650` dòng)
- Bảo toàn chính xác **`112,650` mặt hàng** (`45` cột), khóa tổ hợp `(order_id, order_item_id)` duy nhất `100%`.
- **Khoảng cách địa lý ước lượng (Haversine, km):**
  - Tính cho **`112,095` mặt hàng** có đủ tọa độ hợp lệ ở cả hai đầu seller và customer; **`555` mặt hàng** thiếu tọa độ giữ `NaN` kèm `missing_distance_flag = True` (không gán `0`).
  - Ghi nhận đây là **khoảng cách đường chim bay ước lượng**, không phải quãng đường vận chuyển thực tế; có gắn cờ `distance_high_dispersion_flag` khi nguồn ZIP phân tán cao.

## 2. Tổng hợp cấp `order_id` (`98,666` đơn có mặt hàng)
- **Giá trị & Số lượng:** `total_price = 13,591,643.70 BRL`, `total_freight = 2,251,909.54 BRL`, tổng `n_items = 112,650` (khớp tuyệt đối nguồn).
- **Khối lượng & Thể tích:** Khi toàn bộ item trong đơn thiếu khối lượng/thể tích (`valid_weight_item_count == 0` hoặc `valid_volume_item_count == 0`), tổng đầu ra giữ **`NaN`**, kèm các biến đếm `valid_*`, `missing_*`, `zero_weight_item_count` và `*_coverage_rate` để phân biệt tổng quan sát được với tổng đầy đủ.
- **Khoảng cách:** Tính cả `mean_seller_customer_distance_km` (trung bình theo item hợp lệ) và `mean_unique_seller_distance_km` (trung bình theo seller duy nhất trong đơn), **không** cộng dồn khoảng cách thành tổng quãng đường.

## 3. Item đại diện (DECISION 02) và Bảng cầu nối (W04)
- **Quy tắc đại diện:** Chọn item có `price` lớn nhất (hòa chọn `order_item_id` nhỏ nhất); `primary_seller_id` và `primary_category_english` lấy từ cùng item được chọn.
- **Đối chiếu đơn đa nhóm:**
  - `is_multi_seller`: **`1,278` đơn** (khớp 100% baseline TASK 01).
  - `is_multi_raw_category`: **`727` đơn** (khớp 100% baseline TASK 01).
  - `is_multi_category` (tính trên `product_category_clean_en` đã gán `'unknown'`): **`786` đơn** (tăng `59` đơn do các đơn kết hợp giữa 1 sản phẩm có danh mục và 1 sản phẩm thiếu danh mục `'unknown'`).
- **Bảng cầu nối (W04):** Đã tạo `order_seller_bridge.parquet` (**`100,010` dòng**, grain `(order_id, seller_id)`) và `order_category_bridge.parquet` (**`99,470` dòng**, grain `(order_id, product_category_clean_en)`) giúp các task sau phân tích đúng cả nhóm đại diện lẫn nhóm tham gia.
