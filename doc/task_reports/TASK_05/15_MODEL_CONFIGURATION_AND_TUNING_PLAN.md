# 15 — MODEL CONFIGURATION & TUNING PLAN REPORT (TASK 05.18)

Xem danh mục cấu hình tại [model_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/model_config.yaml), [model_configuration_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/model_configuration_registry.csv), [hyperparameter_search_space.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/hyperparameter_search_space.csv), [experiment_budget_estimation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/experiment_budget_estimation.csv), [experiment_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/experiment_registry.csv) và factory chưa fit tại [pipeline_factory.py](file:///D:/olist-delivery-delay-risk-analysis/src/preprocessing/pipeline_factory.py).

## 1. Năm phương pháp chuẩn bị sẵn (`READY_UNFITTED` — ZERO `.fit()` trong TASK 05)

| Model_ID | Vai trò | Thư viện / Lớp | Preprocessor Family | Task triển khai |
|---|---|---|---|---|
| `dummy_classifier` | Baseline | `sklearn.dummy.DummyClassifier` | `DUMMY_PREPROCESSOR` | TASK 06 |
| `logistic_regression` | Candidate 1 | `sklearn.linear_model.LogisticRegression` | `LINEAR_PREPROCESSOR` | TASK 07 |
| `decision_tree` | Candidate 2 | `sklearn.tree.DecisionTreeClassifier` | `TREE_PREPROCESSOR` | TASK 07 |
| `random_forest` | Candidate 3 | `sklearn.ensemble.RandomForestClassifier` | `TREE_PREPROCESSOR` | TASK 07 |
| `lightgbm` | Candidate 4 | `lightgbm.LGBMClassifier` | `TREE_PREPROCESSOR` | TASK 07 |

## 2. Search Space & Ngân sách tài nguyên CPU (`4 cores / 8 threads / 23.69 GB RAM`)

Để chống oversubscription CPU (`max_recommended_n_jobs = 4`): nhóm estimator đơn luồng (`LogisticRegression`, `DecisionTree`) dùng `Search_Outer_n_jobs = 4`; nhóm estimator đa luồng (`RandomForest`, `LightGBM`) đặt `Estimator_n_jobs = 4` với `Search_Outer_n_jobs = 1`:

| Model_ID | Tổng tổ hợp lưới | Cấu hình đánh giá / bộ | Folds | Tổng số lần fit / bộ | Chiến lược Search |
|---|---:|---:|---:|---:|---|
| `dummy_classifier` | `2` (`prior`, `most_frequent`) | `2` | `0` | `1` | Baseline fit duy nhất (TASK 06) |
| `logistic_regression` | `16` | `16` | `5` | `81` | `GridSearch` vét cạn |
| `decision_tree` | `540` | `24` | `5` | `121` | `Bounded RandomizedSearch (n_iter=24)` |
| `random_forest` | `192` | `24` | `5` | `121` | `Bounded RandomizedSearch (n_iter=24)` |
| `lightgbm` | `11,664` | `24` | `5` | `121` | `Bounded RandomizedSearch (n_iter=24)` |

- Tất cả experiment trong `experiment_registry.csv` đều ở trạng thái **`READY`** (TASK 06) hoặc **`PLANNED`** (TASK 07–09). Chưa có bất kỳ mô hình hoặc hyperparameter nào được chọn trước.
