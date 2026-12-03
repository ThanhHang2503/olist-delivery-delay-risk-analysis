# 17 — TEST RESULTS & REPRODUCIBILITY REPORT (TASK 03.22–03.23)

## 1. Lệnh kiểm thử & Kết quả thực tế (`pytest -v tests`)
- **Lệnh thực thi:** `.\.venv\Scripts\python.exe -m pytest -v tests`
- **Kết quả:** **`55 passed in 24.43s`** (`0` failed, `0` skipped, `0` errors), bao gồm toàn bộ các bài kiểm thử hồi quy từ TASK 00–02 và bộ kiểm thử mới [test_task03_eda.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task03_eda.py):
  - `tests/test_project_foundation.py` (`23` cases — TASK 00): **PASSED**.
  - `tests/test_task01_data_audit.py` (`7` cases — TASK 01): **PASSED**.
  - `tests/test_task02_integration.py` (`8` cases — TASK 02): **PASSED**.
  - `tests/test_task03_eda.py` (`17` test functions phủ đầy đủ `12` nhóm A–L / `96` hạng mục nghiệm thu Mục 28): **PASSED**.

## 2. Phân loại bài kiểm thử trong TASK 03
- **Unit tests:** kiểm tra `compute_kpis(empty)` không chia cho 0, `wilson_ci(0, 0)`, `decompose_rate_change` trên fixture tổng hợp có nhóm mới xuất hiện/biến mất đối soát khớp `< 1e-9 pp`, và kiểm tra AST tất cả file trong `src/business_analysis/` không import `streamlit`.
- **Integration tests:** kiểm tra `population_registry.csv` (`15` quần thể), `kpi_registry.csv` (`30` KPI), khớp đúng `6,534 / 96,447 = 6.7747%` với TASK 02, kiểm tra `compare_periods` động trên cặp tháng bất kỳ (`2017-06` vs `2018-06`), `figure_manifest.csv` (`20/20` ảnh tồn tại), `table_manifest.csv` (`52/52` bảng tồn tại), `dashboard_analytics_contract.yaml` và giới hạn phạm vi (các thư mục ML/UI `data/processed/`, `models/`, `app/` hoàn toàn trống).
- **Data validation tests:** SHA-256 `raw_data` (`9/9`) và `interim` (`12/12`) bất biến, `26` tháng lịch liên tục với `2016-11 = 0` và `Late_Rate = NaN`, cờ `DEC-012`, `missing_analysis.csv` đúng `126` cột và không chứa ID trong tương quan, khóa ghép `(state, city)`, W10/W11/W12/W14 và `28/28` câu hỏi chuẩn `Q01–Q28` (`Q22–Q28` là `PENDING_MODEL`).
- **Statistical validation tests:** kiểm chứng độc lập lại giá trị `chi2` của `H01` trực tiếp bằng `scipy.stats.chi2_contingency`, xác nhận `Adjusted_p_Value_Holm >= p_Value`, và kiểm tra giả định.

## 3. Kiểm tra khả năng tái lập (`TASK 03.23`)
Xem nhật ký đối soát tại [reproducibility_check.json](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/reproducibility_check.json):
- **Run 1:** hoàn tất trong `220.93s`, bộ nhớ đỉnh `904.98 MB`.
- **Run 2:** hoàn tất trong `191.52s`, bộ nhớ đỉnh `903.51 MB`.
- **Đối soát SHA-256 đầu ra:** **`55 / 55` tệp CSV** trong `artifacts/tables/eda/` và `artifacts/business_insights/` trùng khớp SHA-256 **100% (`diff_files = []`)**; đồng thời `raw_sha256_all_match = true`, `interim_sha256_all_match = true`.
