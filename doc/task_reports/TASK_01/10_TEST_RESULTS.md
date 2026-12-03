# 10 — KẾT QUẢ KIỂM THỬ TASK 01 (TASK 01.11)

## 1. Các lệnh kiểm thử đã chạy trong `.venv`

1. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m src.data_ingestion.acquire` (xác minh nguồn Kaggle & metadata version `2`, license `CC BY-NC-SA 4.0`).
2. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m src.data_ingestion.run_audit --skip-download` (chạy toàn bộ pipeline kiểm toán offline).
3. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m pytest -v D:\olist-delivery-delay-risk-analysis\tests` (30 tests gồm cả TASK 00 và TASK 01).
4. `D:\olist-delivery-delay-risk-analysis\.venv\Scripts\python.exe -m pip check` (lồng trong test `test_pip_check_clean`).
5. `git.exe status -s` (xác nhận không tạo commit hoặc push mới).

## 2. Kết quả chi tiết 32 hạng mục kiểm tra (Section 17)

| # | Hạng mục kiểm tra | Trạng thái | Minh chứng |
|---:|---|---|---|
| 1 | Project root đúng | PASS | `test_project_root_and_path_resolution` |
| 2 | Interpreter thuộc `.venv` | PASS | `test_main_entrypoint_and_venv` |
| 3 | Cấu hình trung tâm đọc được (V1.2, Public) | PASS | `test_config_validation` |
| 4 | Dataset có nguồn gốc xác định | PASS | `test_raw_dataset_files_and_source_metadata`, `dataset_source.json` |
| 5 | Đầy đủ 9 bảng dữ liệu dự kiến | PASS | `test_raw_dataset_files_and_source_metadata` |
| 6 | Các file CSV đọc được (0 malformed rows) | PASS | `dataset_inventory.csv` (`Readable=True` 9/9) |
| 7 | Schema và số lượng dòng/cột được kiểm kê | PASS | `schema_profile.csv` (52 cột), `dataset_inventory.csv` |
| 8 | Manifest có đầy đủ SHA-256 | PASS | `test_raw_manifest_sha256_integrity_unchanged` |
| 9 | Data Card được tạo | PASS | `test_metadata_documents_and_data_dictionary_coverage` |
| 10 | Data Dictionary bao phủ toàn bộ 52 cột | PASS | `len(dd_df) == len(schema_df) == 52` |
| 11 | Missing values được thống kê | PASS | `missing_values.csv` |
| 12 | Duplicate được kiểm tra | PASS | `duplicate_profile.csv` |
| 13 | Khóa chính được kiểm tra | PASS | `primary_key_audit.csv` |
| 14 | Khóa ngoại được kiểm tra | PASS | `foreign_key_audit.csv` |
| 15 | Cardinality được kiểm tra | PASS | `relationship_cardinality.csv` |
| 16 | Giá trị bất thường & outliers được kiểm tra | PASS | `invalid_values.csv`, `statistical_outliers.csv` |
| 17 | Timestamp được kiểm tra | PASS | `datetime_quality.csv` |
| 18 | Phân bố `order_status` được xác định | PASS | `order_status_profile.csv` |
| 19 | Phân bố `review_score` được xác định | PASS | `review_score_profile.csv` |
| 20 | Các trường hợp nhiều review được kiểm tra | PASS | `review_multiplicity.csv` |
| 21 | Target feasibility được đánh giá | PASS | `target_feasibility.csv` |
| 22 | Delivery data availability được đánh giá | PASS | `delivery_data_availability.csv` |
| 23 | ERD được tạo | PASS | `dataset_erd.mmd`, `dataset_erd.png` |
| 24 | Business question feasibility được đánh giá | PASS | `business_question_feasibility.csv` (19 câu hỏi) |
| 25 | Integration plan được tạo | PASS | `integration_plan.csv` (7 bước JOIN) |
| 26 | Mã nguồn kiểm toán có thể chạy lại | PASS | `test_inventory_rerun_is_idempotent_and_preserves_sha256` |
| 27 | SHA-256 của raw data trước và sau audit không đổi | PASS | `compute_sha256` khớp 9/9 với manifest |
| 28 | Không tạo dataset huấn luyện chính thức | PASS | `test_no_out_of_scope_artifacts_or_models_created` |
| 29 | Không tạo mô hình hoặc metrics giả | PASS | `test_no_out_of_scope_artifacts_or_models_created` |
| 30 | Không có commit hoặc push mới | PASS | `git status -s` |
| 31 | Các kiểm thử nền tảng TASK 00 vẫn PASS | PASS | `23/23` bài test TASK 00 PASSED |
| 32 | Không có dependency conflict | PASS | `test_pip_check_clean` (`No broken requirements found.`) |

## 3. Tổng kết Pytest
- Tổng số bài test thu thập: **30** (`23` của TASK 00 + `7` của TASK 01).
- Kết quả: **30/30 PASSED** (0 failed, 0 skipped).
