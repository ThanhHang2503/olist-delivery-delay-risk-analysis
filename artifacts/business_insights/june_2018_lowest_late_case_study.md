# CASE STUDY BỔ SUNG (W16): PHÂN TÍCH THÁNG GIAO TRỄ THẤP NHẤT `2018-06`

- **Số liệu thực tế `2018-06`:** `6,167` đơn hàng, `6,096` đơn đủ điều kiện KPI (`98.85%`), `71` đơn trễ → **tỷ lệ giao trễ `1.1647%`** (95% Wilson CI `[0.9245%, 1.4665%]`).

## A. So sánh `2018-06` vs `2018-05` (Tháng liền trước)
- **Sản lượng:** `6,096` vs `6,749` đơn KPI (giảm `-653` đơn).
- **Tỷ lệ giao trễ:** `6.56%` → `1.16%` (**`-5.40 pp`**).
- **Phân rã Kitagawa theo bang (`customer_state_clean`):** `Rate Effect = -5.47 pp`, `Composition Effect = +0.07 pp`, tổng đóng góp đối soát `= -5.40 pp` (sai số `< 1e-6`).
- **Nhóm bang kéo giảm mạnh nhất:** SP (-1.69 pp; 4.33%->0.73%, n=2735); MG (-1.01 pp; 9.19%->0.14%, n=714); RJ (-0.68 pp; 6.86%->1.27%, n=707); BA (-0.52 pp; 19.83%->5.56%, n=198).
- **Thời lượng hậu cần:** `Median_Processing_Hours` giảm nhẹ (`43.5h → 42.6h`), trong khi `Median_Transit_Hours` giảm mạnh **`156.4h → 140.4h`** (`-16.0h`), kèm `Median_Estimated_Window_Days` nới từ `22.0` lên `28.0` ngày.

## B. So sánh `2018-06` vs Toàn giai đoạn ổn định `2017-01..2018-08`
- **Baseline B1 (gồm `2018-06`):** `6.7901%` (`6,531 / 96,184`), chênh lệch `-5.63 pp` (`Rate Effect = -5.53 pp`, `Composition = -0.09 pp`).
- **Baseline B2 (loại `2018-06`, chuẩn tham chiếu độc lập):** `7.1710%` (`6,460 / 90,088`), chênh lệch `-6.01 pp` (`Rate Effect = -5.91 pp`, `Composition = -0.10 pp`).
- **Các bang đóng góp chính (so với B2):** SP (-1.67 pp; 4.77%->0.73%, n=2735); RJ (-1.50 pp; 12.81%->1.27%, n=707); MG (-0.56 pp; 4.89%->0.14%, n=714); SC (-0.32 pp; 8.74%->0.00%, n=205).
- **So sánh thời lượng vận chuyển với toàn kỳ (B2):** `Median_Transit_Hours` của `2018-06` (`140.4h`) thấp hơn rõ rệt so với mức tham chiếu chung (`171.9h`), trong khi cửa sổ dự kiến (`28.0` ngày vs `24.0` ngày) rộng hơn.

## C. Kết luận & Giới hạn suy luận
- Trong phạm vi bằng chứng dữ liệu Olist, tỷ lệ trễ thấp kỷ lục ở `2018-06` gắn liền với sự cải thiện đồng loạt tỷ lệ trễ nội nhóm (`Within-group Rate Effect`, đặc biệt tại `SP, RJ, MG`) đi kèm rút ngắn rõ rệt thời gian vận chuyển (`transit_time_hours`) và cửa sổ hứa giao rộng hơn, chứ không phải do thay đổi cơ cấu đơn theo bang (`Composition Effect` rất nhỏ).
- Dataset không chứa biến vận hành nội bộ hãng vận tải hay chính sách điều chỉnh SLA công thức ước lượng của Olist tại tháng 06/2018, nên **không suy diễn nguyên nhân ngoại sinh chưa được quan sát**.