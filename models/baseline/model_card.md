# Model Card — Dummy Classifier Baseline (`dummy_prior`)

- **Model ID:** `dummy_prior` (`sklearn.dummy.DummyClassifier(strategy="prior", random_state=42)`)
- **Task:** TASK 06 — Reference Imbalanced Classification Baseline (Olist Low-Review Risk Prediction at T1)
- **Decisions Locked:** DEC-029 (Refit Option A), DEC-030 (Max F1+ + Tie-Break), DEC-031 (`prior` single baseline), DEC-032, DEC-033
- **Training Population:** Effective Train (`62,654` orders; `8,505` positives = `0.135746`)
- **Validation Population:** Effective Validation (`11,560` orders; `1,260` positives = `0.108997`)
- **Key Validation Results:**
  - `Average Precision` (Primary): `0.108997` (= Validation prevalence)
  - `ROC-AUC`: `0.500000` (no discrimination)
  - `Brier Score`: `0.097832`
  - At Reference Threshold `0.50`: `TN=10,300`, `FP=0`, `FN=1,260`, `TP=0`, `Accuracy=0.891003`, `Recall+=0.0`, `Precision+=NaN (undefined)`.
  - At Baseline Optimized F1+ Threshold (`0.135746`, `BASELINE_THRESHOLD_ONLY`): predicts all positive -> `TP=1,260`, `FP=10,300`, `Recall+=1.0`, `Precision+=0.108997`, `F1+=0.196568`.
- **Usage Limitation:** Reference floor benchmark ONLY. Zero discriminative power across individual orders; NOT for production deployment.
