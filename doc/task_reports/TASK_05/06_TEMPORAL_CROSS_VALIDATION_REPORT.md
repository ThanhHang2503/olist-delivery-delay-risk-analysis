# 06 — TIME-AWARE EXPANDING WINDOW CROSS-VALIDATION REPORT (TASK 05.8)

Xem chi tiết tại [cv_fold_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/cv_fold_registry.csv), [cv_label_purging_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/cv_label_purging_summary.csv), [cv_fold_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/cv_fold_distribution.csv), [cv_fold_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/cv_fold_validation.csv), [cv_fold_assignments.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/splits/cv_fold_assignments.parquet) và biểu đồ [05_expanding_window_cv.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/05_expanding_window_cv.png).

## 1. Kiến trúc Expanding Window 5-Fold (`Nominal Train Only`)

- Xây dựng hoàn toàn bên trong **`Nominal Train` (`66,130` đơn)**, **`0` đơn** thuộc Outer Validation hay Test được đưa vào CV.
- Khởi đầu ở `35%` Nominal Train (`23,146` đơn) và mở rộng thêm mỗi fold ~`13%` (`~8,596–8,598` đơn/block) qua **`5` folds**, bảo toàn nhóm timestamp trùng `prediction_timestamp` (`W24`) và dùng chung duy nhất 1 `cv_fold_assignments.parquet` cho mọi bộ đặc trưng `A`, `B1`, `B2`, `B3`.
- Mốc cắt nhãn bắt buộc trong từng fold (`DEC-023`):
  - `Fold Train Effective`: `prediction_timestamp < Fold_Val_Start AND label_available_at < Fold_Val_Start`.
  - `Fold Validation Effective`: `prediction_timestamp >= Fold_Val_Start AND label_available_at < C_val (2018-04-12 15:35:25)` — tuyệt đối không vượt qua mốc bắt đầu Outer Validation.

## 2. Bảng kích thước, ngày & phân bố lớp qua `5` Folds (`cv_fold_validation = 5/5 PASS`)

| Fold | Fold Train Period (`T1`) | Train Nom → Eff (Purged) | Train Pos (`Rate`) | Fold Val Period (`T1`) | Val Nom → Eff (Purged `< C_val`) | Val Pos (`Rate`) |
|---:|---|---:|---:|---|---:|---:|
| **1** | `2016-09-15` .. `2017-09-05` | `23,146 → 21,244` (`1,902` = `8.22%`) | `2,237` (`10.53%`) | `2017-09-10` .. `2017-11-09` | `8,596 → 8,588` (`8` = `0.09%`) | `941` (`10.96%`) |
| **2** | `2016-09-15` .. `2017-11-07` | `31,742 → 29,679` (`2,063` = `6.50%`) | `3,116` (`10.50%`) | `2017-11-09` .. `2017-12-12` | `8,597 → 8,590` (`7` = `0.08%`) | `1,465` (`17.05%`) |
| **3** | `2016-09-15` .. `2017-12-08` | `40,339 → 35,472` (`4,867` = `12.07%`) | `3,742` (`10.55%`) | `2017-12-12` .. `2018-01-26` | `8,596 → 8,571` (`25` = `0.29%`) | `1,144` (`13.35%`) |
| **4** | `2016-09-15` .. `2018-01-23` | `48,935 → 45,174` (`3,761` = `7.69%`) | `5,376` (`11.90%`) | `2018-01-26` .. `2018-03-04` | `8,598 → 8,541` (`57` = `0.66%`) | `1,642` (`19.22%`) |
| **5** | `2016-09-15` .. `2018-03-01` | `57,533 → 53,214` (`4,319` = `7.51%`) | `6,458` (`12.14%`) | `2018-03-04` .. `2018-04-09` | `8,597 → 5,231` (`3,366` = `39.15%`) | `853` (`16.31%`) |

- Trong mỗi fold ở TASK 07, preprocessing pipeline phải được `clone` mới và **`fit` độc lập trên riêng `Fold Train Effective`**, tuyệt đối không dùng lại transformer đã fit trên `Outer Effective Train` (`preprocessing_fit_scope_audit.csv`: `5/5` fold đạt `PASS`).
