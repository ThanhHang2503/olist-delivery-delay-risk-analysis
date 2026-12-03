# 20 — AUTOMATED TEST RESULTS (TASK 04.20)

Xem bộ kiểm thử TASK 04 tại [test_task04_feature_engineering.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task04_feature_engineering.py).

## 1. Tổng hợp kết quả `pytest` toàn dự án (TASK 00 – TASK 04)

- **Lệnh kiểm thử:** `.\.venv\Scripts\python.exe -m pytest -v tests`
- **Tổng số test cases thu thập và thực thi:** **`63`** (không bỏ qua test nào).
  - [test_project_foundation.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_project_foundation.py): `23` tests (`PASS`).
  - [test_task01_data_audit.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task01_data_audit.py): `7` tests (`PASS` — bổ sung nhận thức trạng thái `TASK_04` cho kiểm tra `data/processed/` while giữ nghiêm ngặt `models/`, `artifacts/metrics/`, `artifacts/predictions/`, `artifacts/tuning/`, `app/` trống).
  - [test_task02_integration.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task02_integration.py): `8` tests (`PASS`).
  - [test_task03_eda.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task03_eda.py): `17` tests (`PASS`).
  - [test_task04_feature_engineering.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task04_feature_engineering.py): **`8` nhóm test tích hợp** bao phủ toàn bộ nhóm tiêu chí kiểm toán `A–M` (`PASS`):
    1. `test_group_a_specs_decisions_and_w15_to_w21`: Kiểm tra đặc tả `V1.5`, `DEC-015..017`, đối soát W16 (`2018-06`), W18 (`756` đơn itemless) và `hypothesis_registry.csv` (`13` `Test_ID`).
    2. `test_group_b_raw_and_interim_integrity`: Kiểm tra `raw` (`9/9`) và `interim` (`12/12`) SHA-256 bất biến tuyệt đối (`99,441` dòng `clean_orders.parquet`).
    3. `test_group_c_target_and_label_availability`: Kiểm tra `model_targets.parquet` (`94,472`), tỷ lệ dương `12,140`, `86` đơn xung đột review và `label_available_at > prediction_timestamp`.
    4. `test_group_d_prediction_cutoff_t1`: Kiểm tra toàn bộ `94,472` đơn có `order_approved_at == prediction_timestamp >= order_purchase_timestamp`, không giao cho carrier/khách trước `T1` (bao gồm `8` đơn delivered thiếu ngày giao thực tế).
    5. `test_group_e_feature_set_a_and_availability`: Kiểm tra `feature_availability_registry_v2.csv` (`126` cột), `66` đặc trưng Set A, không trùng blacklist/target/post-event, không chứa `Inf` hay hằng số.
    6. `test_group_fgh_point_in_time_truncation_and_perturbation`: Kiểm tra `0` vi phạm Point-in-Time trên `94,472` đơn, Truncation Test (`3` mốc, `Max_Abs_Diff = 0.0`), Perturbation Test (`48,677` dòng tương lai, `Max_Abs_Diff = 0.0`), `5/5` mẫu khớp thủ công, cold-start `NaN`, cùng unit test tổng hợp kiểm tra biên bằng đúng timestamp (`<` strict) và tự loại trừ (`Order_ID != Current_Order_ID`) qua `compute_single_order_historical_features`.
    7. `test_group_ij_feature_set_alignment_and_exp02_protocol`: Kiểm tra khớp `order_id` 1-1 giữa Set A (`66` features), Set B (`93` features), `model_targets` (`94,472` dòng) và tài liệu giao thức `EXP_02_HISTORICAL_FEATURES_PROTOCOL.md`.
    8. `test_group_klm_contracts_reproducibility_and_scope_boundaries`: Kiểm tra hợp đồng suy diễn/model-ready (`UNFITTED_RAW_MODEL_READY_NO_LEAKAGE`), `processed_data_manifest.csv` (`6` tệp), `fe_reproducibility_check.json` (`diff_files = []`), module `src/feature_engineering/` không `import streamlit`, không có file huấn luyện mô hình/UI hay split `train/val/test.csv`.

## 2. Kết quả kiểm tra tính tương thích gói (Dependency Health)

- Thực thi `.\.venv\Scripts\python.exe -m pip check` sau chỉnh sửa cuối cùng: không phát hiện xung đột phụ thuộc (`No broken requirements found.`).
