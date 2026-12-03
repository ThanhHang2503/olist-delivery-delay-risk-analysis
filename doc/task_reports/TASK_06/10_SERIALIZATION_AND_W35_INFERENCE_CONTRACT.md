# 10 — ĐÓNG GÓI MODEL SERIALIZATION & HỢP ĐỒNG INFERENCE (`W35`)

## 1. Tài liệu & Artifact trong `models/baseline/`
- [dummy_prior.joblib](file:///D:/olist-delivery-delay-risk-analysis/models/baseline/dummy_prior.joblib): `4,985` bytes, `SHA256 = e248bd347c17382b4b0b3164a951bde43092544cb6bc0a67ba220262d187f14c`.
- [model_metadata.json](file:///D:/olist-delivery-delay-risk-analysis/models/baseline/model_metadata.json), [model_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/models/baseline/model_config.yaml), [model_card.md](file:///D:/olist-delivery-delay-risk-analysis/models/baseline/model_card.md), [model_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/models/baseline/model_manifest.csv).

## 2. Kiểm chứng Reload Parity & W35 Contract
- [baseline_serialization_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/baseline/baseline_serialization_validation.csv): Reload `dummy_prior.joblib` dự đoán trên toàn bộ `11,560` đơn Validation cho `Max_Abs_Diff = 0.0`, `Exact_Parity = True`, `Status = PASS`.
- [baseline_w35_contract_check.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/baseline/baseline_w35_contract_check.csv):
  1. Payload nghiệp vụ hợp lệ (`Order + Items + Payments`) đi qua `validate_structured_order_payload` → `build_inference_features_from_payload(..., feature_set="A")` sinh chuẩn `66` đặc trưng (`shape=(1, 67)` có `order_id`).
  2. Truyền vào `dummy_prior.joblib` đã reload trả đúng xác suất tiên nghiệm `0.135745523031` (`abs_diff = 0.00e+00`).
  3. Truyền trường hậu sự kiện (`is_late = 1`) bị từ chối với `ValueError`.
- Hợp đồng ngưỡng tham chiếu cho TASK 07–08 được ghi tại [baseline_reference_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/baseline_reference_contract.yaml).
