# 15 — NGƯỠNG THAM CHIẾU BASELINE & ĐIỀU KIỆN SẴN SÀNG CHO TASK 07

## 1. Bảng ngưỡng tham chiếu chính thức cho 4 mô hình ở TASK 07 (`baseline_reference_contract.yaml`)
*(Đính chính W39: Các chỉ số của Dummy Classifier dưới đây là **mức tham chiếu đối chứng**, **không** phải bộ điều kiện bắt buộc mà mọi mô hình phải đồng thời vượt qua trên mọi metric phụ. **`Average Precision` là tiêu chí chính**; không tự loại mô hình chỉ vì Brier Score hoặc Log Loss kém hơn baseline, đặc biệt khi khảo sát `class_weight` làm dịch chuyển hiệu chuẩn xác suất.)*

Trên `Effective Validation (n=11,560)`, các mốc tham chiếu thực nghiệm từ `DummyClassifier(strategy="prior")` gồm:
- **`Average Precision (Primary)`:** `0.108997` (và 5-fold Expanding CV: `0.153781 ± 0.032458` xét đối chứng theo từng fold).
- **`ROC-AUC`:** `0.500000`.
- **`Brier Score`:** `0.097832` (tham chiếu hiệu chuẩn xác suất thô).
- **`Log Loss`:** `0.347650` (tham chiếu xác suất thô).
- **`F1+` tối đa thụ động (all-positive):** `0.196568` (tại `FPR = 100%`, `Precision+ = 0.108997`, `Recall+ = 1.0`).

## 2. Điều kiện sẵn sàng cho TASK 07
- Đã kiểm thử thực tế 4 factory ID (`logistic_regression`, `decision_tree`, `random_forest`, `lightgbm`) khởi tạo thành công ở trạng thái `UNFITTED` trong `test_task06_baseline.py`.
- Framework đánh giá (`src/evaluation/`), runner (`experiment_runner.py`), tracking (`experiment_tracking.py` & `model_comparison_registry.csv`) và các cấu hình ngân sách tuning `W34` đã sẵn sàng tái sử dụng trực tiếp ngay sau khi người dùng phê duyệt TASK 06.
