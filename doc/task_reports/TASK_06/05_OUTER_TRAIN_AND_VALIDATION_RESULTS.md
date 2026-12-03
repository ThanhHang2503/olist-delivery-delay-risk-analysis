# 05 — KẾT QUẢ BASELINE TRÊN EFFECTIVE TRAIN & EFFECTIVE VALIDATION

## 1. Kết quả tại Ngưỡng tham chiếu `0.50` (`baseline_reference_metrics.csv`)

| Metric | Effective Train (`n=62,654`, `pos=8,505`) | Effective Validation (`n=11,560`, `pos=1,260`) | Trạng thái / Giải thích |
|---|---|---|---|
| `Average Precision (AP)` | `0.135746` | `0.108997` | Bằng đúng tỷ lệ dương quan sát mỗi tập |
| `ROC-AUC` | `0.500000` | `0.500000` | Bất lực phân biệt thứ tự rủi ro |
| `Brier Score` | `0.117319` | `0.097832` | `0.108997*(1-0.135746)^2 + 0.891003*0.135746^2` |
| `Log Loss` | `0.397165` | `0.347650` | Đo sai lệch xác suất hằng số |
| `Accuracy` | `0.864254` | `0.891003` | Ảo giác độ chính xác do dự đoán toàn bộ lớp `0` |
| `Balanced Accuracy` | `0.500000` | `0.500000` | Trung bình Recall+ (`0.0`) và Specificity (`1.0`) |
| `Recall+` | `0.000000` | `0.000000` | Bỏ sót `100%` đơn đánh giá thấp (`FN = 1,260`) |
| `Precision+` | `NaN` | `NaN` | `UNDEFINED_ZERO_PRED_POS` (`TP + FP = 0`) |
| `F1+` | `0.000000` | `0.000000` | Không phát hiện ca dương nào |
| `Macro F1` / `Weighted F1` | `0.463593` / `0.801324` | `0.471180` / `0.839646` | Phản ánh sự lệch lớp nặng nề |
| `MCC` | `NaN` | `NaN` | `UNDEFINED_ZERO_PRED_MARGIN` |
| `TN / FP / FN / TP` | `54,149 / 0 / 8,505 / 0` | `10,300 / 0 / 1,260 / 0` | Dự đoán `0` cho mọi đơn |

## 2. Tại sao không được chọn `Accuracy = 89.10%` làm thước đo chính?
Một mô hình hoàn toàn mù thông tin (`DummyClassifier(strategy="prior")`) đạt `Accuracy = 89.10%` trên `Effective Validation` chỉ bằng cách **bỏ qua toàn bộ `1,260` đơn hàng rủi ro (`Recall+ = 0.0`)**. Điều này minh chứng trực tiếp tại sao `Average Precision (0.108997)` cùng bộ `Recall+`, `F1+`, `Precision+` phải là tiêu chí trọng tâm của dự án.
