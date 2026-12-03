# 19 — MODEL-READY DATASET REPORT (TASK 04.19)

Xem hợp đồng dữ liệu đầu ra tại [model_ready_data_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/model_ready_data_contract.yaml) và danh mục SHA-256 tại [processed_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/processed_data_manifest.csv).

## 1. Bảng dữ liệu `data/processed/` đã bàn giao

| Tệp Parquet | Số dòng | Số cột | Nội dung & Vai trò |
|---|---:|---:|---|
| [feature_set_a.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_a.parquet) | `94,472` | `67` | `order_id` + `66` đặc trưng cơ sở tại `T1` (`Feature Set A` — Control Group của `EXP-PROP-02`) |
| [feature_set_b.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_b.parquet) | `94,472` | `94` | `order_id` + `93` đặc trưng (`66` cơ sở + `16` Seller PIT + `11` Route PIT — `Feature Set B`) |
| [model_targets.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/model_targets.parquet) | `94,472` | `13` | `target_low_review`, `review_score`, `prediction_timestamp` (`T1`), `label_available_at`, `order_purchase_timestamp`, cờ xung đột review |
| [model_eligibility.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/model_eligibility.parquet) | `99,441` | `12` | Phễu loại trừ 8 bước đầy đủ cho toàn bộ `99,441` đơn hàng gốc kèm lý do loại trừ |
| [seller_historical_features.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/seller_historical_features.parquet) | `94,472` | `17` | `order_id` + `16` đặc trưng lịch sử người bán Point-in-Time |
| [route_historical_features.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/route_historical_features.parquet) | `94,472` | `12` | `order_id` + `11` đặc trưng lịch sử tuyến vận chuyển Point-in-Time |

## 2. Xác nhận trạng thái tiền xử lý (`UNFITTED_RAW_MODEL_READY_NO_LEAKAGE`)

- **Đơn vị quan sát:** `100%` khớp duy nhất cấp `order_id` (`94,472` đơn hợp lệ ở cả 5 tệp đặc trưng/target; `99,441` ở bảng eligibility).
- **Không chia tập & Không fit sớm:** Toàn bộ giá trị missing nghiệp vụ/cold-start và biến phân loại được giữ nguyên dạng gốc (`unfitted`), chưa thực hiện `SimpleImputer`, `StandardScaler` hay `OneHotEncoder`/`OrdinalEncoder` trước bước chia tập thời gian ở TASK 05.
- **Tài liệu schema & lineage kèm theo:** [feature_set_a_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_set_a_schema.json), [feature_set_b_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_set_b_schema.json), [model_feature_lineage.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/model_feature_lineage.csv), [feature_group_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_group_registry.csv).
