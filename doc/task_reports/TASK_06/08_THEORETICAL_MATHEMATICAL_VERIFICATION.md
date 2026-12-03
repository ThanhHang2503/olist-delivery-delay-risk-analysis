# 08 — KIỂM CHỨNG TOÁN HỌC ĐỘC LẬP (`THEORETICAL VERIFICATION`)

## 1. Công thức đóng cho `DummyClassifier(strategy="prior")`
Gọi $p = \text{mean}(y_{\text{train}}) = \frac{8505}{62654} = 0.135745523031$ và $\pi = \text{mean}(y_{\text{val}}) = \frac{1260}{11560} = 0.108996539792$:
- $\text{AP}_{\text{theo}} = \pi = 0.108996539792$.
- $\text{ROC-AUC}_{\text{theo}} = 0.5$.
- $\text{Brier}_{\text{theo}} = \pi(1-p)^2 + (1-\pi)p^2 = 0.097831802210$.
- $\text{LogLoss}_{\text{theo}} = -\left[\pi\ln p + (1-\pi)\ln(1-p)\right] = 0.347649910419$.
- Tại $\tau = 0.50 > p$: `TN=10,300`, `FP=0`, `FN=1,260`, `TP=0`, `Accuracy = 1-\pi = 0.891003460208`, `Precision+ = NaN`, `F1+ = 0`.
- Tại $\tau^* = p$: `TP=1,260`, `FP=10,300`, `Recall+ = 1.0`, `Precision+ = \pi`, `F1+ = \frac{2\cdot 1260}{2\cdot 1260 + 10300} = 0.196567862715`.

## 2. Kết quả kiểm chứng tự động
- Outer Validation (`baseline_theoretical_verification.csv`): `24 / 24` mục `PASS` (`Max Abs Diff < 1e-12`).
- 5-Fold Expanding CV (`baseline_cv_theoretical_verification.csv`): `25 / 25` mục across 5 folds `PASS` (`Abs_Diff < 1e-12`).
