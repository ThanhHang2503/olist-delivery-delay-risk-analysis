# 06 — TỐI ƯU THRESHOLD & TIE-BREAK `DEC-030` TRÊN EFFECTIVE VALIDATION

## 1. Kết quả tối đa hóa `F1+` (`baseline_optimized_threshold_metrics.csv` & `baseline_threshold_analysis.csv`)
- Vì toàn bộ `11,560` đơn Validation cùng nhận một xác suất duy nhất $p_{\text{train}} = 0.135745523031$, hàm $F1^+(\tau)$ chỉ nhận hai trạng thái rời rạc:
  - Với mọi $\tau \le 0.135745523031$: dự đoán toàn bộ là `1` (`TN=0`, `FP=10,300`, `FN=0`, `TP=1,260`). Khi đó `Recall+ = 1.0`, `Precision+ = 1260 / 11560 = 0.108997`, `F1+ = 0.196568`, `Accuracy = 0.108997`, `Specificity = 0.0`, `FPR = 1.0`.
  - Với mọi $\tau > 0.135745523031$: dự đoán toàn bộ là `0` (`F1+ = 0.0`, `Recall+ = 0.0`).
- Áp dụng đúng tie-break `DEC-030` (`F1+ → Recall+ → Precision+ → threshold cao nhất`), thuật toán chọn $\tau^* = 0.135745523031$ — ngưỡng cao nhất trong nhóm tối đa hóa `F1+ = 0.196568`.

## 2. Nhãn quản trị: `BASELINE_THRESHOLD_ONLY`
- Ngưỡng `0.135746` chỉ minh họa trần `F1+` thụ động của chiến lược "cảnh báo tất cả mọi đơn hàng" (`FP = 10,300`, `FPR = 100%`) và **không** được ghi vào `selected_threshold` trong `configs/evaluation_config.yaml` (giữ `null` chờ TASK 08).
