# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V2.0

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1–V1.9), nghiệm thu chính thức `TASK 08`, phê duyệt `DEC-042..DEC-045` và `W50–W57` cho `TASK 09`**.

> Lưu ý: Bản V2.0 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1–V1.9 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–08`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 09

1. **DEC-042 — Bảo toàn tuyệt đối Main Model (`Main Model Preservation`):**
   - Giữ nguyên `random_forest_a_after_tuning` (`RAND_A_19_4a7180`, 66 Base Features, `pipeline.joblib` SHA-256 `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`, ngưỡng chính thức `0.1547673640213468`, Phương án A `62,654` Effective Train, `calibration_applied=false`).
   - Tuyệt đối không fit lại, không calibrate lại, không sửa threshold chính thức, không chọn lại Feature Set dựa trên Test.

2. **DEC-043 — Thí nghiệm thống kê `EXP-PROP-02` & Paired Day-Cluster Bootstrap:**
   - So sánh Controlled Ablation `A (66) / B1 (82) / B2 (77) / B3 (93)` dùng cùng siêu tham số cố định `RAND_A_19_4a7180` từ frozen Test predictions.
   - Thực hiện **Paired Bootstrap** `2,000` replicates, `CI 95% (percentile)`, `random_seed = 42`, resampling theo **ngày dự đoán (`prediction_date` tại `T1`)**, ngưỡng có ý nghĩa thực tế `ΔAP >= 0.005`. Giữ nguyên giả thuyết và kết luận trung thực theo dữ liệu thực tế.

3. **DEC-044 — Phân tích lỗi & độ nhạy (`Error & Sensitivity Analysis`):**
   - Triển khai FP/FN profiles, Segment-level errors (`n>=30/50/100`), Statistical Error Comparison, Threshold Sensitivity (`[0,1]` step `0.01`, phân tách `POST_HOC_EXPLORATORY`), Capacity Ranking (`Top K`), Temporal/Feature/Score Drift, Calibration Shift, Cold-start & Thin-history, Snapshot Sensitivity, Rolling vs Frozen History Sensitivity, và What-if hợp lệ tại `T1`.
   - Mọi kịch bản mở rộng phát sinh sau khi quan sát Test phải gắn nhãn `POST_HOC_EXPLORATORY`.

4. **DEC-045 — Business Cost Analysis (Chi phí tương đối giả định):**
   - Mô hình hóa `Total_Cost = FP * Cost_FP + FN * Cost_FN` theo các tỷ lệ giả định tương đối; không quy đổi thành tiền thật (BRL/USD/VND) và không dùng để thay đổi chính sách triển khai Main Model.

5. **Yêu cầu khắc phục & kiểm chứng `W50–W57` trước Bootstrap:**
   - `W50`: Kiểm chứng toàn vẹn & lập manifest SHA-256 cho `19` frozen Test predictions, `exp02_test_paired_predictions.parquet`, `main_model_test_error_population.parquet`, và kiểm chứng replay độc lập (`max_abs_diff < 1e-12`); ghi trung thực việc Stage A không tách checksum riêng trước Stage B.
   - `W51`: Kiểm toán timeline Pre-Test Lock -> Stage A (`02:06:20`) -> Stage B (`02:06:31`), phân biệt timestamp log/manifest/filesystem.
   - `W52`: Kiểm tra đối soát `26` báo cáo TASK 08 với cấu trúc file manifest / requirements coverage ban đầu và bổ sung mapping/addendum sạch sẽ nếu thiếu (không ghi đè 26 báo cáo TASK 08).
   - `W53`: Kiểm toán quản trị `LOW_RISK / MEDIUM_RISK / HIGH_RISK` trong `PredictionService` (`threshold * 0.65`) là `PROVISIONAL_NOT_APPROVED_FOR_OFFICIAL_POLICY`; threshold chính thức duy nhất là `0.1547673640213468`.
   - `W54`: Chuẩn hóa công thức `Delta_AP = AP_Model - AP_Dummy`, `AP_Lift_Ratio = AP_Model / AP_Dummy`, `Relative_AP_Gain = (AP_Model - AP_Dummy) / AP_Dummy`; đính chính cách gọi cột `AP_Lift` chứa phép trừ ở bảng cũ mà không làm thay đổi số liệu gốc.
   - `W55`: Rà soát đầy đủ Classification Reports, Confusion Matrices, Balanced Accuracy, Macro/Weighted F1, Specificity, FPR, FNR, MCC, LogLoss và nâng cấp `MODEL_CARD.md` đầy đủ cảnh báo vận hành.
   - `W56`: Kiểm toán đối chiếu các tài liệu pre-registration (`EXP_02_FINAL_PRE_TEST_PROTOCOL.md`, `TASK_09_ANALYSIS_PRE_TEST_PLAN.md`, `PRE_TEST_LOCK_MANIFEST.json`), phân biệt rạch ròi paired day-cluster bootstrap (quyết định chính thức `DEC-043`) với multi-day moving-block bootstrap.
   - `W57`: Chuẩn hóa thuật ngữ Drift (Target Prevalence Shift, Feature Covariate Shift, Score Drift, Calibration Shift, Performance Degradation vs Concept Drift).

---

## Điều kiện bắt buộc cho TASK 13 (Báo cáo Word cuối kỳ)
- Không tự chốt format báo cáo Word cuối kỳ.
- Khi đến giai đoạn `TASK 13`, **phải nhắc người dùng cung cấp mẫu báo cáo Word** trước khi soạn thảo.
- Khi nhận mẫu, giữ nguyên cấu trúc và format của mẫu và thay toàn bộ nội dung bằng đề tài Olist + kết quả thực nghiệm đã nghiệm thu.
