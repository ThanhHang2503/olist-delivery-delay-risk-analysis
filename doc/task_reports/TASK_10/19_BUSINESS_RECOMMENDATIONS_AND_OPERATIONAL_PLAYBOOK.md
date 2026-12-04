# 19_BUSINESS_RECOMMENDATIONS_AND_OPERATIONAL_PLAYBOOK — KHUYẾN NGHỊ NGHIỆP VỤ, ACTIONABILITY & PLAYBOOK

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Khuyến nghị theo Chân trời & Vai trò

| Recommendation_ID | Horizon | Priority | Target_Team | Actionability_Class | Trigger | Action | Responsible_Role | Required_Information | Expected_Objective | Suggested_KPI | Evidence | Limitation | Escalation_Condition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REC-10-01 | Short-Term | HIGH | Chăm sóc khách hàng (CSKH) | Có thể giám sát ở T1 | Binary Alert = 1 (score >= 0.15476736) | Ưu tiên kiểm tra thông tin đơn (đa người bán, tuyến xa, cước cao), xác minh SLA hứa giao và chủ động nhắn tin cập nhật nếu phát hiện nguy cơ chậm xử lý. KHÔNG tự động hủy đơn. | Trưởng ca CSKH / CSKH Queue Lead | probability_score, alert, top TreeSHAP positive contributors (T1 payload) | Phát hiện sớm các đơn có tín hiệu rủi ro trải nghiệm tiêu cực tại thời điểm duyệt đơn. | Tỷ lệ kiểm tra đúng hạn trong 24h sau T1; Precision@Alert_Queue; Tỷ lệ review <= 2 trong nhóm được liên hệ (giám sát quan sát) | INS-10-01; INS-10-05; Test Alert Precision=17.83%, Recall=27.54% | 14.80% đơn bị cảnh báo nhưng 82.17% trong nhóm cảnh báo không có review thấp (FP=1,724); không chứng minh can thiệp làm giảm tỷ lệ hoàn trả. | Đơn multi-seller hoặc thời gian xử lý sau T1 vượt ngưỡng cảnh báo nội bộ. |
| REC-10-02 | Short-Term | HIGH | Vận hành đơn hàng & Logistics | Chỉ khả dụng ở các giai đoạn sau T1 | Đơn có alert = 0 hoặc alert = 1 nhưng chậm bàn giao cho hãng vận chuyển (>48-72h sau T1) | Giám sát mốc hậu T1 (seller chuẩn bị hàng -> bàn giao đơn vị vận chuyển) để bù đắp phần FN (21.75% FN có độ trễ phát sinh sau T1) thay vì chỉ phụ thuộc cảnh báo T1. | Operations & Carrier Monitoring Lead | T1 alert status + order_delivered_carrier_date tracking events | Thu hẹp khoảng trống thông tin sau T1 đối với các đơn chuyển sang trễ trong quá trình xử lý/giao hàng. | Median processing hours (T1 -> carrier handoff); Tỷ lệ cảnh báo hậu kiểm trên đơn có alert=0 | INS-10-03; error_delay_relationship.csv (FN median processing=150.84h khi giao trễ) | Yêu cầu dữ liệu sự kiện sau T1; không có thông tin năng lực kho/hãng vận tải theo ngày trong Olist. | Thời gian từ T1 đến bàn giao vận chuyển vượt SLA khu vực. |
| REC-10-03 | Medium-Term | MEDIUM | Quản lý Người bán & Tuyến vận chuyển | Cần dữ liệu bổ sung | Các tháng/vùng có Alert_Rate và FPR tăng (ví dụ tháng 2018-07 FPR=16.32%, tuyến >1000 km FPR=29.82%) | Rà soát công thức ước lượng ngày giao dự kiến (`estimated_delivery_window_days`) trên tuyến liên bang dài và đơn đa người bán; không xử phạt seller tự động từ model score. | Seller Operations & Logistics Planning | Segment error dashboard metrics + actual transit lead time diagnostics | Cải thiện độ sát thực tế của cam kết thời hạn giao hàng và nhận diện cụm tuyến phát sinh cảnh báo nhầm. | Chênh lệch promised vs actual transit time theo nhóm tuyến; FPR theo tháng & bang | INS-10-03; july_2018_diagnostic_comparison.csv; segment_error_metrics.csv | Thiếu dữ liệu chi phí hãng vận chuyển và năng lực xử lý thực tế từng bang. | FPR hoặc prevalence tăng bất thường quá 2 tuần liên tiếp. |
| REC-10-04 | Long-Term | HIGH | Phân tích dữ liệu & ML Engineering | Cần kiểm chứng bằng thí nghiệm can thiệp | Chu kỳ bảo trì/nâng cấp hệ thống dự báo trong tương lai | Bảo toàn Feature Set A cho mô hình T1 hiện tại (theo EXP-PROP-02), thiết kế kiến trúc cảnh báo đa mốc (T1 -> Handoff -> In-transit) và chỉ áp dụng thí nghiệm can thiệp có đối chứng nếu triển khai thực tế. | Data Science & ML Lead | Drift monitoring metrics (Score PSI, Prevalence shift, Calibration ECE), event timestamps sau T1 | Duy trì quản trị rò rỉ dữ liệu, ổn định điểm số và đánh giá tác động thực sự của can thiệp CSKH. | Score PSI < 0.10 heuristic; Holdout ECE; Thực nghiệm A/B có đối chứng trước khi thay đổi chính sách | INS-10-04; calibration_shift_analysis.csv (Test ECE=0.0297) | Olist là dữ liệu lịch sử 2016-2018 không có chi phí thực tế hay log can thiệp CSKH. | Prevalence shift > 2 pp hoặc calibration gap vượt ngưỡng theo dõi. |

## Ma trận Actionability tại T1

| Feature_Or_Lever | Group | Actionability_Class | Intervention_Allowed |
| --- | --- | --- | --- |
| is_multi_seller / n_items | Order Basket Complexity | Có thể giám sát ở T1 | Kiểm tra & tách luồng theo dõi đơn đa seller; KHÔNG hủy đơn |
| total_freight / freight_ratio | Price & Freight Features | Không thể can thiệp trực tiếp | Không tự ý giảm cước hay sửa giá dựa vào SHAP |
| primary_seller_distance_km / route_pair | Geography & Route | Không thể can thiệp trực tiếp | Không thể đổi vị trí khách hàng; dùng để điều phối theo dõi tuyến dài |
| estimated_delivery_window_days | Promised Delivery Window | Cần kiểm chứng bằng thí nghiệm can thiệp | Hiệu chuẩn lại SLA hứa giao cần đánh giá nghiệp vụ riêng |
| Post-T1 processing & transit delays | Post-T1 Stage (Future Work) | Chỉ khả dụng ở các giai đoạn sau T1 | Cần hệ thống multi-stage monitoring ở tương lai |
| Historical Seller/Route Features (Set B) | Excluded from Main Model | Cần dữ liệu bổ sung | Không đưa vào Main Model T1 theo EXP-PROP-02 (DEC-046) |

## Monitoring KPIs đề xuất

| KPI_ID | KPI_Name | Formula | Baseline_Test | Team | Usage_Rule |
| --- | --- | --- | --- | --- | --- |
| KPI-MON-01 | Binary Alert Rate | Mean(score >= 0.15476736) | 14.80% | CSKH / ML | Giám sát tải cảnh báo; KHÔNG tự sửa threshold |
| KPI-MON-02 | Score PSI vs Validation | PSI(Val_Scores, New_Scores) | 0.0203 | Data Science | Cờ heuristic cảnh báo dịch chuyển phân phối điểm số |
| KPI-MON-03 | Observed Low-Review Rate (Delayed Label) | Mean(review_score <= 2) | 9.58% (Test) | CSKH / Analytics | Theo dõi Target Prevalence Shift sau khi review đáo hạn |
| KPI-MON-04 | Calibration Gap & ECE | /Mean(score) - Mean(y_true)/ | 0.0277 (ECE 0.0297) | Data Science | Kiểm tra độ lệch xác suất chưa hiệu chuẩn (DEC-041) |
| KPI-MON-05 | Post-T1 Seller Handoff Lead Time | Median(carrier_date - T1) | Theo dõi hậu kiểm | Operations | Bổ sung theo dõi FN phát sinh sau T1 |
