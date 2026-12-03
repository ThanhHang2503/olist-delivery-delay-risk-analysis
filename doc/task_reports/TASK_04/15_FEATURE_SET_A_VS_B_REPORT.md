# 15 — FEATURE SET A VS FEATURE SET B COMPARISON REPORT (TASK 04.15)

Xem bảng đối chiếu chi tiết tại [feature_set_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_set_comparison.csv), [feature_group_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_group_registry.csv), [feature_set_a_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_set_a_schema.json) và [feature_set_b_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_set_b_schema.json).

## 1. Đối soát cấu trúc & căn chỉnh bản ghi

| Thuộc tính | `Feature Set A` | `Feature Set B` | Kết quả kiểm chứng |
|---|---:|---:|---|
| Đường dẫn Parquet | [feature_set_a.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_a.parquet) | [feature_set_b.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_b.parquet) | Đã đối soát SHA-256 |
| Số dòng (`order_id`) | `94,472` | `94,472` | `Match_Verified = True` |
| Thứ tự & định danh `order_id` | Khớp 1-1 | Khớp 1-1 | `Match_Verified = True` |
| Tổng số cột Parquet (gồm `order_id`) | `67` | `94` | `order_id` + features |
| Tổng số đặc trưng mô hình | `66` | `93` | `Match_Verified = True` |
| Số đặc trưng cơ sở dùng chung | `66` | `66` | Giá trị trùng khớp 100% |
| Số đặc trưng lịch sử Point-in-Time | `0` | `27` | `16` Seller + `11` Route |

## 2. Phân bổ `10` nhóm đặc trưng (`feature_group_registry.csv`)

| Mã nhóm | Tên nhóm đặc trưng | Tập sử dụng | Số cột |
|---|---|---|---:|
| `GRP_TIME_T0_T1` | Time Features (`T0` & `T1`, lịch tuần/giờ, `approval_time_hours`, sin/cos) | `Feature_Set_A; Feature_Set_B` | `13` |
| `GRP_PROMISED_SLA` | Promised Delivery Window (`estimated_delivery_window_days`, remaining SLA at `T1`) | `Feature_Set_A; Feature_Set_B` | `3` |
| `GRP_COMPLEXITY` | Order Basket Complexity (`n_items`, distinct products/sellers/categories, flags) | `Feature_Set_A; Feature_Set_B` | `6` |
| `GRP_VALUE_FREIGHT` | Price & Freight Features (`total_price`, `total_freight`, `freight_ratio`, per-item) | `Feature_Set_A; Feature_Set_B` | `9` |
| `GRP_PAYMENT_T1` | Payment Features (`total_payment_value`, `payment_count`, `installments`, voucher) | `Feature_Set_A; Feature_Set_B` | `7` |
| `GRP_PRODUCT_PHYS` | Product Physical & Category (weight, volume, category, missing/coverage flags) | `Feature_Set_A; Feature_Set_B` | `14` |
| `GRP_GEO_ROUTE` | Geography & Haversine Distance (states, `route_pair`, interstate, Haversine km) | `Feature_Set_A; Feature_Set_B` | `12` |
| `GRP_INTERACTIONS` | Domain Interactions (`distance_x_weight_kg`, `distance_x_freight`, ...) | `Feature_Set_A; Feature_Set_B` | `2` |
| `GRP_SELLER_HIST` | Historical Seller Features (strict `< T1`, window `30d/90d`, multi-seller & cold-start) | `Feature_Set_B` | `16` |
| `GRP_ROUTE_HIST` | Historical Route Features (strict `< T1`, window `30d/90d`, cold-start & low-sample) | `Feature_Set_B` | `11` |

> **Lưu ý kiểm toán tỷ lệ interaction:** Trong `base_features.py`, `66` đặc trưng cơ sở gồm `GRP_TIME_T0_T1` (`13`), `GRP_PROMISED_SLA` (`3`), `GRP_COMPLEXITY` (`6`), `GRP_VALUE_FREIGHT` (`9`), `GRP_PAYMENT_T1` (`7`), `GRP_PRODUCT_PHYS` (`14`), `GRP_GEO_ROUTE` (`12`), `GRP_INTERACTIONS` (`2`: `distance_x_weight_kg`, `distance_x_freight`; trong khi `freight_per_kg`, `weight_per_item`, `volume_per_item`, `promised_days_per_100km` được phân loại theo nhóm giá/sản phẩm/địa lý tương ứng). Cộng chính xác `66` + `27` = `93`.
