# 14 — ĐĂNG KÝ THEO DÕI CÁC MỤC CHUYỂN TIẾP TỪ TASK 05 (`W31–W35`)

Nguồn đối soát: [task05_followup_register.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/baseline/task05_followup_register.csv).

| Mã | Nội dung chuyển tiếp | Trạng thái trong TASK 06 | Bằng chứng đã xác minh |
|---|---|---|---|
| `W31` | Minh bạch tỷ lệ purge cao của Fold 5 (`39.15%`) | `COMPLETED` | Fold 5 báo cáo đủ `Val_Nominal=8,597`, `Val_Effective=5,231`, `Val_Purged=3,366 (39.15%)` trong `baseline_cv_fold_metrics.csv` |
| `W32` | Chuẩn hóa quy tắc Model Selection (`AP -> Recall+ -> F1+ -> Brier -> CV std -> runtime`) | `LOCKED_FOR_TASK_07_08` | Khóa trong `configs/evaluation_config.yaml` (`use_unrounded_metrics_for_ranking: true`); không chọn mô hình ở TASK 06 |
| `W33` | Khóa Final Refit Phương án A (`DEC-029`) & Threshold `DEC-030` | `LOCKED_AND_EXECUTED_BASELINE` | Fit chỉ trên `62,654` Effective Train; áp dụng tie-break trên `11,560` Effective Validation |
| `W34` | Ngân sách tuning `81/121/121/121` cho TASK 07 | `DOCUMENTED_FOR_TASK_07` | Giữ nguyên trong `PROJECT_REQUIREMENTS_V1.7.md` & `model_config.yaml`; `0` tuning chạy trong TASK 06 |
| `W35` | Kiểm tra tương thích Inference Contract & Serialization Reload | `COMPLETED_BASELINE_CONTRACT` | `dummy_prior.joblib` reload `Max_Abs_Diff=0.0`; `baseline_w35_contract_check.csv` `3/3 PASS`; sensitivity snapshot giữ cho TASK 09–12 |
