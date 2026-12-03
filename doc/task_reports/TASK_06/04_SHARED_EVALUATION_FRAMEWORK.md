# 04 — FRAMEWORK ĐÁNH GIÁ DÙNG CHUNG CHO NĂM MÔ HÌNH (`src/evaluation/`)

## 1. Kiến trúc các module dùng chung (TASK 06–09)
- [metric_definitions.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/metric_definitions.py): Rút trích xác suất lớp dương theo `model.classes_` (`extract_positive_proba`) tránh đảo nhãn khi thứ tự lớp khác `[0, 1]`.
- [classification_metrics.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/classification_metrics.py): Chuẩn hóa `confusion_matrix(..., labels=[0, 1])`, quy tắc `y_score >= threshold` (`compute_threshold_metrics`), xử lý không bịa số khi mẫu số bằng 0 (`Precision+`, `NPV`, `MCC` trả `NaN` kèm `undefined_metric_flag` và chi tiết).
- [probability_evaluation.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/probability_evaluation.py): Tính `Average Precision`, `ROC-AUC`, `Brier Score`, `Log Loss`, `Mean Predicted Prob`, `Observed Prevalence`, `Abs Calibration Gap`, PR curve, ROC curve và calibration bins không bịa bin rỗng.
- [threshold_selection.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/threshold_selection.py): Quét chính xác $O((N+K)\log N)$ bằng mảng tích lũy trên toàn bộ ngưỡng chuyển tiếp + `0.50` + lưới bổ sung, thực thi tie-break `DEC-030` (`F1+ → Recall+ → Precision+ → threshold`).
- [model_evaluator.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/model_evaluator.py): Hàm hợp nhất `evaluate_binary_classifier` xuất `LONG_METRIC_COLUMNS` (`19` cột chuẩn hóa dùng xuyên suốt cho cả 5 mô hình ở TASK 06–09).
- [evaluation_visualization.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/evaluation_visualization.py): Trình sinh biểu đồ 300 DPI tiếng Việt có `figure_manifest.csv`.
