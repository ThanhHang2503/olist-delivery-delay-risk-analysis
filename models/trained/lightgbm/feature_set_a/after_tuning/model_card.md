# Model Card — lightgbm_a_after_tuning

- **Model Family:** `lightgbm` (`AFTER_TUNING`, Feature Set `A`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `unweighted`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.207837`
  - `ROC-AUC`: `0.628170`
  - `Brier Score`: `0.093451`
  - `Threshold 0.50`: `F1+ = 0.036669`, `Recall+ = 0.019048`
  - `Threshold Opt (0.137449, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.265033`, `Recall+ = 0.377778`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
