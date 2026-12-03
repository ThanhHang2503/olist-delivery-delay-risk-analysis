# 07 — BÁO CÁO TỔNG HỢP PAYMENTS (TASK 02.9)

Minh chứng tại [payment_aggregation_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/payment_aggregation_summary.csv) và `data/interim/order_payments_aggregated.parquet`.

## 1. Kiểm tra và tổng hợp cấp `order_id`
- Nguồn `olist_order_payments_dataset.csv`: **`103,886` giao dịch** thuộc **`99,440` đơn hàng** duy nhất, khóa `(order_id, payment_sequential)` duy nhất `100%`.
- Tổng giá trị thanh toán: **`16,008,872.12 BRL`** (đối soát khớp `0.0` sai lệch sau khi tích hợp vào `clean_orders`).
- Số đơn có >1 dòng giao dịch thanh toán (`payment_count > 1`): **`2,961` đơn**; số đơn dùng >1 phương thức (`is_multi_payment_type = True`): **`2,246` đơn**; số đơn có dùng voucher (`has_voucher = True`): **`3,866` đơn**.
- Phương thức đại diện (`primary_payment_type`): chọn theo giao dịch có `payment_value` lớn nhất (hòa chọn `payment_sequential` nhỏ nhất).

## 2. Xử lý các trường hợp đặc biệt và đơn thiếu payment
- Giữ nguyên và gắn cờ đếm cho **`9` giao dịch có `payment_value == 0`** và **`2` giao dịch có `payment_installments == 0`**.
- Đối với **`1` đơn hàng không có bản ghi thanh toán** (`has_payment_record = False`): đặt `payment_count = 0` và giữ nguyên **`total_payment_value = NaN`** (không gán `0`, không suy diễn khách chưa thanh toán).
- Cột `payment_vs_order_value_diff` được tính để ghi nhận chênh lệch giữa `total_payment_value` và `total_price + total_freight` mà **không** tự ý điều chỉnh số tiền gốc.
