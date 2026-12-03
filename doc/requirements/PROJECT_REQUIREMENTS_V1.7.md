# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.7

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1, V1.2 Visibility `Public`, V1.3 `DECISION 01–04` & `W01–W08`, V1.4 `DEC-012..013` & `W09–W14`, V1.5 `DEC-015..021` & `W15–W21`, V1.6 `DEC-022..028` & `W22–W30`, và V1.7 bổ sung phê duyệt `TASK 05`, `DEC-029..DEC-033` và `W31–W35`)**.

> Lưu ý: Bản V1.7 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1–V1.6 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–05`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 06 trở đi

1. **DEC-029 — Final Refit (`Option A` chính thức):**
   - Huấn luyện mô hình chính thức trên **`Effective Train`** (`62,654` đơn) và sử dụng **`Effective Validation`** (`11,560` đơn) để đánh giá, lựa chọn mô hình và threshold.
   - Tuyệt đối **không refit** trên `Train + Validation` (`77,642` refit candidates chỉ lưu làm metadata khảo sát, không dùng trong giao thức chính). Giữ nguyên fitted preprocessing, tham số mô hình, calibration state và threshold đã khóa khi đánh giá Test ở TASK 08.

2. **DEC-030 — Threshold Selection Protocol:**
   - Ngưỡng tham chiếu: `0.50` (`positive_class_probability >= threshold`).
   - Tiêu chí lựa chọn ngưỡng chính trên `Effective Validation`: **tối đa hóa `F1-score` lớp dương (`F1+`)**; không tối ưu trên Test, không tự đặt Recall tối thiểu khi chưa được duyệt; Cost-sensitive dùng riêng cho độ nhạy sau này.
   - **Quy tắc tie-break deterministic:** (1) `F1+` cao nhất → (2) `Recall+` cao nhất → (3) `Precision+` cao nhất nếu xác định được → (4) `threshold` cao nhất trong các ứng viên còn lại.

3. **DEC-031 — Mô hình Baseline chính thức:**
   - `DummyClassifier(strategy="prior", random_state=42)` fitted trên phân bố lớp tự nhiên của `Effective Train`. Không huấn luyện thêm `most_frequent`, `stratified`, `uniform` hoặc `constant` như các baseline chính thức khác.

4. **DEC-032 — Preprocessing & CV giữ nguyên:**
   - Giữ nguyên 5-fold Expanding Window CV, Label Availability Purging, Median Imputation, One-Hot Encoding, Unknown-category handling, `StandardScaler(with_mean=False)` cho Logistic Regression, Tree Pipeline không scaling, giữ phân bố lớp tự nhiên (không SMOTE/resampling), và `DummyClassifier` không weighting.

5. **DEC-033 — Giao thức thực nghiệm giữ nguyên:**
   - `Average Precision` là metric chính; `Recall+`, `F1+`, `Precision+` hỗ trợ ưu tiên; `ROC-AUC`, `Brier Score`; `Paired Bootstrap 2,000 replicates CI 95%`, `seed=42`; Ablation `A/B1/B2/B3` với `ΔAP >= 0.005` cho `EXP-PROP-02`; Test Lock; `n_jobs <= 4` không nested parallelism.

6. **Yêu cầu bổ sung `W31–W35`:**
   - `W31`: Báo cáo đầy đủ từng CV fold (`sample, dates, pos/neg/rate, purge, AP, Recall+, F1+, ROC-AUC, Brier, fit/inf time`), giữ nguyên Fold 5 (`~39.15%` purge).
   - `W32`: Chuẩn hóa thứ tự ưu tiên lựa chọn mô hình bằng metric chưa làm tròn (`AP → Recall+ → F1+ → Brier → CV stability → complexity/runtime`); không dùng `ΔAP = 0.005` làm tie-break giữa các họ mô hình khác nhau.
   - `W33`: Khóa Final Refit (Phương án A) và Threshold (`DEC-029`, `DEC-030`).
   - `W34`: Giữ nguyên ngân sách tuning (`81/121/121/121` fits/bộ) và kế hoạch khóa Ablation/EXP-PROP-02 trước TASK 08 (chưa chạy tuning trong TASK 06; đo thử thời gian/RAM ở TASK 07).
   - `W35`: Tái sử dụng inference contract & kiểm tra reload baseline serialization trong TASK 06; giữ danh sách snapshot sensitivity sang TASK 09–12.
