# 05 — BÁO CÁO KIỂM TRA KHÓA VÀ QUAN HỆ DỮ LIỆU (TASK 01.6)

Minh chứng chi tiết tại [primary_key_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/primary_key_audit.csv), [foreign_key_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/foreign_key_audit.csv), [relationship_cardinality.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/relationship_cardinality.csv), [dataset_erd.mmd](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/dataset_erd.mmd) và hình [dataset_erd.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/data_audit/dataset_erd.png).

## 1. Kết quả kiểm tra Primary Key và Candidate Key

- **Các bảng có PK duy nhất tuyệt đối (`Is_Unique_NonNull = True`):**
  - `olist_orders_dataset.csv`: `order_id` (`99,441` duy nhất / `99,441` dòng).
  - `olist_order_items_dataset.csv`: `(order_id, order_item_id)` (`112,650 / 112,650`).
  - `olist_order_payments_dataset.csv`: `(order_id, payment_sequential)` (`103,886 / 103,886`).
  - `olist_customers_dataset.csv`: `customer_id` (`99,441 / 99,441`); trong khi `customer_unique_id` có `96,096` giá trị duy nhất (`3,345` lượt mua lặp lại).
  - `olist_sellers_dataset.csv`: `seller_id` (`3,095 / 3,095`).
  - `olist_products_dataset.csv`: `product_id` (`32,951 / 32,951`).
  - `product_category_name_translation.csv`: `product_category_name` (`71 / 71`).
- **Các bảng có khóa ứng viên KHÔNG duy nhất (`Is_Unique_NonNull = False`):**
  - `olist_order_reviews_dataset.csv`: `review_id` chỉ có `98,410` giá trị duy nhất trên `99,224` dòng (`814` dòng trùng `review_id`), và `order_id` có `98,673` giá trị duy nhất (`551` dòng phụ thuộc về `547` đơn có nhiều review). Cặp tổ hợp `(review_id, order_id)` duy nhất hoàn toàn (`99,224 / 99,224`).
  - `olist_geolocation_dataset.csv`: `geolocation_zip_code_prefix` chỉ có `19,015` giá trị duy nhất trên `1,000,163` dòng (tối đa `1,146` tọa độ/ZIP, trung vị `29` tọa độ/ZIP, `219` ZIP có độ phân tán `std > 0.5` độ). Ngay cả cặp `(zip, lat, lng)` vẫn lặp `280,009` dòng.

## 2. Kết quả kiểm tra Foreign Key & Cardinality (9 quan hệ)

| Quan hệ | Khớp khóa (%) | Khóa không khớp | Cardinality | Nguy cơ nhân bản |
|---|---:|---:|---|---|
| `Orders -> Customers` (`customer_id`) | 100.00% | 0 | `1:1` | Thấp |
| `Order Items -> Orders` (`order_id`) | 100.00% | 0 | `N:1` (`98,666` đơn có item) | **CAO** nếu JOIN thô |
| `Order Items -> Products` (`product_id`) | 100.00% | 0 | `N:1` | Thấp (từ bảng items) |
| `Order Items -> Sellers` (`seller_id`) | 100.00% | 0 | `N:1` | Thấp (từ bảng items) |
| `Payments -> Orders` (`order_id`) | 100.00% | 0 | `N:1` (`99,440` đơn có payment) | **CAO** nếu JOIN thô |
| `Reviews -> Orders` (`order_id`) | 100.00% | 0 | `N:1` (`547` đơn đa review) | **TRUNG BÌNH-CAO** nếu JOIN thô |
| `Customers -> Geolocation` (`zip_prefix`) | 99.72% dòng | 278 dòng (157 ZIP) | `N:M` | **CỰC KỲ NGHIÊM TRỌNG (CRITICAL)** |
| `Sellers -> Geolocation` (`zip_prefix`) | 99.77% dòng | 7 dòng (7 ZIP) | `N:M` | **CỰC KỲ NGHIÊM TRỌNG (CRITICAL)** |
| `Products -> Category Translation` | 99.96% (không null) | 13 sản phẩm (2 danh mục) + 610 null | `N:1` | Thấp |

- **Cảnh báo tích hợp cho TASK 02:** Tuyệt đối **không** JOIN trực tiếp bảng `geolocation`, `order_items`, `order_payments` hoặc `order_reviews` thô vào `orders`; bắt buộc tổng hợp/khử trùng từng bảng về khóa duy nhất trước khi `LEFT JOIN` có kiểm tra `validate`.
