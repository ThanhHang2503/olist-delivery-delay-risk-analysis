# 08 — GEOGRAPHIC & DELIVERY ROUTE ANALYSIS REPORT (TASK 03.9, DEC-013 & W10)

## 1. Phân tích cấp bang khách hàng (`customer_state_analysis.csv` & FIG-08)
Trên `POP_DELIVERY_KPI` (`n = 96,447`):
- **SP (trung tâm tập trung người bán lớn nhất):** `40,480` đơn KPI (`41.98%` tổng đơn), `1,820` đơn trễ → tỷ lệ trễ `4.50%`, `Low_Review_Rate = 12.64%`, khoảng cách trung vị `162.4 km`.
- **Các bang khối lượng lớn nhưng trễ cao:**
  - `RJ`: `12,349` đơn KPI, `1,495` đơn trễ (`12.11%`), `Low_Review_Rate = 20.69%`, khoảng cách trung vị `393.9 km`.
  - `BA`: `3,256` đơn KPI, `396` đơn trễ (`12.16%`), `Low_Review_Rate = 18.89%`, khoảng cách trung vị `1,423.8 km`.
  - `ES`: `1,995` đơn KPI, `214` đơn trễ (`10.73%`), khoảng cách trung vị `762.0 km`.
  - `SC`: `3,544` đơn KPI, `291` đơn trễ (`8.21%`).
  - `MG`: `11,349` đơn KPI, `519` đơn trễ (`4.57%`) — nhưng tăng vọt lên `20.44%` trong đỉnh `2018-03`.
- **Bang ngoài SP vs SP (`H07`):** Ngoài SP (`8.42%`) cao hơn SP (`4.50%`) tới `+3.93 pp` (`RR = 1.87x`).

## 2. Cấp thành phố (`customer_city_analysis.csv` & DEC-013)
Tuân thủ tuyệt đối `DEC-013`: chuẩn hóa khoảng trắng/chữ thường, **không dùng fuzzy matching**, và luôn phân tích bằng khóa ghép `(customer_state_clean, customer_city_clean)` (`4,310` cặp thành phố-bang). Thành phố `< 30` đơn được gắn cờ `Low_Sample_Flag = True` để không xếp hạng sai do nhiễu.

## 3. Tuyến vận chuyển (`delivery_route_analysis.csv` & FIG-09)
- **Liên bang (`Inter-state`, `n = 61,641`):** `4,970` đơn trễ (`8.06%`).
- **Nội bang (`Intra-state`, `n = 34,562`):** `1,563` đơn trễ (`4.52%`) → chênh lệch `+3.54 pp` (`RR = 1.79x`, `H04` Holm `p < 1e-16`).
- **Hỗn hợp đa người bán (`Mixed`, `n = 244`):** `1` đơn trễ (`0.41%`).

## 4. Khoảng cách Haversine & Độ nhạy Geolocation W10 (`distance_analysis.csv`, `geolocation_sensitivity.csv` & FIG-10)
- Tỷ lệ trễ tăng đơn điệu qua các nấc khoảng cách: `0–50 km` (`4.42%`), `50–200 km` (`4.63%`), `200–500 km` (`6.42%`), `500–1,000 km` (`7.12%`), `> 1,000 km` (`10.41%`).
- **Kiểm tra độ nhạy `W10` (loại bỏ `215` ZIP có độ phân tán tọa độ `> 0.5°`):**
  - `Scope A` (tất cả `112,095` items có khoảng cách): Median `431.71 km`, `Spearman(dist, freight) = 0.6320`, `Spearman(dist, transit) = 0.6152`, Median `late items = 529.08 km` vs `on-time = 425.25 km`.
  - `Scope B` (loại high-dispersion ZIP, `111,379` items): Median `430.51 km`, `Spearman(dist, freight) = 0.6325`, `Spearman(dist, transit) = 0.6161`, Median `late items = 528.22 km` vs `on-time = 424.36 km`.
  - **Kết luận:** Kết luận khoảng cách hoàn toàn vững chắc; khoảng cách Haversine giữa centroid ZIP là khoảng cách đường chim bay ước lượng (không gọi là quãng đường bộ thực tế), và đơn thiếu tọa độ luôn giữ `NaN`.
