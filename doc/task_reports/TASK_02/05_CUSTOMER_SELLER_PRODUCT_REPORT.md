# 05 — BÁO CÁO CHUẨN HÓA CUSTOMERS, SELLERS VÀ PRODUCTS (TASK 02.5 & 02.6)

Minh chứng tại [customers_enriched.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/interim/customers_enriched.parquet), [sellers_enriched.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/interim/sellers_enriched.parquet), [products_enriched.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/interim/products_enriched.parquet) và [product_cleaning_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/product_cleaning_summary.csv).

## 1. Customers (`99,441` dòng) và Sellers (`3,095` dòng)
- `customer_id` duy nhất `99,441/99,441`; `customer_unique_id` có `96,096` khách hàng duy nhất.
- `seller_id` duy nhất `3,095/3,095`.
- Cả hai bảng được chuẩn hóa ZIP 5 ký tự, `city_clean`, `state_clean` và `LEFT JOIN` `geolocation_by_zip` (`validate="many_to_one"`). Toàn bộ giá trị `city`/`state` gốc được giữ nguyên, **không** ghi đè từ bảng geolocation.
- Số bản ghi thiếu tọa độ hợp lệ: `279` customers (`0.28%`), `7` sellers (`0.23%`), giữ `NaN` kèm cờ `customer_has_valid_geo` / `seller_has_valid_geo` và cờ chất lượng.

## 2. Products và Category Translation (`32,951` sản phẩm)
- `product_id` duy nhất `32,951/32,951`; nối bảng dịch (`71` danh mục) với `validate="many_to_one"`, bảo toàn đủ `32,951` dòng.
- **Phân tách danh mục thiếu vs thiếu bản dịch:**
  - `missing_category = True`: **`610` sản phẩm** → gán `'unknown'` trong cột phân tích chuẩn hóa (`product_category_clean_pt`, `product_category_clean_en`).
  - `missing_category_translation = True`: **`13` sản phẩm** (thuộc 2 danh mục tiếng Bồ Đào Nha chưa có trong bảng dịch) → **không tự dịch giả**, giữ nguyên tên danh mục gốc trong `product_category_clean_en` kèm cờ riêng.
- **Thuộc tính vật lý:**
  - `zero_weight = True` (`product_weight_g == 0`): **`4` sản phẩm** (giữ nguyên giá trị gốc và gắn cờ).
  - `missing_dimensions = True`: **`2` sản phẩm** thiếu toàn bộ khối lượng và kích thước (`invalid_dimensions = 0`).
  - Tính `product_volume_cm3 = length * width * height` cho **`32,949` sản phẩm** có đủ kích thước hợp lệ (`> 0`).
