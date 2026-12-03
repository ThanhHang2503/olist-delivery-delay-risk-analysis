# ĐẶC TẢ YÊU CẦU DỰ ÁN — PHIÊN BẢN V1.8

Trạng thái phê duyệt: **Đã được người dùng phê duyệt toàn bộ 18 nhóm yêu cầu (V1.1, V1.2 Visibility `Public`, V1.3 `DECISION 01–04` & `W01–W08`, V1.4 `DEC-012..013` & `W09–W14`, V1.5 `DEC-015..021` & `W15–W21`, V1.6 `DEC-022..028` & `W22–W30`, V1.7 `DEC-029..033` & `W31–W35`, và V1.8 bổ sung phê duyệt `TASK 06`, `DEC-034..DEC-037` và `W36–W42`)**.

> Lưu ý: Bản V1.8 bảo toàn nguyên vẹn toàn bộ các phiên bản V1.1–V1.7 cùng các báo cáo lịch sử đã nghiệm thu `TASK 00–06`.

---

## Phụ lục Quyết định kỹ thuật phê duyệt cho TASK 07

1. **DEC-034 — Feature Sets (8 cặp Model × Feature Set):**
   - Huấn luyện và tinh chỉnh đầy đủ cả `Feature Set A` (`66` đặc trưng) và `Feature Set B` (`93` đặc trưng) trên cả `4` họ mô hình ứng viên (`Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM`), tổng `8` cặp Model × Feature Set sử dụng cùng quần thể, target, split, CV folds và label purging.

2. **DEC-035 — Tuning Budget (888 fits chuẩn hóa):**
   - Ngân sách cho **mỗi** feature set: `Logistic Regression` = `16` cấu hình (`80` CV fits + `1` final fit); `Decision Tree`, `Random Forest`, `LightGBM` = `24` cấu hình mỗi họ (`120` CV fits + `1` final fit mỗi họ). Tổng mỗi feature set = `88` cấu hình, `440` CV fits, `4` final fits (`444` fits).
   - Tổng hai feature sets (`A` & `B`) = **`176` cấu hình, `880` CV fits, `8` final fits = `888` fits** (tách biệt minh bạch với lượt `before-tuning`, `benchmark`, `retry` và `reproducibility` trong bảng đối soát ngân sách).

3. **DEC-036 — Xử lý mất cân bằng lớp (`Class Imbalance`):**
   - Khảo sát song song phương án **không weighting** và **class weighting** ngay trong ngân sách `16/24/24/24` đã duyệt (không nhân đôi ngân sách, không SMOTE/oversampling/undersampling). Mọi trọng số phụ thuộc tỷ lệ lớp chỉ tính từ tập huấn luyện của từng fold/outer train tương ứng.

4. **DEC-037 — Training Protocol & Locks:**
   - Giữ đầy đủ đánh giá `before-tuning`, `after-tuning`, `5-fold Expanding Window CV`, `Average Precision` là primary metric, tối ưu threshold bằng `F1+` trên `Effective Validation` (ngưỡng tham chiếu `0.50`), `Final Refit` Phương án A (`62,654` Effective Train), và **khóa tuyệt đối tập Test (`14,171` đơn)** cùng `selected_main_model: null` và `selected_threshold: null`.

5. **Yêu cầu khắc phục & kiểm chứng trước huấn luyện `W36–W42`:**
   - `W36`: Kiểm chứng chặt điều kiện `prediction_timestamp < training_cutoff AND label_available_at < training_cutoff` (phân biệt Case A vs Case B, kèm fixture kỹ thuật `-1s`, `== cutoff`, `+1s`, `NaT`).
   - `W37`: Kiểm chứng Threshold Optimizer `search_optimal_threshold_f1` đối chiếu brute-force trên mọi edge case và bảo đảm ngưỡng triển khai thuộc `[0, 1]`.
   - `W38`: Thiết lập đối chiếu `Delta_AP_Fold_i = Model_AP_Fold_i - Dummy_AP_Fold_i` trên từng fold cùng phân tách unweighted Mean/Std (`ddof=1`) với pooled OOF.
   - `W39`: Đính chính cách hiểu ngưỡng tham chiếu Baseline (AP là tiêu chí chính; không loại mô hình chỉ vì Brier/LogLoss/Accuracy thứ cấp).
   - `W40`: Kiểm chứng test regression thực tế, `pip check`, và hiện trạng Git đọc-only hiện tại trung thực.
   - `W41`: Bảo đảm `AP` tính bằng `average_precision_score`, PR curve dùng probability scores nguyên bản không nội suy hay đánh đồng trapezoidal AUC.
   - `W42`: Rà soát tính nhất quán Single Source of Truth giữa metrics, predictions, registries và báo cáo.
