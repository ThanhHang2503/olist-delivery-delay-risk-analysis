# 12 — THEO DÕI THỰC NGHIỆM & BẢNG SO SÁNH MÔ HÌNH (`EXPERIMENT TRACKING`)

## 1. Cập nhật Registry thực nghiệm ([experiment_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/experiment_registry.csv))
- `EXP_TASK_06_DUMMY_CLASSIFIER_SET_A`: Chuyển sang `COMPLETED` (`strategy=prior`, `random_state=42`, `EXPANDING_5FOLD_V1`, bằng chứng `models/baseline/dummy_prior.joblib`).
- `EXP_TASK_06_DUMMY_CLASSIFIER_SET_B`: Chuyển sang `COMPLETED` (xác nhận bất biến với Set A theo `DEC-031`).
- Toàn bộ `8` thí nghiệm `TASK_07` (`Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM` trên Set A/B) và `4` thí nghiệm `TASK_09` (`EXP_PROP_02_ABLATION_A/B1/B2/B3`) **giữ nguyên `PLANNED`**.
- Nhật ký chạy cụ thể cho `EXP-BASELINE-PRIOR-OUTER` và `EXP-BASELINE-PRIOR-CV` được lưu tại `artifacts/tables/baseline/experiment_runs_log.csv`.

## 2. Bảng so sánh mô hình hợp nhất ([model_comparison_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/metrics/model_comparison_registry.csv))
- Gồm `10` dòng:
  - `2` dòng `COMPLETED` cho `dummy_prior` (`reference_0.50` và `BASELINE_THRESHOLD_ONLY_MAX_F1`) với đầy đủ số liệu thật từ `Effective Validation` và `CV AP Mean ± Std`.
  - `8` dòng của `4` mô hình ứng viên × Set `A/B` giữ nghiêm ngặt `Status = NOT_TRAINED` và toàn bộ cột số là `NaN` (`0` số liệu giả).
