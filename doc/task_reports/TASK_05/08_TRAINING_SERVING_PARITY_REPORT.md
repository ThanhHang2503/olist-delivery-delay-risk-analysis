# 08 — TRAINING–SERVING PARITY REPORT (TASK 05.10 / `W27`)

Xem bảng kết quả đối chiếu từng trường tại [training_serving_parity_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/training_serving_parity_results.csv), bản đồ 93 cột tại [training_serving_feature_mapping.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/training_serving_feature_mapping.csv), hợp đồng tại [inference_feature_contract_v2.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/inference_feature_contract_v2.yaml), [raw_input_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/raw_input_schema.json), [batch_inference_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/batch_inference_schema.json) và [12_training_serving_parity_workflow.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/12_training_serving_parity_workflow.png).

## 1. Kiến trúc Single-Source Shared Logic (`src/inference/`)

Để khắc phục hạn chế của bản V1 (chỉ liệt kê 8 trường bắt buộc + 6 trường tùy chọn chưa tái tạo trọn vẹn `min/max/mean_item_price`, `n_distinct_*`, `sellers_hist_max/min/mean`), TASK 05 đã xây dựng hệ thống suy diễn dùng chung logic với offline:
- [input_validation.py](file:///D:/olist-delivery-delay-risk-analysis/src/inference/input_validation.py): Kiểm tra cấu trúc payload `Order + Items + Payments`, chặn tuyệt đối 15 trường hậu giao hàng/review (`FORBIDDEN_INFERENCE_FIELDS`), **tuyệt đối không điền giá trị giả** (không gán `n_distinct_products = n_items`, không gán `min=max=mean_price`, không gán distance thiếu thành `0`, không điền tỷ lệ trễ trung bình sàn cho seller mới).
- [feature_builder.py](file:///D:/olist-delivery-delay-risk-analysis/src/inference/feature_builder.py): Thực thi chính xác logic `aggregators.py` + `compute_base_features` (`src/feature_engineering/base_features.py`).
- [historical_lookup.py](file:///D:/olist-delivery-delay-risk-analysis/src/inference/historical_lookup.py): Tái sử dụng `_asof_prefix_lookup` hỗ trợ cả đơn một seller lẫn đơn nhiều seller (`sellers_hist_*`) đúng quy tắc `< T1`.

## 2. Kết quả Parity Test trên `11` đơn đại diện từ `Nominal Train` (không dùng Test)

| Tên kịch bản kiểm tra | `order_id` | Số cột kiểm tra | Số cột khớp | Sai lệch | Trạng thái |
|---|---|---:|---:|---:|---|
| `Single_Item_Single_Seller` | `157ec3dc3f38cdbd2706bd216edfe8fb` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Multi_Item_Single_Seller` | `bfbd0f9bdef84302105ad712db648a6c` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Multi_Seller_Order` | `14b01335f19b97fce1437168032ae388` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Seller_Cold_Start` | `1ff217aa612f6cd7c4255c9bfe931c8b` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Seller_Thin_History_1_to_4` | `ec7a019261fce44180373d45b442d78f` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Seller_Sufficient_History_GE_5` | `9980c5519e01cc5a1c1c35bd247bb499` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Route_Cold_Start` | `cd3b8574c82b42fc8129f6d502690c3e` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Missing_Distance` | `6d5e1e480d92f1bde5e9eb187fa388d5` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Missing_Weight` | `85f8ad45e067abd694b627859fa57453` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Multi_Payment_Type_With_Voucher` | `5204d67853f827d1ee32810bf8f2d6c2` | `93` | `93` | `0` | **`PARITY_PASS`** |
| `Unknown_Category` | `0a0837a5eee9e7a9ce2b1fa831944d27` | `93` | `93` | `0` | **`PARITY_PASS`** |

- **Tỷ lệ khớp toàn bộ 93/93 đặc trưng (giá trị, dtype, missing mask, thứ tự cột):** **`100%` (`PARITY_PASS`)**.
- **Hợp đồng Batch CSV cho TASK 11 (`batch_inference_schema.json`):** Hỗ trợ 2 chế độ an toàn: (1) Gói đa bảng `(orders.csv, order_items.csv, order_payments.csv)` chuẩn xác cho giỏ đa item/thanh toán; hoặc (2) CSV cấp đơn đã tổng hợp đầy đủ 16 cột bắt buộc + các cột tùy chọn không bịa đặt.
