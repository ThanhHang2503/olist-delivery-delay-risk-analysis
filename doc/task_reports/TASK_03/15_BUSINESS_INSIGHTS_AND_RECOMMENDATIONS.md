# 15 — BUSINESS INSIGHTS & RECOMMENDATIONS REPORT (TASK 03.18)

Hệ thống tổng hợp **`10` Business Insights cốt lõi (`INS-01`..`INS-10`)** và **`10` Đề xuất hành động (`ACT-01`..`ACT-10`)** được sinh động hoàn toàn từ dữ liệu thật tại:
- [business_insight_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/business_insight_registry.csv) (đầy đủ chính xác `20` cột theo yêu cầu Mục 22).
- [business_insights.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/business_insights.md).
- [recommended_actions.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/recommended_actions.csv).

## Tóm tắt các phát hiện & hành động trọng tâm
1. **Đòn bẩy giao trễ (`INS-01`, `INS-02` — `HIGH`):** Đơn trễ có tỷ lệ review `<=2` là `62.40%` vs `9.26%` (`+53.15 pp`, `RR=6.74x`), leo thang vọt từ `32.13%` (`1–3 ngày`) lên `67.62%` (`4–7 ngày`) và `80.15%` (`8–14 ngày`). → **Hành động (`ACT-01`, `ACT-02`):** cảnh báo & liên hệ CSKH ngay từ mốc trễ 1 ngày và xử lý vận tải khẩn trước mốc 4 ngày.
2. **Động lực biến động theo tháng (`INS-03`, `INS-04` — `HIGH`):** Đỉnh `2018-03` (`18.96%`) và đợt tăng `2018-02` (`+8.43 pp`) cũng như `2017-11` (`12.40%`) chủ yếu đến từ `Within-group Rate Effect` diện rộng chứ không phải dịch chuyển cơ cấu vùng. → **Hành động (`ACT-03`, `ACT-04`):** theo dõi MoM liên tục, kiểm tra temporal drift và nhúng `decompose_rate_change` động vào Dashboard.
3. **Điểm nghẽn địa lý & chặng vận chuyển (`INS-05`, `INS-06` — `HIGH`):** Tuyến liên bang (`8.06%`) gần gấp đôi nội bang (`4.52%`); chênh lệch trung vị `transit_time_hours` giữa trễ vs không trễ lên tới `+462.1h` (`628.8h` vs `166.7h`). → **Hành động (`ACT-05`, `ACT-06`):** ưu tiên rà soát tuyến tới `RJ, MG, BA` và khóa chặt chống leakage biến hậu kiểm ở `TASK 04`.
4. **Hàng hóa, người bán & phân khúc ngoài trễ (`INS-07`–`INS-10` — `MEDIUM/HIGH`):** Cước cao đi với đường xa/hàng nặng chứ không giúp giao nhanh hơn; xếp hạng seller phải qua ngưỡng mẫu `n>=30` kèm Wilson CI; đơn `multi-seller` dù ít trễ hẹn (`1.04%`) vẫn có tỷ lệ đánh giá thấp rất cao (`47.31%`); và `768` đơn thiếu review có tỷ lệ trễ (`23.68%`) khác biệt rõ rệt nên phải giữ tách biệt khỏi nhãn huấn luyện.
> **Cam kết trung thực:** Không có hành động nào cam kết doanh nghiệp sẽ giảm X% chi phí hay tăng Y% doanh thu khi chưa có thực nghiệm A/B hoặc nghiên cứu tài chính xác nhận.
