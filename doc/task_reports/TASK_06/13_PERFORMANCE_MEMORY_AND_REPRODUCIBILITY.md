# 13 — HIỆU NĂNG, BỘ NHỚ (`PEAK RSS`) & KHẢ NĂNG TÁI LẬP

## 1. Thời gian thực thi & Hồ sơ bộ nhớ (`baseline_runtime.csv`, `baseline_memory_profile.csv`)
- Đo bằng `ResourceMonitor` (`psutil` đơn tiến trình + `tracemalloc`):
  - `Outer_Fit_DummyClassifier`: `~0.26s` (`62,654` đơn).
  - `Outer_Predict_Effective_Train` / `Validation`: `~0.016s` / `~0.017s`.
  - `CV_5Fold_Total`: `~13.57s` (gồm tải/chuẩn bị từng fold, fit, predict và verification).
  - `Visualization_12_Figures`: `~25.74s` (12 biểu đồ 300 DPI).
  - `Peak_RSS_MB`: `724.97 MB` (trên `Run 2` của kiểm thử tái lập; `717.42 MB` ở lần chạy đầu tiên); `Tracemalloc_Peak_MB`: `296.34 MB` (`297.57 MB` ở lần đầu).
  - Tổng thời gian pipeline đầu cuối: `54.24s` (Run 1) / `81.07s` (Run 2 kèm overhead `tracemalloc` phiên nối tiếp).

## 2. Kiểm chứng tái lập 2 lần chạy (`baseline_reproducibility.csv`)
- Thực hiện `14 / 14` kiểm tra giữa 2 lần chạy độc lập đều đạt **`PASS`**:
  - `Train_Prior_Class_1_Parity`, `Opt_F1_Threshold_Parity`, `Validation_AP_Parity`, `Validation_Score_Vector_Parity` (`11,560`), `OOF_Score_Vector_Parity` (`39,521`), `CV_Fold_AP_And_Summary_Parity` (`5` folds): `Abs_Diff = 0.0`.
  - `SHA256` trùng khớp `100%` cho `models/baseline/dummy_prior.joblib`, `baseline_metrics.json`, `baseline_cv_summary.csv`, `baseline_validation_predictions.parquet`, `baseline_oof_predictions.parquet`, `baseline_theoretical_verification.csv`, cùng tập con metric định danh trong `baseline_metrics.csv` và `baseline_cv_fold_metrics.csv` (loại trừ riêng các cột thời gian wall-clock và RSS biến thiên tự nhiên theo hệ điều hành).
