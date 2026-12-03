# 16 — DASHBOARD ANALYTICS & FEATURE PREPARATION (TASK 03.19–03.20)

## 1. Logic phân tích độc lập phục vụ Streamlit 4 trang (TASK 11)
Toàn bộ logic tính toán đã đóng gói trong gói `src/business_analysis/` (kiểm thử xác nhận **0 lệnh `import streamlit`**):
- Lọc động 13 tham số & quần thể: [population.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/population.py) (`filter_orders`, `apply_population`).
- Tính `30` KPI chuẩn mẫu số & Wilson CI: [kpi.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/kpi.py) (`compute_kpis`, `wilson_ci`).
- Phân tích thời gian & 3 mốc thời gian: [temporal_analysis.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/temporal_analysis.py) (`compute_monthly_kpis`).
- So sánh kỳ bất kỳ & Kitagawa động + văn bản minh chứng không LLM: [contribution_analysis.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/contribution_analysis.py) (`compare_periods`, `decompose_rate_change`, `analyze_period_drivers`, `generate_evidence_based_summary`).
- Phân tích địa lý/tuyến (`geographic_analysis.py`), danh mục/sản phẩm (`product_analysis.py`), người bán (`seller_analysis.py`), trải nghiệm khách hàng (`customer_experience.py`), kiểm định (`statistical_tests.py`) và thiên lệch (`bias_analysis.py`).
- **Hợp đồng dữ liệu Dashboard:** [dashboard_analytics_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/dashboard_analytics_contract.yaml).

## 2. Chuẩn bị Feature Candidate & Kiểm soát Leakage chuyển sang TASK 04
Danh sách đầy đủ tại [feature_candidate_notes.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_candidate_notes.csv) (`12` nhóm đặc trưng, trạng thái `CANDIDATE` / `REQUIRES_VERIFICATION` — **chưa chốt feature set chính thức và chưa chia Train/Val/Test trong TASK 03**):
- **Nhóm an toàn tại thời điểm đặt hàng (`T0`):** `estimated_delivery_window_days`, `primary_seller_distance_km`, `is_interstate_route`, `customer_state_clean`, `route_pair`, `n_items`, `is_multi_seller`, `total_price`, `total_freight`, `freight_ratio`, `total_product_weight_g`, `total_product_volume_cm3` (`CANDIDATE`).
- **Nhóm cần kiểm tra cắt mốc/chống leakage (`REQUIRES_VERIFICATION`):** `seller_historical_late_rate_expanding` (chỉ được tính bằng cửa sổ tích lũy quá khứ trước thời điểm đặt đơn), `purchase_month` / lịch (tránh overfit vào đợt bất thường `2018-03`), `approval_time_hours` (chỉ an toàn nếu chọn cutoff sau duyệt thanh toán `T1`).
- **Nhóm CẤM tuyệt đối (Leakage hậu kiểm):** `transit_time_hours`, `total_delivery_time_hours`, `delivery_delay_days`, `is_late` (`EXCLUDED_SEVERE_LEAKAGE`); và `processing_time_hours` (`CANDIDATE_T2_ONLY_LEAKAGE_AT_T0` — chỉ dùng mô tả hoặc kịch bản dự báo sau bàn giao).

## 3. Đề xuất các thí nghiệm để Sinh viên tự thiết kế và phê duyệt (`WAITING_FOR_STUDENT_DESIGN_AND_APPROVAL`)
Phục vụ mục tiêu học thuật (và yêu cầu có thí nghiệm do sinh viên tự thiết kế ở TASK 09 / Báo cáo cuối), đề xuất 3 hướng thí nghiệm có giá trị khoa học để sinh viên xem xét, chỉnh sửa và chốt trước khi chạy từ TASK 04–09:
1. **EXP-PROP-01 — Thực nghiệm tác động của Prediction Cutoff (`T0` Đặt hàng vs `T1` Duyệt đơn vs `T2` Bàn giao vận chuyển):** So sánh đánh đổi giữa khả năng dự báo sớm (PR-AUC giảm bao nhiêu khi không biết `processing_time_hours`) và giá trị can thiệp vận hành trước khi trễ.
2. **EXP-PROP-02 — Thực nghiệm Target Aggregation & Encoding chống Leakage (Expanding-window Historical Late Rate của Seller & Route):** Đo lường mức tăng/giảm hiệu năng khi bổ sung thông tin lịch sử quá khứ hợp lệ so với chỉ dùng thuộc tính tĩnh của đơn hàng.
3. **EXP-PROP-03 — Thực nghiệm Cost-Sensitive Threshold Optimization cho 2 nhóm trễ (Chăm sóc trước hạn vs Trễ >=4 ngày):** Thiết lập ma trận chi phí cảnh báo nhầm vs bỏ sót đơn review thấp để tìm threshold tối ưu cho nghiệp vụ CSKH.
