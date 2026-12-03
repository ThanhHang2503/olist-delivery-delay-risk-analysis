# 03 — UNIVARIATE ANALYSIS REPORT (TASK 03.5)

## 1. Phân bố đơn biến các chỉ số giao hàng & thời lượng
- **Trạng thái đơn hàng (`POP_ALL_ORDERS = 99,441`):** Bảng [delivery_status_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/delivery_status_summary.csv) cho thấy nhóm chưa hoàn tất giao (`shipped` `69.67%` review thấp, `canceled` `76.86%`, `unavailable` `84.87%`, `invoiced` `82.85%`, `processing` `92.88%`) có tỷ lệ review thấp cao hơn rất nhiều so với `delivered` (`12.81%`).
- **Số ngày giao trễ (`POP_DELIVERY_KPI = 96,447`):** Bảng [delivery_delay_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/delivery_delay_distribution.csv) và biểu đồ [delivery_delay_histogram.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/delivery/delivery_delay_histogram.png):
  - `88,621` đơn (`91.89%`) giao **sớm** (`delivery_delay_days < 0`), trong đó phần lớn sớm `> 7` ngày (`71,280` đơn, `73.91%`).
  - `1,292` đơn (`1.34%`) giao **đúng ngày hẹn** (`delivery_delay_days == 0`).
  - `6,534` đơn (`6.7747%`, 95% Wilson CI `[6.62%, 6.94%]`) giao **trễ** (`is_late == 1`): gồm `1,870` đơn trễ nhẹ `1–3` ngày, `1,802` đơn trễ vừa `4–7` ngày, `1,478` đơn trễ nặng `8–14` ngày, và `1,384` đơn trễ nghiêm trọng `> 14` ngày.
  - Trên `6,534` đơn trễ: Mean `10.62` ngày, Median `7.0` ngày, P90 `22.0` ngày, P95 `31.0` ngày — phân phối đuôi dài rất rõ.

## 2. Đặc điểm nổi bật & ngoại lai các biến hậu cần
- Bảng [processing_time_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/processing_time_summary.csv) và [transit_time_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/transit_time_summary.csv) cho thấy:
  - Thời gian xử lý (`processing_time_hours`) tập trung dưới 4 ngày (Median `53.0h`, P95 `213.4h`), nhưng có đuôi dài tới `3,018.6h`.
  - Thời gian vận chuyển (`transit_time_hours`) chiếm phần lớn tổng thời gian giao hàng (Median `170.4h` trong tổng `245.2h`), chịu tác động mạnh từ địa lý liên bang Brazil.
- Mọi biến tiền tệ, khối lượng, khoảng cách và thời lượng đều được khuyến nghị dùng thống kê phi tham số (Median/IQR) hoặc biến đổi scale phù hợp khi dựng mô hình tại TASK 04–05 (`Recommended_Scale` trong [distribution_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/distribution_summary.csv)).
