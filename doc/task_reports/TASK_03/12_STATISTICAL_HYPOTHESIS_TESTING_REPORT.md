# 12 — STATISTICAL HYPOTHESIS TESTING REPORT (TASK 03.11)

Toàn bộ `7` giả thuyết nghiên cứu (`H01–H07`) được kiểm định chính thức bằng `scipy.stats`, tính đồng thời `Effect Size`, `95% CI`, kiểm tra giả định (`statistical_assumption_checks.csv`) và hiệu chỉnh đa kiểm định **Holm-Bonferroni (`alpha = 0.05`)** tại [statistical_test_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/statistical_test_results.csv), [contingency_tables.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/contingency_tables.csv), [effect_size_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/effect_size_summary.csv) và biểu đồ [hypothesis_effect_sizes.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/statistics/hypothesis_effect_sizes.png).

## 1. Bảng tổng hợp kiểm định H01–H07

| ID | Nội dung kiểm định (H1) | Quần thể (`n`) | Phương pháp | Thống kê | `p-value` gốc | `Holm adj-p` | Effect Size & 95% CI | Bác bỏ `H0` |
|---|---|---:|---|---:|---:|---:|---|---|
| **H01** | `is_late=1` có `low_review` cao hơn `is_late=0` | `POP_DELIVERY_REVIEW` (`95,801`) | Chi2 (`2x2`) | `15,073.20` | `< 1e-16` | `< 1e-16` | `RD = +53.15 pp` `[51.94, 54.35]`, `RR = 6.74` `[6.55, 6.93]`, `OR = 16.27`, `V = 0.3967` | **True** |
| **H02** | `delivery_delay_days` tương quan nghịch với `review_score` | `POP_DELIVERY_REVIEW` (`95,801`) | Spearman + MW-U | `rho = -0.1767` | `< 1e-16` | `< 1e-16` | `Spearman CI [-0.1829, -0.1706]`; `MW Cliff's delta = 0.3150` | **True** |
| **H03** | Mức độ trễ (`7` nhóm & `>=8d` vs `1–3d`) phân tầng `low_review` | `POP_DELIVERY_REVIEW` (`95,801`) | Chi2 (`7x2`) | `17,381.52` | `< 1e-16` | `< 1e-16` | `Cramér's V = 0.4260`; `>=8d vs 1–3d RD = +47.16 pp` `[44.55, 49.77]` | **True** |
| **H04** | Khoảng cách & liên bang liên hệ với `is_late` | `POP_DELIVERY_KPI` valid geo (`95,970`) | Mann-Whitney U + Chi2 | `U = 3.366e8` | `2.30e-102` | `6.90e-102` | `Distance Cliff's delta = 0.1595`; `Inter vs Intra RD = +3.54 pp` `[3.23, 3.85]` | **True** |
| **H05** | Đơn phức tạp (`multi-seller` & `multi-item`) khác biệt `is_late` | `POP_DELIVERY_KPI` (`96,447`) | Chi2 (`2x2`) | `66.38` | `3.72e-16` | `7.44e-16` | `Multi-seller vs Single RD = -5.82 pp` `[-6.40, -5.23]`, `RR = 0.151`, `V = 0.0262` | **True** |
| **H06** | Trọng lượng & phí vận chuyển liên hệ với `is_late` | `Complete Weight KPI` (`96,431`) | Mann-Whitney U | `U = 3.049e8` | `2.66e-07` | `2.66e-07` | `Weight Cliff's delta = 0.0381`; `Freight Cliff's delta = 0.1204` | **True** |
| **H07** | Khác biệt vùng (`27` bang) & tháng (`20` tháng ổn định) | `POP_DELIVERY_KPI` (`96,447`) | Chi2 (`27x2` & `20x2`) | `1,784.84` | `< 1e-16` | `< 1e-16` | `Non-SP vs SP RD = +3.93 pp` `[3.62, 4.23]`, `State V = 0.1360`, `Month V = 0.1925` | **True** |

## 2. Kiểm tra giả định & Ý nghĩa thực tế
- **Độ tin cậy giả định:** Mọi bảng `2x2` và `7x2` đều có `min_expected >= 85.1` (vượt xa ngưỡng `5`). Riêng `H07` cấp `27` bang có `min_expected = 2.78` ở bang cực nhỏ nên đã kiểm chứng lại bằng phép gộp `SP vs Non-SP` (`min_expected = 2,742.4`, `p = 9.74e-127`).
- **Kiểm tra độc lập cụm (`H01`):** Trong `95,801` đơn có `92,727` `customer_unique_id` (`3,074` đơn lặp). Khi lấy ngẫu nhiên đúng 1 đơn/khách hàng (`seed=42`), kết quả hầu như giữ nguyên tuyệt đối (`RD = +53.39 pp`, `RR = 6.768`, `p < 1e-16`).
- **Phân biệt ý nghĩa thống kê vs ý nghĩa thực tế:** Với `n ~ 96,000`, ngay cả hiệu ứng rất nhỏ như trọng lượng (`H06`: `Cliff's delta = 0.0381`) cũng đạt `p = 2.66e-07`. Ngược lại, `H01` (`RD = +53.15 pp`, `V = 0.3967`) và `H03` (`V = 0.4260`) là các hiệu ứng thực tế cực mạnh; trong khi `H05` cho thấy hiệu ứng đảo chiều đáng chú ý (`multi-seller` ít trễ hơn nhưng lại có đánh giá thấp tổng thể cao hơn). Mọi kết luận giữ đúng mức độ quan sát — không suy diễn nhân quả.
