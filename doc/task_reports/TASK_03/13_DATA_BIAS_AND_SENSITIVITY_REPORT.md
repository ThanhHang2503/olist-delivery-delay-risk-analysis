# 13 — DATA BIAS & SENSITIVITY ANALYSIS REPORT (TASK 03.13, 03.15 & W14)

Xem đầy đủ các bảng kiểm tra thiên lệch chọn mẫu và phân tích độ nhạy đa chiều tại `artifacts/tables/eda/` và biểu đồ [population_bias_comparison.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/sensitivity/population_bias_comparison.png).

## 1. Phân tích thiên lệch chọn mẫu (W14)
1. **Thiên lệch thiếu review (`review_availability_bias.csv`):**
   - `Has review` (`n = 98,673`): tỷ lệ giao trễ `6.66%`, tỷ lệ hủy `0.61%`, giá item trung bình `137.53 BRL`.
   - `Missing review` (`n = 768`): tỷ lệ giao trễ vọt lên **`23.68%`** (trên `646` đơn delivered có `153` đơn trễ), tỷ lệ hủy **`2.60%`**, giá item trung bình `166.49 BRL`. → **Minh chứng:** việc thiếu review không hoàn toàn ngẫu nhiên; nếu tự gán `missing review = tích cực (>2)` sẽ làm méo nghiêm trọng tỷ lệ đánh giá thấp và tỷ lệ trễ!
2. **Thiên lệch điều kiện KPI giao hàng (`delivery_eligibility_bias.csv`):**
   - `Eligible for Delivery KPI` (`n = 96,447`): tỷ lệ đánh giá thấp `12.80%`.
   - `Excluded from Delivery KPI` (`n = 2,994`): tỷ lệ đánh giá thấp lên tới **`77.79%`** (gồm `625` đơn `canceled` `76.86%`, `609` `unavailable` `84.87%`, `1,729` `shipped/processing/invoiced` `76.29%`, và `31` đơn `delivered` ngoại lệ/thiếu ngày `38.71%`). → Cần báo cáo tách riêng nhóm chưa giao hoàn tất khỏi bài toán trễ hẹn giao hàng.
3. **Thiên lệch thời gian (`temporal_coverage_bias.csv`):** `20` tháng ổn định (`99,092` đơn) chiếm `99.65%`, còn `6` tháng biên (`349` đơn) chiếm `0.35%`.
4. **Thiên lệch địa lý (`geographic_coverage_bias.csv`):** `98,176` đơn có khoảng cách hợp lệ vs `1,265` đơn thiếu tọa độ ZIP.

## 2. Phân tích độ nhạy 8 chiều (`review_conflict_sensitivity.csv` & `business_sensitivity_summary.csv`)
| Mã kiểm tra | Chiều nhạy cảm | Baseline | Biến thể kiểm tra | Tác động | Kết luận |
|---|---|---|---|---|---|
| `SENS_01` | Calendar Day vs Exact Timestamp | `6.7747%` (`96,447`) | Timestamp `>0s`: `8.1143%` (`+1,292` đơn giao cùng ngày dự kiến sau `00:00:00`) | `+1.34 pp` (chỉ do quy ước `00:00:00`) | **Vững** |
| `SENS_02` | Xử lý `96` đơn xung đột nhị phân multi-review | `14.6899%` (`98,673`) | Bounds `[14.6312%, 14.7284%]`; loại `96` đơn: `14.6454%` | Max spread **`0.10 pp`** | **Vững** |
| `SENS_03` | Loại các tháng biên `2016`, `2018-09..10` (`W02/DEC-012`) | `6.7747%` | Stable `2017-01..2018-08`: `6.7901%` | `+0.02 pp` | **Vững** |
| `SENS_04` | Loại `215` ZIP phân tán cao / outlier `>3,500 km` (`W10`) | `6.7615%`, med `433.9 km` | Excl high-disp: `6.7521%`; Excl `>3,500 km`: `6.7615%` | `-0.009 pp` / `0.000 pp` | **Vững** |
| `SENS_05` | Chỉ dùng đơn đủ `100% weight/volume` (`W12`) | `6.7747%` | Complete weight/vol (`96,431`): `6.7758%` | `+0.0011 pp` | **Vững** |
| `SENS_06` | Mốc thời gian `Purchase` vs `Delivered` month | Cohort đặt hàng | Tháng giao thực tế phản ánh độ trễ lan tháng đỉnh | Tổng kỳ đồng nhất | **Vững** |
| `SENS_07` | Ngưỡng mẫu seller `30 / 50 / 100` (`W11`) | `627` seller (`>=30`, `83.47%` đơn) | `>=50`: `425` (`75.64%`); `>=100`: `210` (`60.26%`) | Ngưỡng `30` cân bằng tốt | **Vững** |
| `SENS_08` | `Primary Category` vs `Category Bridge` (`W05/W06`) | `6.7747%` (`96,447`) | Bridge (`97,231` rows): `6.7376%` | `-0.0371 pp` | **Vững** |
