# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V2.1

Trạng thái phê duyệt: **Đã nghiệm thu chính thức `TASK PRE-00` và `TASK 00–09` (`PASS — APPROVED`), hoàn thành mốc Git Baseline `20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4` trên `origin/main`, phê duyệt `DEC-046..DEC-049` và `W58–W64` cho `TASK 10`**.

> Lưu ý: Bản `V2.1` bảo toàn nguyên vẹn toàn bộ các phiên bản `V1.1–V2.0` cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–09`.

---

## 1. Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 10

1. **DEC-046 — Nghiệm thu kết luận `EXP-PROP-02` (`NEGATIVE_DEGRADATION_IN_TEST_COHORT`):**
   - Chấp nhận chính thức kết quả primary contrast `Delta_AP (B3 - A) = -0.012163330975370645`, `CI95 = [-0.018716152727439875, -0.0057946199961164116]`, `Practical_Improvement_Threshold = 0.005`, `2,000` valid paired day-cluster bootstrap replicates trên `70` unique prediction days (`seed = 42`).
   - Giữ nguyên **Main Model** (`random_forest_a_after_tuning`, `66` Base Features, `main_model.joblib` SHA-256 `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`, `21,739,115` bytes). Không thay đổi giả thuyết hay fit lại các biến thể lịch sử.

2. **DEC-047 — Chính sách Cảnh báo Nhị phân (`Binary Alert Policy`):**
   - Chính sách đầu ra chính thức chỉ gồm `probability_score` (lớp `1`) và cờ nhị phân `alert = int(score >= 0.1547673640213468)`.
   - Loại bỏ chính sách 3 tầng `LOW_RISK / MEDIUM_RISK / HIGH_RISK` và ngưỡng phụ `0.65 * threshold` khỏi output chính thức; không phá vỡ frozen Test artifacts cũ và không thay đổi xác suất hoặc dự đoán nhị phân.
   - Không diễn giải `alert = 0` là đảm bảo đơn hàng an toàn tuyệt đối và không diễn giải `probability_score` thành xác suất hoàn trả thực tế đã hiệu chuẩn.

3. **DEC-048 — Phạm vi Explainability (`Explainability Scope`):**
   - Triển khai **Global SHAP** (TreeSHAP), **Local SHAP** (`TP/TN/FP/FN` & near-threshold cases), **Permutation Importance** (scoring `average_precision`, cả cấp raw feature và grouped permutation), đối chiếu với **Random Forest Native Impurity Importance (`feature_importances_`)**, phân tích ổn định/What-if Explainability và tổng hợp **Business Insights + Operational Playbook**.
   - Tuyệt đối không sử dụng SHAP/Permutation Importance để lựa chọn lại đặc trưng, loại bỏ đặc trưng khỏi `Set A` hoặc thay đổi Main Model/threshold. Không suy diễn SHAP attribution thành tác động nhân quả.

4. **DEC-049 — Ngoại lệ Git Baseline (`TASK 00–09`) & Kiểm soát Commit:**
   - Hoàn tất commit `20bbe40bbd67dabefb37c7a9a393d0a85d71f0c4` (`feat: complete data analysis, model evaluation, error analysis and statistical experiments (Tasks 00-09)`) và push lên `origin/main` trước khi triển khai mã nguồn `TASK 10`.
   - Sau mốc commit này: nghiêm cấm tự ý commit/push thêm, merge, reset, amend, force push hay tạo Git checkpoint trong suốt `TASK 10`. Commit `TASK 10` chỉ thực hiện sau khi người dùng nghiệm thu riêng.

---

## 2. Yêu cầu khắc phục chuyển tiếp `W58–W64`

- **`W58` — Report Manifest TASK 09:** Lập manifest SHA-256 cho toàn bộ `26` báo cáo TASK 09 không gây phụ thuộc checksum vòng lặp và không sửa báo cáo đã nghiệm thu.
- **`W59` — Secondary Contrasts & Multiple Comparisons (`EXP-PROP-02`):** Giữ nguyên primary contrast `B3 - A` (kiểm định xác nhận đơn lẻ) và marginal CIs của 4 secondary contrasts; bổ sung phân tích kiểm soát đa kiểm định Holm–Bonferroni theo protocol `EXP_02_FINAL_PRE_TEST_PROTOCOL.md` như bổ trợ tham khảo mà không thay đổi kết luận chính.
- **`W60` — Chuẩn hóa ngôn ngữ khoa học (`Scientific Wording`):** Rà soát `INS-09-01`, `INS-09-02` và các insight liên quan để thay thế diễn đạt mang tính nhân quả chưa được chứng minh bằng mô tả tương quan/phạm vi dữ liệu `T1`.
- **`W61` — Replay Coverage toàn bộ `19` pipelines:** Replay kỹ thuật toàn bộ `19/19` fitted pipelines trên cùng Test cohort (`14,171` đơn) đối chiếu với frozen scores, binary predictions và model SHA-256 (chỉ đọc, không refit, không ghi đè).
- **`W62` — Binary Alert Contract:** Triển khai `DEC-047` đồng bộ trên `PredictionService`, `ExplanationService`, inference contract `v2`, `MODEL_CARD.md`, `README.md`, tests và dashboard handoff.
- **`W63` — Artifact Canonicalization:** Lập bản đồ đối chiếu canonical giữa `artifacts/experiments/exp_prop_02/bootstrap_replicates.parquet` và bản sao `artifacts/bootstrap/exp02_bootstrap_replicates.parquet` không làm gãy liên kết đang dùng.
- **`W64` — Requirements & Reproducibility Coverage:** Cập nhật trung thực `REQUIREMENTS_TRACEABILITY_MATRIX.csv`, tách phần đã kiểm thử ở `TASK 09–10` với kiểm chứng UI/tái lập hệ thống hoàn chỉnh ở `TASK 11–12`.

---

## 3. Ghi chú bắt buộc cho giai đoạn sau (`TASK 11–14`)
- `TASK 11`: Xây dựng ứng dụng Streamlit 4 trang tiếng Việt (7 tab tại Trang 3) dựa trên hợp đồng `artifacts/dashboard_handoff/` và `ExplanationService`.
- `TASK 13`: **Bắt buộc nhắc người dùng cung cấp mẫu báo cáo Word** trước khi soạn thảo DOCX cuối kỳ; giữ nguyên cấu trúc/format mẫu.
