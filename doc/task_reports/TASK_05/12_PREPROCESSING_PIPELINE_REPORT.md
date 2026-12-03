# 12 — PREPROCESSING PIPELINE REPORT (TASK 05.15)

Xem cấu hình tại [preprocessing_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/preprocessing_config.yaml), mã nguồn tại [model_preprocessing.py](file:///D:/olist-delivery-delay-risk-analysis/src/preprocessing/model_preprocessing.py), [pipeline_factory.py](file:///D:/olist-delivery-delay-risk-analysis/src/preprocessing/pipeline_factory.py), [preprocessing_validation.py](file:///D:/olist-delivery-delay-risk-analysis/src/preprocessing/preprocessing_validation.py), kiểm toán tại [preprocessing_leakage_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/preprocessing_leakage_audit.csv), [preprocessing_fit_scope_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/preprocessing_fit_scope_audit.csv) và sơ đồ [07_preprocessing_pipeline_architecture.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/07_preprocessing_pipeline_architecture.png).

## 1. Ba kiến trúc Pipeline tách bạch theo họ mô hình

- **`LINEAR_PREPROCESSOR` (cho `Logistic Regression`):** `Median Impute + StandardScaler(with_mean=False)` cho `num_scale` + `Median Impute` (không scaling) cho `num_pass` (binary/cyclical) + `Constant('__MISSING__') + OneHotEncoder(handle_unknown="ignore")` cho `cat`.
- **`TREE_PREPROCESSOR` (cho `Decision Tree`, `Random Forest`, `LightGBM`):** Giữ nguyên đơn vị số học (`Median Impute` trên numeric, không `StandardScaler`) + `OneHotEncoder(handle_unknown="ignore")` cho `cat`.
- **`DUMMY_PREPROCESSOR` (cho `Dummy Classifier`):** Chỉ truyền qua đặc trưng tối thiểu tương thích API trên đúng cùng quần thể, không lộ target hoặc metadata.

## 2. Xác nhận Fit Scope, Chống Rò Rỉ & Artifact lưu trữ

- **Outer Effective Train vs Validation (`preprocessing_leakage_audit.csv`):** `100%` khớp median của riêng `Effective Train` (`62,654` đơn), khác với `Effective Validation` (`11,560` đơn); `0` giá trị `NaN`/`Inf` sau transform.
- **CV Fold Isolation (`preprocessing_fit_scope_audit.csv`):** Cả `5/5` fold xác nhận `Outer_Train_Reused = False` và `Train_Median_Matches_Imputer = True` với số chiều OHE riêng từng fold (`500, 531, 540, 551, 572`) thay vì `590` của Outer Train.
- **Lưu trữ kiểm chứng (`artifacts/preprocessing/`):** `linear_preprocessor.joblib`, `tree_preprocessor.joblib` và `transformed_feature_names.csv` cho cả Set A và Set B đều được gắn cờ `artifact_type = "PREPROCESSOR_ONLY"` và `is_trained_classifier = False` (`NOT_A_TRAINED_CLASSIFIER`). Tuyệt đối **không** có mô hình phân loại nào được fit trong TASK 05.
