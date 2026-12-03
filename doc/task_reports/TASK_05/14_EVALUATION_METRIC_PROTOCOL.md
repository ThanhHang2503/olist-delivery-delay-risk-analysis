# 14 — EVALUATION METRIC PROTOCOL REPORT (TASK 05.17)

Xem từ điển metric chuẩn hóa tại [model_metric_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/model_metric_registry.csv), kết quả kiểm tra công thức trên fixture tổng hợp tại [metric_definition_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/metric_definition_validation.csv), mã nguồn tại [metric_definitions.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/metric_definitions.py) và cấu hình [evaluation_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/evaluation_config.yaml).

## 1. Phân cấp Metric chính thức (khóa trước huấn luyện)

- **Metric chính (Primary):** **`Average Precision` (`PR-AUC / AP`)** thông qua `sklearn.metrics.average_precision_score(y_true, y_score, pos_label=1)`. Báo cáo ghi rõ sử dụng `Average Precision` (phân biệt với quy tắc hình thang nếu tính thêm).
- **Metric ưu tiên hỗ trợ:** `Recall (Positive = 1)`, `F1-Score (Positive = 1)`, `Precision (Positive = 1)`.
- **Metric bổ sung:** `Accuracy`, `Balanced Accuracy`, `Macro-F1`, `ROC-AUC`, `Brier Score`, `Specificity`, `FPR`, `FNR`, `Confusion Matrix`, `Training Time`, `Inference Time`, `Model Size`, `Peak RSS (psutil)`, cùng đặc tính giải thích được (`Explainability`).

## 2. Chuẩn trích xuất xác suất & xử lý trường hợp không xác định

- Hàm `extract_positive_proba(model, X, positive_label=1)` luôn tra cứu `list(model.classes_).index(1)` thay vì giả định chỉ số cột `1`.
- Hàm `compute_binary_classification_metrics` xử lý minh bạch trường hợp không có mẫu dương/âm (`UNDEFINED_SINGLE_CLASS` → `AP/ROC-AUC = NaN`) hoặc không có dự đoán dương (`TP + FP = 0` → `Precision+ = NaN`) thay vì ép về `0` hoặc `1`.
- Đã xác minh trên `3` fixture kỹ thuật tổng hợp (`metric_definition_validation.csv`: `3/3 PASS`, tuyệt đối **không** chứa metrics mô hình thật).
