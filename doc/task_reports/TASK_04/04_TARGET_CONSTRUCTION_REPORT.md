# 04 — TARGET CONSTRUCTION REPORT (TASK 04.4)

Xem chi tiết tại [target_definition.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/target_definition.json), [target_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/target_distribution.csv), [target_conflict_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/target_conflict_audit.csv) và [model_targets.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/model_targets.parquet).

## 1. Quy tắc & Phân bố Target (`target_low_review`)
- `1` nếu `review_score in {1, 2}`, `0` nếu `review_score in {3, 4, 5}`, `NA` nếu thiếu (`768` đơn) hoặc ngoài miền `[1, 5]`. Giữ quy tắc review mới nhất (`selected_review_*`).
- **Tỷ lệ trên `POP_HAS_REVIEW` (`98,673`):** `14,495` dương (`14.69%`, 95% CI `[14.47%, 14.91%]`).
- **Tỷ lệ trên quần thể mô hình chính thức `POP_MODEL_ELIGIBLE_T1` (`94,472`):** `12,140` dương (`12.8504%`, 95% CI `[12.64%, 13.07%]`) và `82,332` âm (`87.1496%`).

## 2. Xung đột đa review & Giới hạn đại diện
- Trong `94,472` đơn hợp lệ có **`86`** đơn mang cờ `has_review_binary_conflict = True` (`48` dương, `55.81%`). Toàn bộ được **giữ lại** kèm cờ metadata trong `model_targets.parquet` phục vụ phân tích độ nhạy ở TASK 09.
- **Tuyên bố phạm vi:** `target_low_review` là tín hiệu không hài lòng đại diện, không phải dữ liệu hoàn trả vật lý thực tế. Không đưa `target_low_review` hay bất kỳ cột review nào vào `Feature Set A` hoặc `Feature Set B`.
