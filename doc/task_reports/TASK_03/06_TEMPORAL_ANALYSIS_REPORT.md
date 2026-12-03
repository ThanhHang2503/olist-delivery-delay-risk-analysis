# 06 — TEMPORAL ANALYSIS REPORT (TASK 03.7 & DEC-012)

## 1. Toàn cảnh 26 tháng lịch liên tục (`2016-09`..`2018-10`)
- Bảng [monthly_kpis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_kpis.csv) và biểu đồ [monthly_order_volume.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/temporal/monthly_order_volume.png) giữ trọn `26` tháng lịch liên tục, bao gồm tháng trống `2016-11` (`Total_Orders = 0`, `Late_Rate = NaN` chứ không gán `0%`).
- **6 tháng biên bị gắn cờ `Low_Sample_Flag = True` theo `DEC-012` (`Total_Orders < 500` OR `Eligible < 500`):**
  - `2016-09` (`4` đơn, `1` KPI), `2016-10` (`324` đơn, `261` KPI), `2016-11` (`0` đơn), `2016-12` (`1` đơn), `2018-09` (`16` đơn, `0` KPI), `2018-10` (`4` đơn, `0` KPI). Các tháng này được giữ nguyên trong dữ liệu nhưng **không dùng làm tháng đỉnh/đáy đại diện**.

## 2. Giai đoạn ổn định `2017-01`..`2018-08` (`20` tháng đủ mẫu, `n = 99,092` đơn, `96,184` KPI)
Xem [monthly_late_rate_trend.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/temporal/monthly_late_rate_trend.png) và [monthly_change_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_change_summary.csv):
- **Tháng tỷ lệ trễ cao nhất:** **`2018-03`** với `18.96%` (`1,328 / 7,003` đơn trễ; tăng `+4.84 pp` so với `2018-02` `14.13%`), đồng thời đẩy `Low_Review_Rate` lên mức cao nhất `22.80%`.
- **Tháng tỷ lệ trễ thấp nhất:** **`2018-06`** với `1.16%` (`71 / 6,096` đơn trễ), `Low_Review_Rate = 10.78%` (thấp nhất toàn kỳ).
- **Đợt tăng khối lượng mạnh nhất (Black Friday):** **`2017-11`** đạt đỉnh sản lượng toàn bộ dataset (`7,544` đơn, `7,288` KPI), tỷ lệ trễ tăng vọt `+8.23 pp` MoM từ `4.18%` (`2017-10`) lên `12.40%`, kèm `Median_Processing_Hours` tăng từ `55.1h` lên `75.9h` (mức cao nhất trong 20 tháng ổn định!).
- **Đợt tăng tỷ lệ trễ MoM mạnh nhất:** **`2018-02`** (`+8.43 pp`, từ `5.70%` lên `14.13%`), với `Median_Transit_Hours` vọt từ `192.9h` lên `264.6h` (`+71.7h`).
- **Đợt phục hồi MoM mạnh nhất:** **`2018-04`** (`-14.46 pp`, từ `18.96%` giảm mạnh xuống `4.50%`), với `Median_Transit_Hours` giảm `-71.3h` về `165.9h`.

## 3. Xu hướng theo năm & Giới hạn mùa vụ
- Bảng [yearly_kpis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/yearly_kpis.csv): `2017` (`n=43,407` KPI, `5.65%` trễ) vs `2018` (`n=52,777` KPI, `7.73%` trễ — chủ yếu kéo lên bởi Q1-2018).
- **Giới hạn thời gian:** Vì chuỗi đủ mẫu chỉ kéo dài `20` tháng (chưa đủ 2–3 chu kỳ năm trọn vẹn), báo cáo không khẳng định quy luật mùa vụ cố định hàng năm mà nhấn mạnh yêu cầu `Temporal Split` và kiểm tra drift ở TASK 04–05.
- **Độ nhạy theo mốc thời gian:** Đã xuất thêm [monthly_kpis_by_delivery_month.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_kpis_by_delivery_month.csv) và [monthly_kpis_by_review_month.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_kpis_by_review_month.csv) để đối chiếu độ trễ lan sang tháng kế tiếp giữa tháng đặt hàng và tháng giao hàng.
