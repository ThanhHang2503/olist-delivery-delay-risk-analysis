# BUSINESS INSIGHTS & EVIDENCE REPORT (W17 + W22 REVISED)

> **Lưu ý nhận thức luận (W17 & W22):** Mọi phát hiện chỉ phản ánh **Kết quả quan sát**, **Liên hệ thống kê** hoặc **Quan hệ cấu thành theo công thức**. Nhóm `No-item/Unknown-seller` được tách riêng khỏi `Single-seller` (`W22`).

## INS-01 (Q17) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Statistical Insight] Đơn giao trễ có tỷ lệ đánh giá thấp (<=2 sao) cao gấp nhiều lần so với đơn giao không trễ.
- **Minh chứng:** Late low_review=62.40%; Not-late low_review=9.26% | Mẫu số: n=95,801 (Late=6,381, Not-late=89,420) | Chênh lệch: +53.15 pp (RR=6.74x, OR=16.27)
- **Kiểm định & Effect size:** Chi2=15073.2, Holm_p=< 1e-16 | RD=53.15 pp; Cramers_V=0.3967
- **Nguồn:** `artifacts/tables/eda/delay_vs_review.csv` | `artifacts/figures/eda/customer_experience/delay_vs_low_review.png`
- **Giải thích (không suy diễn nhân quả):** [Liên hệ thống kê quan sát] Đơn giao trễ gắn với tỷ lệ đánh giá <=2 sao cao hơn +53.15 pp; tuy nhiên trong dữ liệu quan sát vẫn tồn tại các yếu tố đồng biến khác nên chưa thể khẳng định quan hệ nhân quả độc lập. Giảm tỷ lệ giao trễ là đòn bẩy quan trọng nhất quan sát được để hạ tỷ lệ trải nghiệm tiêu cực (proxy rủi ro hoàn trả).
- **Giới hạn:** review_score <= 2 chỉ là tín hiệu không hài lòng đại diện, không phải hoàn trả vật lý thực tế; 768 đơn thiếu review được tách riêng.
- **Hành động đề xuất:** Ưu tiên cảnh báo sớm và chăm sóc chủ động cho nhóm đơn có nguy cơ trễ trước khi chạm hạn giao dự kiến.

## INS-02 (Q18) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Diagnostic Insight] Tỷ lệ đánh giá thấp tăng đơn điệu rất mạnh theo mức độ trễ (escalation curve), leo thang rõ rệt khi trễ từ 4–7 ngày trở lên.
- **Minh chứng:** Sớm (>7d)=8.96%; Trễ nhẹ (1-3d)=32.13%; Trễ >14d=78.35% | Mẫu số: n=95,801 across 7 severity buckets | Chênh lệch: Trễ >14d vs Sớm >7d: +69.39 pp; >=8d vs 1-3d RD=47.16 pp
- **Kiểm định & Effect size:** H02 Spearman rho=-0.1767, H03 Chi2=17381.5, Holm_p=< 1e-16 | Cramers_V=0.4260; H02 Cliffs_delta=0.3150
- **Nguồn:** `artifacts/tables/eda/delay_severity_vs_low_review.csv` | `artifacts/figures/eda/customer_experience/delay_severity_curve.png`
- **Giải thích (không suy diễn nhân quả):** Trễ nhẹ 1–3 ngày đã làm tỷ lệ đánh giá thấp nhảy vọt so với giao đúng ngày, và kéo dài >=8 ngày đẩy mức bất mãn lên rất cao. Can thiệp CSKH ngay tại mốc vừa quá hạn 1 ngày và xử lý vận tải khẩn ở mốc >=4 ngày có giá trị thực tế lớn.
- **Giới hạn:** Quan hệ quan sát không chứng minh nhân quả đơn biến; có thể cộng hưởng với lỗi sản phẩm.
- **Hành động đề xuất:** Thiết lập quy trình thông báo/xin lỗi chủ động khi đơn vừa quá hạn 1 ngày và escalation vận tải ở mốc >=4 ngày.

## INS-03 (Q01;Q02;Q06) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Descriptive Insight] Tỷ lệ giao trễ biến động mạnh qua từng tháng trong 2017-01..2018-08, đạt đỉnh cao nhất tại 2018-03 và thấp nhất tại 2018-06.
- **Minh chứng:** Peak 2018-03: 18.96% (1328/7003); Low 2018-06: 1.16% (71/6096); Black Friday 2017-11: 12.40% | Mẫu số: Stable KPI n=96,184 (Overall KPI n=96,447) | Chênh lệch: Biên độ đỉnh-đáy = +17.80 pp
- **Kiểm định & Effect size:** H07 Monthly heterogeneity: Monthly chi2=3565.4 (df=19), p=0.00e+00, V=0.1925 | Biên độ tháng 17.80 pp giữa đỉnh và đáy
- **Nguồn:** `artifacts/tables/eda/monthly_kpis.csv` | `artifacts/figures/eda/temporal/monthly_late_rate_trend.png`
- **Giải thích (không suy diễn nhân quả):** [Kết quả quan sát & Liên hệ thống kê] Hai giai đoạn tăng tỷ lệ trễ nổi bật xảy ra tại 2017-11 (tháng có khối lượng đơn cao nhất 7,544 đơn và thời gian xử lý trung vị 75.9h) và 2018-02..03 (tỷ lệ trễ nội nhóm tăng rộng kèm median transit tăng và cửa sổ dự kiến thu hẹp). Dataset không có dữ liệu khuyến mãi hay sự kiện vận tải nên không khẳng định Black Friday hay đình công là nguyên nhân nhân quả. Cho thấy hiệu suất giao hàng không đứng yên theo thời gian; mô hình dự báo bắt buộc phải dùng Temporal Split và kiểm tra drift.
- **Giới hạn:** Chưa đủ 2 năm trọn vẹn để khẳng định tính mùa vụ lặp lại; thiếu biến ngoại sinh (đình công/thời tiết). [W17] Không khẳng định nhân quả từ tên sự kiện (Black Friday) hay quá tải ngoại sinh. [W17] Không khẳng định nhân quả từ tên sự kiện (Black Friday) hay quá tải ngoại sinh.
- **Hành động đề xuất:** Theo dõi cảnh báo MoM hàng tháng và kiểm tra drift theo từng cohort trong TASK 04–05.

## INS-04 (Q03;Q10) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Diagnostic Insight] Khi phân rã biến động tăng vọt ở tháng đỉnh 2018-03 so với 2018-02 và 2017-11 so với 2017-10, phần lớn mức tăng đến từ Rate Effect (tỷ lệ trễ nội nhóm tăng) hơn là Composition Effect.
- **Minh chứng:** 2018-03 vs 2018-02: delta=+4.84 pp (Rate=+5.31 pp vs Comp=-0.48 pp); 2017-11 vs 2017-10: delta=+8.23 pp (Rate=+8.54 pp) | Mẫu số: 2018-03 n=7,003 vs 2018-02 n=6,555 | Chênh lệch: Delta 2018-03=+4.84 pp; Recovery 2018-04 vs 2018-03=-14.46 pp
- **Kiểm định & Effect size:** Exact mathematical identity (Reconciliation_Diff_PP < 1e-6) | Reconciliation error = 0.00e+00 pp
- **Nguồn:** `artifacts/tables/eda/monthly_group_contribution.csv` | `artifacts/figures/eda/contribution/peak_month_driver_contribution.png`
- **Giải thích (không suy diễn nhân quả):** [Quan hệ cấu thành theo công thức Kitagawa] [Quan hệ cấu thành theo công thức Kitagawa] So với 2018-02 (tỷ lệ trễ 14.13%, n=6,555), tháng 2018-03 có tỷ lệ trễ 18.96% (n=7,003), tăng 4.84 điểm phần trăm. Theo phân rã Kitagawa trên chiều `customer_state_clean`, hiệu ứng cơ cấu (Composition Effect) đóng góp -0.48 pp và hiệu ứng tỷ lệ nội nhóm (Within-group Rate Effect) đóng góp +5.31 pp. Các nhóm đóng góp lớn nhất: MG (đóng góp +1.49 pp; tỷ lệ 8.35% -> 20.44%, n=856); SP (đóng góp +1.05 pp; tỷ lệ 7.33% -> 9.42%, n=2,971); ES (đóng góp +0.51 pp; tỷ lệ 12.08% -> 41.35%, n=133). Cùng giai đoạn, trung vị thời gian xử lý thay đổi -3.6 giờ, thời gian vận chuyển thay đổi -27.4 giờ và cửa sổ giao dự kiến thay đổi -3.0 ngày. Giới hạn: đây là bằng chứng phân rã thống kê trong dữ liệu Olist, chưa xác nhận tác động ngoại sinh (thời tiết, hãng vận chuyển, khuyến mãi). Lưu ý [W17]: Phân rã Kitagawa là đồng nhất thức kế toán thống kê trên các nhóm quan sát được, không phải bằng chứng nhân quả. Lưu ý [W17]: Phân rã Kitagawa là đồng nhất thức kế toán thống kê trên các nhóm quan sát được, không phải bằng chứng nhân quả. Giúp Dashboard trả lời Q03 định lượng cho bất kỳ tháng nào người dùng chọn, tránh quy kết sai cho cơ cấu địa lý khi thực chất tỷ lệ nội tuyến xấu đi.
- **Giới hạn:** Kitagawa phân rã biến động thống kê trên các nhóm quan sát được, không tự kết luận nguyên nhân ngoại sinh (đình công/thời tiết).
- **Hành động đề xuất:** Tích hợp hàm `decompose_rate_change` động vào Trang 03 Dashboard để người dùng chọn cặp tháng bất kỳ.

## INS-05 (Q07;Q08;Q09;Q11) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Operational Insight] Đơn liên bang (Inter-state) và khoảng cách xa có tỷ lệ giao trễ cao hơn rõ rệt so với nội bang (Intra-state); các tuyến xuất phát tới RJ, MG, BA và vùng ngoài SP cần ưu tiên vận hành.
- **Minh chứng:** Inter-state=8.06% (n=61,641) vs Intra-state=4.52% (n=34,562); SP=4.50% vs Top high-vol state AL=21.41% | Mẫu số: Route n=96,203; H04 valid geo n=95,970 | Chênh lệch: Inter vs Intra: +3.54 pp (RR=1.79x); Non-SP vs SP: +3.93 pp
- **Kiểm định & Effect size:** H04 Mann-Whitney U=336613183, Holm_p=< 1e-16; H07 Chi2 p=< 1e-16 | Distance Cliffs_delta=0.1595; State Cramers_V=0.1360
- **Nguồn:** `artifacts/tables/eda/customer_state_analysis.csv` | `artifacts/figures/eda/geographic/state_late_rate_vs_volume.png`
- **Giải thích (không suy diễn nhân quả):** Người bán tập trung lớn tại SP/Đông Nam, nên đơn giao liên bang đi các bang xa kéo dài chặng vận chuyển chính. Tập trung cải thiện SLA dự kiến và đối tác giao nhận ở các bang có sản lượng lớn & số đơn trễ tuyệt đối cao.
- **Giới hạn:** Haversine từ centroid ZIP chỉ là ước lượng đường chim bay; kết luận giữ vững khi loại 215 ZIP high-dispersion (W10).
- **Hành động đề xuất:** Ưu tiên kiểm tra tuyến SP->RJ, SP->MG, SP->BA và cân chỉnh thời gian cam kết thực tế.

## INS-06 (Q05;Q09) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Diagnostic Insight] Thời gian vận chuyển (transit_time_hours) và thời gian xử lý (processing_time_hours) ở đơn trễ đều lớn hơn đáng kể đơn không trễ, với chênh lệch lớn nhất ở khâu vận chuyển.
- **Minh chứng:** Median Transit: Late=628.8h (26.2d) vs Not-Late=166.7h (6.9d); Median Processing: Late=83.9h vs Not-Late=51.6h | Mẫu số: Transit KPI n=96,446; Processing KPI n=97,492 | Chênh lệch: Transit median chênh +462.1h (~19.3 ngày); Processing chênh +32.3h
- **Kiểm định & Effect size:** Quantile & Non-parametric comparison | Transit median gấp 3.77x
- **Nguồn:** `artifacts/tables/eda/transit_time_summary.csv` | `artifacts/figures/eda/delivery/processing_vs_transit_time.png`
- **Giải thích (không suy diễn nhân quả):** [Quan hệ cấu thành thời lượng] Theo công thức cộng tổng thời gian giao hàng = processing + transit, phần chênh lệch thời gian lớn nhất ở đơn trễ rơi vào transit_time_hours. Đây là mô tả cấu trúc thời lượng hậu kiểm, không phải suy diễn lỗi vận hành của riêng một đối tác vận chuyển. Cảnh báo Leakage: `transit_time_hours` và `processing_time_hours` là thông tin hậu kiểm, KHÔNG được dùng cho mô hình dự đoán tại thời điểm đặt hàng (T0).
- **Giới hạn:** Không có dữ liệu chi tiết từng chặng trung chuyển nội bộ của hãng vận tải.
- **Hành động đề xuất:** Khóa ranh giới thời điểm dự báo (prediction cutoff) chặt chẽ tại TASK 04 để loại bỏ các biến post-order.

## INS-07 (Q12;Q13;Q14;Q15) — Độ tin cậy: `MEDIUM`
- **Phát hiện:** [Operational Insight] Danh mục, trọng lượng lớn và đơn nhiều mặt hàng/multi-seller có liên hệ nhẹ–trung bình với giao trễ; phí vận chuyển cao đi kèm quãng đường xa và hàng nặng hơn là giao nhanh.
- **Minh chứng:** Top reliable category=furniture_mattress_and_upholstery (13.51%, n=37); Multi-seller late=1.04% vs Single=6.85% | Mẫu số: H05 n=96,447; H06 complete weight n=96,431 | Chênh lệch: Multi-seller RD=-5.82 pp; Weight Cliffs_delta=0.0381
- **Kiểm định & Effect size:** H05 Holm_p=7.440e-16; H06 Holm_p=2.663e-07 | H05 Cramers_V=0.0262; H06 Cliffs_delta=0.0381
- **Nguồn:** `artifacts/tables/eda/primary_category_analysis.csv` | `artifacts/figures/eda/product/top_categories_late_rate.png`
- **Giải thích (không suy diễn nhân quả):** Cước phí vận chuyển phản ánh quãng đường và khối lượng, không đại diện cho gói giao hỏa tốc. Cảnh báo mô hình và nghiệp vụ không diễn giải nhầm freight cao là dịch vụ giao nhanh.
- **Giới hạn:** Đơn đa danh mục rất ít (~0.03%), nên kết quả Primary và Bridge gần như đồng nhất.
- **Hành động đề xuất:** Dùng cả `freight_ratio`, `weight_g`, `n_items`, `is_multi_seller` làm feature candidate ở TASK 04.

## INS-08 (Q16) — Độ tin cậy: `MEDIUM`
- **Phát hiện:** [Operational Insight] Tỷ lệ giao trễ phân hóa đáng kể giữa các seller đủ mẫu (n>=30), nhưng đa số seller có sản lượng nhỏ nên cần kiểm soát cỡ mẫu khi xếp hạng.
- **Minh chứng:** Sellers in KPI=3,095; Sellers n>=30=627; Highest >=30 seller=32.56% (14/43) | Mẫu số: Total seller-order participations in KPI=97,769 | Chênh lệch: Biên độ Wilson CI ở nhóm <10 đơn rất rộng so với nhóm >=100 đơn
- **Kiểm định & Effect size:** Wilson 95% CI & threshold sensitivity | Chênh lệch >15 pp ở top seller có mẫu >=30 so với trung bình sàn
- **Nguồn:** `artifacts/tables/eda/seller_performance.csv` | `artifacts/figures/eda/seller/seller_late_rate_vs_volume.png`
- **Giải thích (không suy diễn nhân quả):** Tỷ lệ trễ ở cấp seller chịu đồng thời tốc độ bàn giao của seller và quãng đường tuyến khách đặt. Tránh quy trách nhiệm sai cho seller nhỏ lẻ hoặc trễ do hãng vận chuyển tuyến xa.
- **Giới hạn:** Không có dữ liệu tách riêng SLA nội bộ từng đơn vị vận chuyển cho từng seller.
- **Hành động đề xuất:** Luôn kết hợp `Median_Processing_Hours`, cỡ mẫu và Wilson CI khi đánh giá seller (W11).

## INS-09 (Q19;Q20;Q21) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Operational Insight] Ngay cả trong nhóm không trễ hẹn (is_late=0), tỷ lệ đánh giá thấp vẫn đáng kể và tăng lên ở nhóm multi-seller hoặc đơn bị hủy/chưa giao — chứng tỏ trễ giao là động lực mạnh nhất nhưng không phải yếu tố duy nhất.
- **Minh chứng:** Not-late low_review=9.26%; Single-seller (13,296/96,653=13.76%) vs Multi-seller (598/1,264=47.31%); No-item/Unknown-seller tách riêng (601/756=79.50%) | Mẫu số: On-time reviewed n=89,420 | Chênh lệch: Multi-seller vs Single-seller (has_items) chênh +33.55 pp
- **Kiểm định & Effect size:** Zero Simpson's Paradox reversal across 6 stratification dimensions | Hướng tác động của giao trễ dương đồng nhất trên mọi tầng lọc
- **Nguồn:** `artifacts/tables/eda/customer_experience_segments.csv` | `artifacts/figures/eda/customer_experience/on_time_low_review_segments.png`
- **Giải thích (không suy diễn nhân quả):** Khách đánh giá thấp ở đơn đúng hạn thường gắn với đơn tách kiện nhiều người bán, lỗi chất lượng sản phẩm hoặc đơn bị hủy. Phân định rõ Q21: phân tích lịch sử gợi ý CSKH ưu tiên đơn trễ & đa seller, còn cảnh báo đơn mới chờ mô hình TASK 05–08.
- **Giới hạn:** Chưa khai thác nội dung text review tiếng Bồ Đào Nha trong TASK 03.
- **Hành động đề xuất:** Tách riêng hàng đợi CSKH lịch sử theo mức độ trễ và cờ multi-seller; chờ điểm rủi ro mô hình ở TASK 11.

## INS-10 (Q17;Q19) — Độ tin cậy: `HIGH`
- **Phát hiện:** [Data Quality Insight] Thiên lệch thiếu review (768 đơn) tập trung cao hơn ở đơn trễ và đơn chưa giao/hủy; ngược lại 96 đơn xung đột review nhị phân chỉ gây dao động tối đa ~0.10 pp.
- **Minh chứng:** Missing review n=768 (KPI Late_Rate=23.68% vs Has-review=6.66%); Conflict spread=0.10 pp | Mẫu số: Total orders n=99,441; Reviewed n=98,673 | Chênh lệch: Đơn thiếu review có tỷ lệ chưa giao & giao trễ cao hơn nhóm có review
- **Kiểm định & Effect size:** Exact Lower/Upper Sensitivity Bounds | Conflict max spread < 0.10 pp; Missing review = 0.77%
- **Nguồn:** `artifacts/tables/eda/review_availability_bias.csv` | `artifacts/figures/eda/sensitivity/population_bias_comparison.png`
- **Giải thích (không suy diễn nhân quả):** Việc giữ nguyên missing review là NaN (không ép về positive/negative) là đúng đắn vì đơn thiếu review có cơ cấu rủi ro khác hẳn phần còn lại. Bảo đảm tính liêm chính thống kê cho toàn bộ EDA, Dashboard và thiết kế tập huấn luyện ở TASK 04.
- **Giới hạn:** Không rõ nguyên nhân hành vi khiến khách hàng không phản hồi khảo sát.
- **Hành động đề xuất:** Ghi rõ Population_ID cho mọi chỉ số trên Dashboard và loại sạch missing review khỏi nhãn giám sát ở TASK 04.

