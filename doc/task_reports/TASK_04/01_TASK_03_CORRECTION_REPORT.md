# 01 — BÁO CÁO HOÀN THIỆN & ĐÍNH CHÍNH TASK 03 (W15–W19)

Toàn bộ yêu cầu bổ sung `W15–W19` đã được thực thi trên dữ liệu thật (bảo toàn nguyên vẹn các tệp báo cáo lịch sử trong `doc/task_reports/TASK_03/`), tổng hợp tại [task03_correction_register.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/task03_correction_register.csv).

## 1. W15 — Kiểm tra minh chứng ba tệp Manifest TASK 03
- [18_FILE_MANIFEST.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_03/18_FILE_MANIFEST.csv): `105` dòng, **0 đường dẫn thiếu** trên đĩa.
- [19_REQUIREMENTS_COVERAGE.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_03/19_REQUIREMENTS_COVERAGE.csv): `10` hạng mục phủ V1.4, `DEC-012..013`, `W09–W14`, `AC_A_L`.
- [20_EDA_ARTIFACT_MANIFEST.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_03/20_EDA_ARTIFACT_MANIFEST.csv): `72` artifact (`52` bảng CSV + `20` biểu đồ 300 DPI), **0 đường dẫn thiếu** trên đĩa.

## 2. W16 — Giải thích định lượng tháng giao trễ thấp nhất `2018-06` (`1.16%`, `71/6,096`)
Xem đầy đủ tại [june_2018_diagnostic_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/june_2018_diagnostic_comparison.csv), [june_2018_kitagawa_decomposition.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/june_2018_kitagawa_decomposition.csv) và [june_2018_lowest_late_case_study.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/june_2018_lowest_late_case_study.md):
- **`2018-06` (`6,167` đơn, `6,096` KPI = `98.85%` coverage, `71` trễ):** Tỷ lệ giao trễ **`1.1647%`** (95% Wilson CI `[0.9245%, 1.4665%]`), `Low_Review_Rate = 10.78%`.
- **So sánh A (`2018-06` vs `2018-05`):**
  - Tỷ lệ trễ giảm **`-5.40 pp`** (`6.5639% → 1.1647%`), sản lượng giảm `-653` đơn KPI (`6,749 → 6,096`).
  - Kitagawa theo `customer_state_clean`: `Rate Effect = -5.47 pp`, `Composition Effect = +0.07 pp` (tổng `-5.40 pp`, sai số đối soát `0`). Dẫn đầu mức giảm là `SP` (`-1.69 pp`: `4.33% → 0.73%`), `MG` (`-1.01 pp`: `9.19% → 0.14%`), `RJ` (`-0.68 pp`), `BA` (`-0.52 pp`).
  - Thời lượng: `Median_Transit_Hours` giảm mạnh `156.4h → 140.4h` (`-16.0h`), `Median_Processing_Hours` giảm `43.5h → 42.6h`, đồng thời `Median_Estimated_Window_Days` nới rộng từ `22.0` lên `28.0` ngày.
- **So sánh B (`2018-06` vs Toàn giai đoạn ổn định `2017-01..2018-08`):**
  - Baseline **gồm `2018-06`** (`n=96,184`): `6.7901%` (`-5.63 pp`, `Rate Effect = -5.53 pp`, `Composition = -0.09 pp`).
  - Baseline **loại `2018-06`** (`n=90,088`): `7.1708%` (`-6.01 pp`, `Rate Effect = -5.91 pp`, `Composition = -0.10 pp`), với `Median_Transit_Hours` tham chiếu là `171.9h` và cửa sổ dự kiến `24.0` ngày.
- **Giới hạn suy luận:** Sự giảm kỷ lục đi kèm cải thiện tốc độ vận chuyển nội nhóm và nới rộng ngày hẹn dự kiến; dataset không chứa nhật ký điều chỉnh công thức SLA nội bộ hoặc năng lực hãng vận tải nên không suy đoán nguyên nhân ngoại sinh.

## 3. W17 — Đính chính diễn giải nhân quả
Đã cập nhật [business_insight_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/business_insight_registry.csv) và [business_insights.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/business_insights.md) (đồng thời lưu vết tại [insight_revision_history.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/insight_revision_history.md)) để phân tách rạch ròi:
1. **Kết quả quan sát & Liên hệ thống kê:** `2017-11` tăng sản lượng và thời gian xử lý trung vị lên `75.9h` (không khẳng định chương trình Black Friday là nguyên nhân nhân quả vì dataset không có cột khuyến mãi).
2. **Quan hệ cấu thành theo công thức:** phân rã Kitagawa (`Rate + Composition`) và cấu trúc thời gian (`total_delivery = processing + transit`).
3. **Không suy diễn nhân quả:** Giao trễ liên hệ mạnh với `review_score <= 2` (`proxy`), khoảng cách và phí ship phản ánh định giá theo đường dài/hàng nặng, đơn đa seller ít trễ nhưng review thấp cao — tất cả dừng ở mức liên hệ thống kê quan sát.

## 4. W18 — Đối soát số liệu và mẫu số (`Báo cáo 04` vs `Báo cáo 11`)
Xem bảng đầy đủ tại [denominator_population_reconciliation_w18.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/denominator_population_reconciliation_w18.csv):
- **Single-seller trong Báo cáo 04 (`13.76%`):** `13,296 / 96,653` trên tập `has_items == True & has_review == True` (`POP_HAS_ITEMS & POP_HAS_REVIEW`).
- **Single-seller trong Báo cáo 11 (`14.27%`):** `13,897 / 97,409` trên **toàn bộ `POP_HAS_REVIEW`**, bao gồm thêm **`756` đơn không có item** (`has_items == False`, trong đó có `601` đơn review `<=2` = `79.50%`, chủ yếu là đơn `unavailable`/`canceled`/`invoiced`).
- **Kết luận:** Cả hai con số đều **đúng toán học** theo hai quần thể khác nhau — được giữ lại cả hai kèm nhãn `Population` và tử số/mẫu số tường minh.

## 5. W19 — Chuẩn hóa Hypothesis Registry
Đã xây dựng [hypothesis_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/hypothesis_registry.csv) với **`13` `Test_ID` riêng biệt (`T01–T13`)** không gộp chung p-value, phân tách rõ family hiệu chỉnh `Primary_Family_H01_H07` (`Holm-Bonferroni`), `Secondary_Subtests` và bổ sung phép kiểm định khám phá cấp đơn hàng **Danh mục sản phẩm vs Giao trễ (`T13 / H08_EXPLORATORY`)** tại [exploratory_category_late_test.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/exploratory_category_late_test.csv).
