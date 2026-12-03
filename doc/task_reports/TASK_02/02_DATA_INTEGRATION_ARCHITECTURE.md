# 02 — KIẾN TRÚC TÍCH HỢP VÀ HỢP ĐỒNG DỮ LIỆU (TASK 02.2)

Cấu hình tập trung: [data_integration_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/data_integration_config.yaml).
Hợp đồng dữ liệu: [integrated_data_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_data_contract.yaml).

## 1. Kiến trúc và Grain từng bảng trong luồng xử lý
1. **`olist_geolocation_dataset.csv` (`1,000,163` dòng)** → khử trùng & lọc tọa độ ngoài khung Brazil → **`geolocation_by_zip.parquet` (`19,015` dòng, grain: `zip_code_prefix`)**.
2. **`olist_customers_dataset.csv` (`99,441`)** + `geolocation_by_zip` (`many_to_one`) → **`customers_enriched.parquet` (`99,441`, grain: `customer_id`)**.
3. **`olist_sellers_dataset.csv` (`3,095`)** + `geolocation_by_zip` (`many_to_one`) → **`sellers_enriched.parquet` (`3,095`, grain: `seller_id`)**.
4. **`olist_products_dataset.csv` (`32,951`)** + `product_category_name_translation.csv` (`many_to_one`) → **`products_enriched.parquet` (`32,951`, grain: `product_id`)**.
5. **`olist_order_items_dataset.csv` (`112,650`)** + `products_enriched` + `sellers_enriched` + `orders/customers` → **`order_items_enriched.parquet` (`112,650`, grain: `(order_id, order_item_id)`)**, **`order_seller_bridge.parquet` (`100,010`)**, **`order_category_bridge.parquet` (`99,470`)**, và **`order_items_aggregated.parquet` (`98,666`, grain: `order_id`)**.
6. **`olist_order_payments_dataset.csv` (`103,886`)** → **`order_payments_aggregated.parquet` (`99,440`, grain: `order_id`)**.
7. **`olist_order_reviews_dataset.csv` (`99,224`)** → **`order_reviews_selected.parquet` (`98,673`, grain: `order_id`)**.
8. **`olist_orders_dataset.csv` (`99,441`, bảng trung tâm)** `LEFT JOIN` tuần tự các bảng cấp `order_id` (`validate="one_to_one"`) → **`clean_orders.parquet` & `clean_orders.csv` (`99,441` dòng, `126` cột, grain: `order_id`)**.

## 2. Quy tắc kiểm soát JOIN và Data Contract
- Mọi bước ghép vào bảng trung tâm bắt buộc sử dụng `LEFT JOIN` và `merge(..., validate="one_to_one")`, cấm hoàn toàn `many_to_many` ở cấp đơn hàng.
- Sau mỗi bước kiểm tra: `Output_Rows == 99,441`, `Duplicate_Order_IDs == 0`, không mất và không sinh thêm `order_id`.
- Dữ liệu thiếu nghiệp vụ (`NaN`/`NaT`) được giữ nguyên; các cờ rò rỉ dữ liệu được kiểm soát trong `feature_availability_registry.csv`.
