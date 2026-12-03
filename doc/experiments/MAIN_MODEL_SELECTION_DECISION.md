# QUYẾT ĐỊNH CHỌN VÀ KHÓA MAIN MODEL TRƯỚC KHI MỞ TEST (`DEC-038` / `W46`)

- **Trạng thái Test tại thời điểm lập quyết định:** `TEST_LOCKED` (chưa đọc bất kỳ đặc trưng hay nhãn nào của tập Test `14,171` đơn).
- **Mô hình chính được chọn (`Main Model`):** **`random_forest_a_after_tuning`** (`RAND_A_19_4a7180`)
- **Đặc trưng sử dụng:** `Feature Set A` (`66` Base Features -> `563` transformed features)
- **Phương án huấn luyện:** `Option A (Effective Train 62,654)` (không refit `Train+Validation`, không calibration bổ sung)
- **Ngưỡng triển khai chính (`DEC-041`):** `0.1547673640213468` (tối ưu `F1+` trên `Effective Validation`, quy tắc `score >= threshold`)
- **Artifact nguồn:** `models/trained/random_forest/feature_set_a/after_tuning/pipeline.joblib` (SHA-256: `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`, dung lượng `21,739,115` bytes)

---

## 1. Bảng xếp hạng không làm tròn trên Effective Validation (`11,560` đơn — Top 5 / 16 ứng viên)

| Hạng | Model_ID | Feature Set | Stage | Val AP (Primary) | Val ROC-AUC | Val Brier | Opt F1+ | Opt Recall+ | Opt Precision+ | Opt Threshold |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `random_forest_a_after_tuning` | A | AFTER_TUNING | 0.21600854 | 0.626193 | 0.093723 | 0.263716 | 0.345238 | 0.213340 | 0.15476736 |
| 2 | `random_forest_b_after_tuning` | B | AFTER_TUNING | 0.20789008 | 0.623191 | 0.096548 | 0.254446 | 0.369048 | 0.194154 | 0.20041726 |
| 3 | `lightgbm_a_after_tuning` | A | AFTER_TUNING | 0.20783745 | 0.628170 | 0.093451 | 0.265033 | 0.377778 | 0.204117 | 0.13744919 |
| 4 | `lightgbm_b_after_tuning` | B | AFTER_TUNING | 0.20330806 | 0.617026 | 0.178831 | 0.258378 | 0.400794 | 0.190638 | 0.50315853 |
| 5 | `logistic_regression_a_after_tuning` | A | AFTER_TUNING | 0.20025908 | 0.625466 | 0.094367 | 0.256352 | 0.356349 | 0.200178 | 0.15124798 |

---

## 2. Luận chứng lựa chọn theo tiêu chuẩn thực nghiệm đã khóa (`DEC-032` / `W32`)

1. **Dẫn đầu tuyệt đối theo metric chính (`Average Precision` không làm tròn):**
   - `random_forest_a_after_tuning` đạt `Val AP = 0.2160085351015884`, cao nhất toàn bộ 16 ứng viên (`> random_forest_b_after_tuning` với mức chênh `+0.00811845` và `> lightgbm_a_after_tuning` với mức chênh `+0.00817109`), vượt Baseline Dummy (`0.10899654`) `+0.107012` (`+98.18%` tương đối).
2. **Cân bằng phân biệt xác suất và hiệu chuẩn (`Brier` & `F1+`):**
   - `Val Brier = 0.093723` thấp thứ hai chỉ sau `LightGBM A` (`0.093451`), đạt `Opt F1+ = 0.263716`, `Recall+ = 0.345238`, `Precision+ = 0.213340`, tỷ lệ cảnh báo hợp lý (`17.64%`).
3. **Tính độc lập và công bằng cho `EXP-PROP-02` (`Feature Set A` vs `Feature Set B`):**
   - Chọn `Feature Set A` (`66` đặc trưng cơ bản không phụ thuộc event store lịch sử) giữ cho Main Model gọn (`21.74 MB`), dễ vận hành, đồng thời đảm bảo `EXP-PROP-02` so sánh sòng phẳng tác động thực tế của đặc trưng lịch sử (`A -> B1/B2/B3`) từ chính baseline tốt nhất trên Tập A.
4. **Hội tụ và ổn định (`W45`):**
   - Mô hình Random Forest hội tụ sạch (`0` cảnh báo, `300` cây, `max_depth=16`, `unweighted`), không mắc cảnh báo hội tụ như `logistic_regression_b_after_tuning` (`n_iter=1000` ở Outer Fit).

---

## 3. Cam kết bất biến sau khi mở Test (`NO_TEST_SELECTION_LEAKAGE`)

- Toàn bộ pipeline, trọng số, Feature Set A (`66` cột) và ngưỡng `0.1547673640213468` được **khóa vĩnh viễn trước khi đọc Test**.
- Trong mọi kịch bản kết quả trên Test, **tuyệt đối không thay đổi Main Model**, không hiệu chỉnh threshold theo Test và không refit lại mô hình trên `Train + Validation`.
