# 19 — AUTOMATED TEST RESULTS REPORT (TASK 05.28)

Xem bộ kiểm thử TASK 05 tại [test_task05_experimental_setup.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task05_experimental_setup.py).

## 1. Kết quả chạy `pytest` hợp nhất toàn dự án (`TASK 00 – TASK 05`)

- **Lệnh kiểm thử:** `.\.venv\Scripts\python.exe -m pytest -v tests`
- **Tổng số test cases thực thi:** **`70`** (`70 passed`, `0 failed`, `0 skipped`).
  - [test_project_foundation.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_project_foundation.py): `23` tests (`PASS`).
  - [test_task01_data_audit.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task01_data_audit.py): `7` tests (`PASS`).
  - [test_task02_integration.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task02_integration.py): `8` tests (`PASS`).
  - [test_task03_eda.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task03_eda.py): `17` tests (`PASS`).
  - [test_task04_feature_engineering.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task04_feature_engineering.py): `8` tests (`PASS`).
  - [test_task05_experimental_setup.py](file:///D:/olist-delivery-delay-risk-analysis/tests/test_task05_experimental_setup.py): **`7` nhóm kiểm thử tích hợp** phủ toàn bộ checklist `A–M` (`PASS`):
    1. `test_group_a_approvals_decisions_and_w22_to_w30`: Kiểm tra `V1.6`, `TASK_04 = APPROVED`, `DEC-022..028`, `task04_correction_register` `W22–W30` PASS, tách riêng `No-item/Unknown-seller` (`756` đơn) khỏi `Single-seller` (`96,653`), `population_registry.csv`.
    2. `test_group_b_model_ready_integrity_and_contract`: Kiểm tra `raw` (`9/9`), `interim` (`12/12`), `processed` (`6/6`) SHA-256 bất biến, `94,472` đơn, Set A (`66`) & Set B (`93`), `experimental_data_contract.yaml`.
    3. `test_group_cd_temporal_split_ties_and_label_purging`: Kiểm tra chia tập trên `prediction_timestamp`, `0` trùng `order_id`/`timestamp`, kiểm thử đơn vị `_choose_group_boundary`, Outer Train/Val & Refit `label_available_at < Cutoff`, mẫu purge giữ nguyên trong nguồn.
    4. `test_group_e_expanding_window_cv`: Kiểm tra 5 expanding folds chỉ nằm trong `Nominal Train`, `0` mẫu Outer Val/Test, thứ tự thời gian, label cutoff fold & có đủ 2 lớp mỗi fold.
    5. `test_group_fg_preprocessing_fit_scope_and_outputs`: Kiểm tra `linear_preprocessor.joblib` & `tree_preprocessor.joblib` gắn `is_trained_classifier = False`, median fit chỉ từ Effective Train, 5 folds fit độc lập không dùng lại Outer Train, Tree không `StandardScaler`, `transformed_feature_names.csv` khớp số cột đầu ra, zero NaN/Inf.
    6. `test_group_hi_expanded_pit_and_training_serving_parity`: Kiểm tra 27/27 historical features ở Truncation Test (`3` mốc) & Perturbation Test (`4` kịch bản), `7/7` edge cases PIT, `11/11` mẫu Train `PARITY_PASS` (`93/93`), `validate_structured_order_payload` từ chối biến tương lai.
    7. `test_group_jklm_protocol_test_lock_performance_and_scope`: Kiểm tra `extract_positive_proba`, xử lý metric không xác định, cấu hình `EXP-PROP-02` (`ΔAP >= 0.005`, `seed=42`), `selected_main_model = null`, `selected_threshold = null`, `experiment_registry` chỉ `READY/PLANNED`, `psutil` Peak RSS `> 0`, **trống 100%** tại `models/`, `artifacts/metrics/`, `artifacts/predictions/`, `artifacts/tuning/`, `app/`, không `import streamlit`.

## 2. Sức khỏe phụ thuộc (Dependency Health)

- Thực thi `.\.venv\Scripts\python.exe -m pip check` sau chỉnh sửa cuối cùng: `No broken requirements found.`
