# 16 — MODEL SELECTION & THRESHOLD PROTOCOL REPORT (TASK 05.19 & 05.20)

Xem cấu hình khóa tại [evaluation_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/evaluation_config.yaml) và helper ngưỡng tại [threshold_protocol.py](file:///D:/olist-delivery-delay-risk-analysis/src/evaluation/threshold_protocol.py).

## 1. Quy trình lựa chọn mô hình chính duy nhất (TASK 08 — chỉ dùng CV & `Effective Validation`)

1. **Thứ tự ưu tiên xếp hạng:** `Average Precision (PR-AUC)` → `Recall+` → `F1+`, kết hợp đánh giá `Brier Score`, độ ổn định qua 5 fold CV, `Runtime`, `Peak RSS`, độ phức tạp, khả năng giải thích (`SHAP`) và `Training–Serving Parity` trên Streamlit.
2. **Quy tắc tie-break xác định trước (khi hiệu suất gần nhau):** `higher_effective_validation_ap` → `lower_brier_score` → `lower_cv_ap_std` → `simpler_interpretability_and_lower_runtime`. Lưu ý không tự động áp dụng ngưỡng `ΔAP = 0.005` của riêng `EXP-PROP-02` cho phép so sánh giữa các họ mô hình khác nhau trừ khi được duyệt.
3. **Test tuyệt đối không tham gia lựa chọn:** Chỉ được mở Test ở TASK 08 **sau khi** đã khóa cố định: (1) mô hình chính, (2) bộ đặc trưng, (3) preprocessing pipeline, (4) hyperparameters và (5) threshold.

## 2. Giao thức lựa chọn Threshold (`selected_threshold = null` ở TASK 05)

- **Bốn phương án ứng viên đánh giá trên `Effective Validation`:**
  1. `Reference_0.50`: Mốc tham chiếu xác suất `0.50` (không mặc định tối ưu).
  2. `Max_Validation_F1_Positive`: Tối ưu hóa `F1+` trên `Effective Validation`.
  3. `Min_Recall_Constraint`: Ngưỡng đạt `Recall+ >= ngưỡng tối thiểu` có `Precision+` tốt nhất (nếu được duyệt).
  4. `Hypothetical_Cost_Sensitive` (`Total_Cost = FP * Cost_FP + FN * Cost_FN`): Chỉ dùng cho phân tích độ nhạy kịch bản giả định (`(1, 3)`, `(1, 5)`...) ở TASK 08–09, ghi rõ **không phải chi phí doanh nghiệp thực tế của Olist**.

## 3. Đề xuất hai phương án Final Refit trước khi đánh giá Test

- **Phương án A (Đề xuất chính):** Giữ nguyên mô hình tốt nhất đã huấn luyện trên `Effective Train` (`62,654`) với threshold tối ưu đã chọn trên `Effective Validation` (`11,560`). Ưu điểm: bảo toàn hiệu chuẩn xác suất và ngưỡng khớp 100% giữa Validation và Test, không phát sinh rò rỉ hậu kiểm calibration.
- **Phương án B (Đối chiếu chờ duyệt nếu chọn):** Sau khi khóa mô hình & hyperparameters trên Validation, refit trên `Final Refit Candidates` (`77,642` đơn `Train + Val` có nhãn khả dụng `< C_test`), kèm quy trình cross-fitted OOF calibration trên `77,642` đơn trước khi khóa threshold (tuyệt đối không dùng Test).
