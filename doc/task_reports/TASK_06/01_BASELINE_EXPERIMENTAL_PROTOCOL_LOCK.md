# 01 — KHÓA GIAO THỨC THỰC NGHIỆM BASELINE (`DEC-029–DEC-033`, `W31–W35`)

## 1. Cấu hình thực nghiệm đã khóa
- [baseline_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/baseline_config.yaml): Khóa mô hình `dummy_prior` (`sklearn.dummy.DummyClassifier`, `strategy="prior"`, `random_seed=42`, lớp dương `1`, lớp âm `0`, quy tắc `y_score >= threshold`).
- [evaluation_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/evaluation_config.yaml): Khóa `DEC-029` (Option A — fit trên `Effective Train` `62,654` đơn, chọn mô hình/threshold trên `Effective Validation` `11,560` đơn, **không refit** trên `77,642` Train+Val candidates), `DEC-030` (tie-break deterministic `F1+ → Recall+ → Precision+ → threshold` cao nhất) và `W32` (xếp hạng không làm tròn `AP → Recall+ → F1+ → Brier → CV stability → complexity/runtime`). `selected_threshold` giữ `null`.
- [model_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/model_config.yaml): Khóa `dummy_classifier` (`strategy: ["prior"]`), giữ nguyên không gian tìm kiếm 4 mô hình ứng viên cho TASK 07 (`81/121/121/121` fits khi tính cộng tổng theo kế hoạch), `selected_main_model` giữ `null`.

## 2. Ranh giới nghiêm ngặt trong TASK 06
- Chỉ fit duy nhất `DummyClassifier(strategy="prior", random_state=42)`.
- Không fit Logistic Regression, Decision Tree, Random Forest, LightGBM; không chạy hyperparameter search; không truy cập tập Test (`14,171` đơn) để tính metrics hay sinh predictions.
