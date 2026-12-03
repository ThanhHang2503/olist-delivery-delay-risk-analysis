# 09 — BÁO CÁO KIỂM TRA JOIN VÀ ĐỐI SOÁT DỮ LIỆU (TASK 02.11 & 02.19)

Minh chứng chi tiết tại [join_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/join_audit.csv), [order_population_reconciliation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/order_population_reconciliation.csv) và [numerical_reconciliation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/numerical_reconciliation.csv).

## 1. Thống kê từng bước JOIN (`validate="one_to_one"`)

| Step_ID | Left_Table | Right_Table | Join_Key | Left_Rows | Right_Rows | Output_Rows | Matched | Unmatched | Dup_Order_IDs | Status |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| `JOIN_01` | `olist_orders_dataset` | `customers_enriched` | `customer_id` | 99,441 | 99,441 | 99,441 | 99,441 | 0 | 0 | PASS |
| `JOIN_02` | `orders_customers` | `order_items_aggregated` | `order_id` | 99,441 | 98,666 | 99,441 | 98,666 | 775 | 0 | PASS |
| `JOIN_03` | `orders_cust_items` | `order_payments_aggregated` | `order_id` | 99,441 | 99,440 | 99,441 | 99,440 | 1 | 0 | PASS |
| `JOIN_04` | `orders_cust_items_pay` | `order_reviews_selected` | `order_id` | 99,441 | 98,673 | 99,441 | 98,673 | 768 | 0 | PASS |

## 2. Kết quả đối soát quần thể `99,441` đơn hàng và số học
- **Quần thể đơn hàng:** `Total = 99,441`, `Unique order_id = 99,441`, `Delivered = 96,478`, `Canceled = 625`, `Có item = 98,666`, `Có payment = 99,440`, `Có review = 98,673` — **sai lệch = `0` (`PASS`)**.
- **Số học mặt hàng, thanh toán và đánh giá:**
  - `sum(n_items) = 112,650`, `order_items_enriched = 112,650` (`Diff = 0`).
  - `sum(total_price) = 13,591,643.70 BRL` (`Abs_Diff = 0.0`).
  - `sum(total_freight) = 2,251,909.54 BRL` (`Abs_Diff = 0.0`).
  - `sum(payment_count) = 103,886`, `sum(total_payment_value) = 16,008,872.12 BRL` (`Abs_Diff = 0.0`).
  - `sum(review_count) = 99,224` (`Diff = 0`).
