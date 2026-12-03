# 11 — DANH MỤC 12 BIỂU ĐỒ BASELINE (`300 DPI`, TIẾNG VIỆT)

Toàn bộ `12` biểu đồ (`F01..F12`) được sinh hoàn toàn từ dữ liệu thực và lưu kèm `figure_manifest.csv` tại `artifacts/figures/baseline/`.

| ID | Tệp PNG (`artifacts/figures/baseline/`) | Kích thước (bytes) | Phạm vi dữ liệu | Ý nghĩa chính |
|---|---|---|---|---|
| `F01` | `f01_train_validation_class_distribution.png` | `119,799` | Effective Train (`62,654`) vs Val (`11,560`) | Minh họa lệch lớp `13.57%` vs `10.90%` |
| `F02` | `f02_confusion_matrix_ref_050.png` | `103,312` | Effective Validation (`11,560`) | `TN=10,300`, `FN=1,260`, `FP=0`, `TP=0` tại `0.50` |
| `F03` | `f03_confusion_matrix_opt_f1.png` | `104,072` | Effective Validation (`11,560`) | `TP=1,260`, `FP=10,300`, `TN=0`, `FN=0` tại `0.135746` |
| `F04` | `f04_precision_recall_curve.png` | `140,228` | Effective Validation (`11,560`) | PR Curve nằm ngang tại mức prevalence `AP = 0.108997` |
| `F05` | `f05_roc_curve.png` | `152,710` | Effective Validation (`11,560`) | ROC trùng đường chéo `ROC-AUC = 0.5000` |
| `F06` | `f06_probability_score_distribution.png` | `96,303` | Effective Validation (`11,560`) | Mọi đơn có đúng 1 giá trị `0.135746` |
| `F07` | `f07_reliability_diagram.png` | `156,335` | Effective Validation (`11,560`) | Duy nhất `1` bin quan sát thực (`n=11,560`), không bịa bin rỗng |
| `F08` | `f08_threshold_tradeoff.png` | `119,452` | Effective Validation (`11,560`) | Đường cong nhảy bậc tại đúng `p_train = 0.135746` |
| `F09` | `f09_cv_ap_per_fold.png` | `122,586` | 5 Expanding CV Folds | CV AP từng fold (`0.1096` đến `0.1922`), Mean `0.1538 ± 0.0325` |
| `F10` | `f10_cv_prior_vs_prevalence.png` | `112,050` | 5 Expanding CV Folds | So sánh Train Prior và Val Positive Rate qua 5 folds |
| `F11` | `f11_baseline_metric_overview.png` | `106,897` | Effective Validation (`11,560`) | So sánh metric giữa threshold `0.50` và `0.135746` |
| `F12` | `f12_baseline_error_distribution.png` | `104,893` | Effective Validation (`11,560`) | So sánh phân bố `TN/FP/FN/TP` giữa hai ngưỡng cực đoan |
