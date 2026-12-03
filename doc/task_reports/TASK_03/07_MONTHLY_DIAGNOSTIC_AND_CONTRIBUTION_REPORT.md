# 07 — MONTHLY DIAGNOSTIC & KITAGAWA CONTRIBUTION REPORT (TASK 03.8 / Q03)

## 1. Phương pháp phân rã biến động (Kitagawa Two-Component Decomposition)
Để trả lời trực diện **Q03 (*Tại sao tỷ lệ giao trễ của một tháng tăng hoặc giảm?*)** cho **bất kỳ cặp tháng nào** (không hard-code), module [contribution_analysis.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/contribution_analysis.py) phân rã chênh lệch tỷ lệ trễ tổng ($\Delta R = R_{\text{cur}} - R_{\text{ref}}$) thành:
- **Composition Effect ($\text{pp}$):** đóng góp do thay đổi tỷ trọng đơn hàng giữa các nhóm (`w_cur - w_ref`), giữ nguyên tỷ lệ trung bình.
- **Within-Group Rate Effect ($\text{pp}$):** đóng góp do chính tỷ lệ giao trễ bên trong từng nhóm thay đổi (`r_cur - r_ref`), giữ nguyên tỷ trọng trung bình.
- **Boundary Group Handling:** xử lý đúng nhóm mới xuất hiện và nhóm biến mất sao cho tổng `Total_Contribution_PP` **đối soát khớp `100%` với `Rate_Change_PP`** (sai số thực tế `< 1e-6 pp`, kiểm chứng tự động qua `pytest`).

## 2. Case Studies Thực tế (trích xuất từ dữ liệu thật)
Xem chi tiết văn bản đối soát tại [monthly_diagnostic_case_studies.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/monthly_diagnostic_case_studies.md), [monthly_kpi_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_kpi_comparison.csv), [monthly_group_contribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/monthly_group_contribution.csv) và [peak_month_driver_contribution.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/contribution/peak_month_driver_contribution.png):

1. **Đợt tăng MoM mạnh nhất (`2018-01` → `2018-02`, `+8.43 pp`: `5.70%` → `14.13%`):**
   - Trên chiều `customer_state_clean`: **Rate Effect = `+8.15 pp`**, **Composition Effect = `+0.28 pp`** (tổng `+8.43 pp`).
   - Top bang đóng góp: `RJ` (`+2.99 pp`, tỷ lệ `13.06% → 34.02%`, `n=879`), `SP` (`+1.50 pp`, `3.43% → 7.33%`), `MG` (`+0.64 pp`).
   - Thời lượng kèm theo: `Median_Transit_Hours` tăng `+71.7h`, `Median_Estimated_Window` giảm `-1.0` ngày.
2. **Đỉnh cao nhất (`2018-02` → `2018-03`, `+4.84 pp`: `14.13%` → `18.96%`):**
   - Trên chiều `customer_state_clean`: **Rate Effect = `+5.31 pp`**, **Composition Effect = `-0.48 pp`** (tổng `+4.84 pp`).
   - Nhóm đóng góp lớn nhất: `MG` (`+1.49 pp`, `8.35% → 20.44%`), `SP` (`+1.05 pp`, `7.33% → 9.42%`), `ES` (`+0.51 pp`, `12.08% → 41.35%`); đồng thời `Median_Estimated_Window` thu hẹp thêm `-3.0` ngày.
3. **Nhịp giảm mạnh nhất (`2018-03` → `2018-04`, `-14.46 pp`: `18.96%` → `4.50%`):**
   - Trên chiều `customer_state_clean`: **Rate Effect = `-14.27 pp`**, **Composition Effect = `-0.19 pp`**.
   - Các bang kéo giảm mạnh nhất: `RJ` (`-3.68 pp`: `34.49% → 4.83%`), `SP` (`-3.25 pp`: `9.42% → 1.70%`), `MG` (`-2.22 pp`: `20.44% → 2.44%`), cùng với `Median_Transit_Hours` giảm `-71.3h` và cửa sổ dự kiến nới lại `+2.0` ngày.

## 3. Giới hạn suy luận
Phân rã Kitagawa chỉ lượng hóa đóng góp kế toán thống kê trên các chiều quan sát được (`bang`, `tuyến`, `danh mục`, `khoảng cách`, `quy mô đơn`). Dataset Olist không có nhật ký đình công vận tải, thời tiết hay công suất kho theo ngày, nên không tự suy diễn nguyên nhân ngoại sinh nếu thiếu nguồn chứng thực ngoài dataset.
