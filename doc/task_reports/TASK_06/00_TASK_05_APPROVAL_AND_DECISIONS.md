# 00 — TIẾP NHẬN PHÊ DUYỆT TASK 05 & CÁC QUYẾT ĐỊNH THỰC NGHIỆM (`DEC-029–DEC-033`, `W31–W35`)

- **Ngày thực hiện:** `2026-12-03`
- **Trạng thái phê duyệt từ người dùng:**
  - `TASK PRE-00`: `PASS — APPROVED`
  - `TASK 00`: `PASS — APPROVED`
  - `TASK 01`: `PASS — APPROVED`
  - `TASK 02`: `PASS — APPROVED`
  - `TASK 03`: `PASS — APPROVED`
  - `TASK 04`: `PASS — APPROVED`
  - `TASK 05`: `PASS — APPROVED`
  - `TASK 06`: `IN_PROGRESS` (`TASK 07–14`: `PENDING`)

## 1. Các quyết định `DEC-029..DEC-033` đã khóa chính thức

1. **DEC-029 — Final Refit (Phương án A):** Huấn luyện chính thức trên `Effective Train`, lựa chọn mô hình & threshold trên `Effective Validation`, **không refit** trên `Train + Validation` (`77,642` refit candidates chỉ giữ làm metadata tham khảo).
2. **DEC-030 — Threshold Protocol:** Ngưỡng tham chiếu `0.50`; chọn ngưỡng tối ưu bằng tối đa hóa `F1+` trên `Effective Validation` theo quy tắc `y_pred = (y_score >= threshold)` và tie-break deterministic (`F1+ → Recall+ → Precision+ → threshold cao nhất`). Không tối ưu trên Test.
3. **DEC-031 — Baseline chính thức:** Duy nhất `DummyClassifier(strategy="prior", random_state=42)` trên phân bố tự nhiên của `Effective Train`. Không tạo thêm baseline chính thức bằng `most_frequent`, `stratified`, `uniform` hay `constant`.
4. **DEC-032 — Preprocessing & CV giữ nguyên:** Giữ 5-fold Expanding Window CV, Label Availability Purging, Median Imputation, OneHotEncoder (`handle_unknown="ignore"`), `StandardScaler` chỉ cho Linear, giữ phân bố lớp tự nhiên (không SMOTE/resampling, không weighting baseline chính).
5. **DEC-033 — Giao thức thực nghiệm:** Giữ `Average Precision` là metric chính; `Recall+`, `F1+`, `Precision+`, `ROC-AUC`, `Brier Score`; tuning bằng Time-aware CV; `Paired Bootstrap 2,000 lần CI 95% (seed=42)`; Ablation `A/B1/B2/B3` với `ΔAP >= 0.005` cho `EXP-PROP-02`; Test Lock; `n_jobs <= 4`.

## 2. Phân công và tiếp nhận `W31–W35`

- **`W31` (Báo cáo đủ từng CV fold kể cả Fold 5 ~39.15% purge):** Triển khai ngay cho Dummy Classifier trong TASK 06 và tiếp tục cho 4 mô hình ở TASK 07.
- **`W32` (Chuẩn hóa Model Selection Protocol):** Khóa thứ tự ưu tiên chưa làm tròn (`AP → Recall+ → F1+ → Brier → CV stability → complexity/runtime`) tại [evaluation_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/evaluation_config.yaml); chưa chọn mô hình chính trong TASK 06.
- **`W33` (Khóa Final Refit A & Threshold):** Khóa trong config & `baseline_reference_contract.yaml`.
- **`W34` (Ngân sách tuning & Ablation Lock):** Giữ nguyên kế hoạch ngân sách `81/121/121/121` cho TASK 07; chưa chạy tuning trong TASK 06.
- **`W35` (Parity & Snapshot Sensitivity):** Kiểm tra tái sử dụng inference contract & reload serialization baseline trong TASK 06; chuyển sensitivity thực nghiệm sang TASK 09–12.
- Ban hành [PROJECT_REQUIREMENTS_V1.7.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.7.md) và [baseline_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/baseline_config.yaml).
