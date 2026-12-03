# 04 — BÁO CÁO THIẾT LẬP CẤU HÌNH TRUNG TÂM

## 1. Danh sách tệp cấu hình trong `configs/`

| Tệp | Đường dẫn | Vai trò |
|---|---|---|
| `project_config.yaml` | `configs/project_config.yaml` | Thông tin đề tài, sinh viên, danh mục đường dẫn chuẩn, định nghĩa dataset, quy tắc target và phạm vi ứng dụng Streamlit. |
| `experiment_config.yaml` | `configs/experiment_config.yaml` | Thiết lập seed, chiến lược chia dữ liệu theo thời gian, time-aware CV, kiểm soát leakage, bộ metrics, cấu hình CPU runtime và các trường placeholder `null`. |
| `model_config.yaml` | `configs/model_config.yaml` | Danh sách Baseline (`DummyClassifier`) và 4 mô hình ứng viên (`LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`, `LGBMClassifier`), trường `selected_main_model: null`. |

## 2. Cơ chế quản lý đường dẫn và đọc cấu hình

- `src/utils/paths.py`: Dùng `pathlib.Path(__file__).resolve().parents[2]` để xác định động `project_root` và `resolve_project_path()` để chuẩn hóa mọi đường dẫn tương đối, hoàn toàn không hard-code đường dẫn tuyệt đối của máy cá nhân trong logic nghiệp vụ.
- `src/utils/config_loader.py`: Dùng `yaml.safe_load` để đọc và kiểm tra cấu trúc từ điển của từng tệp cấu hình.

## 3. Các thông số đã thiết lập theo bản đặc tả V1.1

### Dataset & Target (`project_config.yaml`)
- Dataset: `Brazilian E-Commerce Public Dataset by Olist` (`short_name: Olist`).
- Đơn vị quan sát: `order_id`.
- Đường dẫn dữ liệu thô: `data/raw_data`; dữ liệu đã xử lý: `data/processed`.
- Target đại diện: tín hiệu trải nghiệm tiêu cực của khách hàng (`review_score <= 2` là lớp dương `1`; `review_score > 2` là lớp âm `0`).
- Đơn không có đánh giá (`missing_review_handling: separate_analysis`) và đơn bị hủy (`canceled_order_handling: separate_analysis`) được tách riêng để phân tích.
- `claim_actual_return: false` (không tự gán nhãn hoàn trả thực tế).

### Thực nghiệm & Kiểm soát rò rỉ (`experiment_config.yaml`)
- `random_seed: 42`.
- `split.method: temporal`, `split.time_column: order_purchase_timestamp`, `split.shuffle: false`.
- Tỷ lệ chia tập: `train_ratio: 0.70`, `validation_ratio: 0.15`, `test_ratio: 0.15` (tổng bằng `1.0`).
- `use_test_for_tuning: false`, `use_test_for_model_selection: false`.
- `cross_validation.strategy: time_aware`.
- `leakage_control`: phân biệt phân tích sau giao hàng và dự báo sớm trước giao hàng; cấm đặc trưng tương lai trong bài toán dự báo sớm.
- `primary_metrics`: `pr_auc`, `recall_positive`, `f1_positive`.
- `secondary_metrics`: `accuracy`, `precision_positive`, `macro_f1`, `roc_auc`, `brier_score`, `training_time_sec`, `inference_time_sec`.
- `runtime`: `device_preference: cpu`, `n_jobs_recommended: 4`.

### Mô hình & Ứng dụng (`model_config.yaml` & `project_config.yaml`)
- Baseline: `DummyClassifier`.
- 4 mô hình ứng viên: `LogisticRegression`, `DecisionTreeClassifier`, `RandomForestClassifier`, `LGBMClassifier`.
- Ứng dụng: `framework: streamlit`, `language: Vietnamese`, `num_main_pages: 4`, 7 tab nội bộ tại Trang 03; `online_deployment_required: false`, `use_power_bi: false`, `use_llm_or_chatbot_for_insights: false`.

## 4. Các thông số chưa xác định trước (giữ giá trị `null`)

Tuân thủ nguyên tắc trung thực khoa học, các thông số sau **không** được thiết lập trước trong `TASK 00`:

- `best_model: null` (chỉ xác định tại `TASK 08`).
- `best_hyperparameters: null` (chỉ xác định tại `TASK 07`).
- `optimal_threshold: null` (chỉ xác định trên tập Validation tại `TASK 08`).
- `final_feature_list: null` (chỉ xác định sau kiểm soát leakage tại `TASK 04`).
- `experimental_results: null` (chỉ sinh từ dữ liệu thật từ `TASK 06` trở đi).
- `selected_main_model: null` (trong `model_config.yaml`, chốt tại `TASK 08`).

## 5. Cách sử dụng cấu hình trong các task tiếp theo

- Các module ở `TASK 01` – `TASK 12` sẽ gọi `src.utils.config_loader.load_all_configs()` và `src.utils.paths.resolve_project_path()` để lấy đường dẫn dữ liệu, seed, tỷ lệ split, danh sách metrics và định nghĩa mô hình từ một nguồn duy nhất (`Single Source of Truth`).
- Không ghi đè các giá trị cốt lõi bằng hằng số cứng trong script phân tích hay trang Streamlit.
