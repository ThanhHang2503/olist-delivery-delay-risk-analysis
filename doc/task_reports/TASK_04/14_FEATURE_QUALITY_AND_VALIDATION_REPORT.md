# 14 — FEATURE QUALITY AND VALIDATION REPORT (TASK 04.14)

Xem bảng thống kê đầy đủ tại [feature_quality_report.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_quality_report.csv), [feature_missing_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_missing_profile.csv), [feature_cardinality_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_cardinality_profile.csv) và biểu đồ [feature_availability_and_cold_start.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/feature_engineering/feature_availability_and_cold_start.png).

## 1. Tổng hợp chất lượng kỹ thuật trên `93` đặc trưng

Kiểm tra toàn diện trên toàn bộ `94,472` bản ghi của `Feature Set B` (`66` đặc trưng cơ sở tại `T1` dùng chung với `Feature Set A` + `27` đặc trưng lịch sử Point-in-Time):
- **Giá trị vô hạn (`Inf` / `-Inf`):** `0` trên toàn bộ `93/93` đặc trưng (`Inf_Count = 0`).
- **Đặc trưng hằng số (`Is_Constant = True`):** `0` cột (`93/93` đều có ít nhất `2` giá trị phân biệt).
- **Trạng thái kiểm định chất lượng (`Quality_Status`):** `93/93` đạt `PASS`.

## 2. Hồ sơ giá trị thiếu (Missing Profile)

Các giá trị thiếu đều xuất phát đúng từ nghiệp vụ hoặc trạng thái cold-start lịch sử trước `T1` (chưa thực hiện imputation để tránh rò rỉ thống kê trước bước chia Train/Val/Test ở TASK 05):

| Nhóm đặc trưng có missing | Missing_Count | Tỷ lệ (%) | Nguyên nhân nghiệp vụ |
|---|---:|---:|---|
| `seller_hist_late_rate`, `seller_hist_mean_delay_days`, `seller_hist_mean_delivery_hours` | `5,008` | `5.3010%` | Đơn cold-start của người bán chính (chưa có đơn hoàn tất giao trước `T1`) |
| `sellers_hist_mean_late_rate`, `sellers_hist_min_late_rate`, `sellers_hist_max_late_rate` | `4,953` | `5.2428%` | Không có người bán nào trong giỏ có đơn hoàn tất giao trước `T1` |
| `route_hist_late_rate`, `route_hist_mean_delay_days`, `route_hist_mean_delivery_hours` | `726` | `0.7685%` | Tuyến tiểu bang chưa có lịch sử giao hoàn tất trước `T1` |
| `distance_x_weight_kg` | `485` | `0.5134%` | Thiếu khoảng cách địa lý hoặc thiếu trọng lượng sản phẩm |
| `primary_seller_distance_km`, `min/max/mean_seller_customer_distance_km`, `distance_x_freight`, `promised_days_per_100km` | `469` | `0.4964%` | Thiếu tọa độ geolocation hợp lệ từ bảng gốc |
| `freight_per_kg` | `22` | `0.0233%` | Thiếu trọng lượng hoặc trọng lượng bằng `0` (`6` đơn bằng `0`) |
| `total_product_weight_g`, `max_product_weight_g`, `weight_per_item`, `total_product_volume_cm3`, `max_product_volume_cm3`, `volume_per_item` | `16` | `0.0169%` | Sản phẩm thiếu thông tin khối lượng/kích thước trong `olist_products_dataset` |
| `total_payment_value`, `max_payment_installments` | `1` | `0.0011%` | Thiếu bản ghi thanh toán tương ứng |
| `68` đặc trưng còn lại | `0` | `0.0000%` | Đầy đủ `94,472/94,472` |

## 3. Phân tích Cardinality & Near-Constant Flags

- **Các biến phân loại (`Categorical`, `5` cột):**
  - `route_pair`: `408` tuyến, top `SP -> SP` (`31.87%`, `High_Cardinality_Flag_Gt_50 = True`).
  - `primary_category_english`: `74` danh mục, top `bed_bath_table` (`9.48%`, `High_Cardinality_Flag_Gt_50 = True`).
  - `customer_state_clean`: `27` bang, top `SP` (`42.02%`, `False`).
  - `primary_seller_state`: `22` bang, top `SP` (`70.89%`, `False`).
  - `primary_payment_type`: `5` phương thức, top `credit_card` (`75.53%`, `False`).
- **Biến cờ gần hằng số (`Near_Constant_99_5pct = True`, `8` cờ chất lượng dữ liệu):** `weight_coverage_rate`, `volume_coverage_rate`, `has_complete_weight`, `has_complete_volume`, `missing_weight_flag`, `missing_volume_flag`, `missing_distance_flag`, `customer_has_valid_geo`, `customer_geo_high_dispersion` — được giữ lại để kiểm soát thiên lệch thiếu dữ liệu và đánh giá sensitivity ở TASK 05–09.
