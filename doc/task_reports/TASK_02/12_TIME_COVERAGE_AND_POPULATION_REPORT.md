# 12 — BÁO CÁO ĐỘ BAO PHỦ THỜI GIAN VÀ QUẦN THỂ (TASK 02.15 & DECISION 04)

Minh chứng tại [monthly_data_coverage.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/monthly_data_coverage.csv).

## 1. Phạm vi thời gian liên tục (`26` tháng lịch từ `2016-09` đến `2018-10`)
- Thực hiện **DECISION 04**: Giữ toàn bộ `99,441` đơn hàng từ `2016-09-04` đến `2018-10-17`, **không** loại bỏ các tháng biên và thể hiện đầy đủ cả tháng **`2016-11` có `0` đơn** (`Delivery_Data_Coverage = NaN`, không biến thành 0% giao trễ).
- **Các tháng biên / ít mẫu (`Boundary_Period_Flag = True`, `Low_Sample_Flag = True`, ngưỡng `< 500` đơn hoặc `< 500` đơn KPI giao hàng):**
  - `2016-09`: `4` đơn (`1` KPI).
  - `2016-10`: `324` đơn (`261` KPI).
  - `2016-11`: `0` đơn (`0` KPI).
  - `2016-12`: `1` đơn (`1` KPI).
  - `2018-09`: `16` đơn (`15` canceled, `0` KPI).
  - `2018-10`: `4` đơn (`4` canceled, `0` KPI).
- **Giai đoạn hoạt động ổn định mặc định của Dashboard (`Stable_Period_Flag = True`, cấu hình trong `configs/data_integration_config.yaml`):**
  - Từ **`2017-01` đến `2018-08`** (`20` tháng liên tiếp, mỗi tháng `800–7,544` đơn và `749–7,288` đơn đủ điều kiện KPI giao hàng, độ bao phủ KPI giao hàng `92.75%–98.85%`).
  - Việc đánh dấu giai đoạn mặc định Dashboard không tự động loại dữ liệu khỏi tập huấn luyện (sẽ chốt ở `TASK 04–05`).
