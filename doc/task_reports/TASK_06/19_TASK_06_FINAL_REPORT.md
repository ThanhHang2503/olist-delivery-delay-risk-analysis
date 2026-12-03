# 19 — BÁO CÁO TỔNG KẾT TASK 06: DUMMY CLASSIFIER BASELINE & EVALUATION FRAMEWORK

- **Đề tài:** Phân Tích Ảnh Hưởng Của Độ Trễ Giao Hàng Đến Rủi Ro Hoàn Trả Đơn Hàng Trong Thương Mại Điện Tử (`Delivery Delay & Return Risk Analysis`)
- **Sinh viên:** Bùi Thị Thanh Hằng (`3123410100` — Lớp `DCT1232`)
- **Trạng thái:** `COMPLETED — WAITING FOR USER APPROVAL` (`TASK 07–14` giữ nguyên `PENDING`)

## 1. Tóm tắt điều hành
1. Tiếp nhận nghiệm thu TASK 05, ban hành [PROJECT_REQUIREMENTS_V1.7.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.7.md), [baseline_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/baseline_config.yaml) và khóa toàn bộ `DEC-029..033` + `W31–W35`.
2. Xây dựng bộ **Shared Evaluation Framework** dùng chung cho cả 5 mô hình tại `src/evaluation/` (xử lý ngưỡng `y_score >= threshold`, gán `NaN` + cờ rõ ràng khi chia cho `0`, $O((N+K)\log N)$ threshold search theo `DEC-030`, bảng metrics chuẩn 19 cột) và `ResourceMonitor` (`psutil` + `tracemalloc`).
3. Huấn luyện chính thức **duy nhất** `DummyClassifier(strategy="prior", random_state=42)` trên `Effective Train` (`62,654` đơn, prior lớp dương = `0.135746`) và xác minh bất biến tuyệt đối (`Max_Abs_Diff = 0.0`) giữa `Feature Set A (66)` và `Feature Set B (93)`.
4. Đánh giá trên `Effective Validation` (`11,560` đơn, tỷ lệ dương = `0.108997`):
   - `Average Precision = 0.108997`, `ROC-AUC = 0.500000`, `Brier Score = 0.097832`, `Log Loss = 0.347650`.
   - Tại `threshold = 0.50`: `Accuracy = 0.891003` nhưng `Recall+ = 0.0`, `Precision+ = NaN`, `F1+ = 0.0` (`FN = 1,260`).
   - Tại `threshold = 0.135746` (`BASELINE_THRESHOLD_ONLY`): dự đoán toàn bộ là dương → `Recall+ = 1.0`, `Precision+ = 0.108997`, `F1+ = 0.196568`, `FPR = 1.0`.
5. Thực hiện **5-fold Expanding Window CV** (`Mean AP = 0.153781 ± 0.032458`), giữ nguyên và minh bạch Fold 5 (`Val_Purged = 3,366`, `39.15%` theo `W31`).
6. Kiểm chứng **Toán học độc lập** (`24/24` Outer + `25/25` CV `PASS`, `Abs_Diff < 1e-12`), **Serialization reload & W35 Contract** (`Max_Abs_Diff = 0.0`, `3/3 PASS`), sinh **`12` biểu đồ 300 DPI**, lập `model_comparison_registry.csv` (`NOT_TRAINED` cho 4 ứng viên) và chứng minh **tái lập 2 lần chạy (`14/14 PASS`)**.
7. Toàn bộ `pytest -v tests` đạt **`77/77 PASSED`**, tuyệt đối tuân thủ Test Lock và không xâm phạm phạm vi TASK 07–14.
