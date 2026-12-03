# Model Card — lightgbm_b_after_tuning

- **Model Family:** `lightgbm` (`AFTER_TUNING`, Feature Set `B`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `balanced`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.203308`
  - `ROC-AUC`: `0.617026`
  - `Brier Score`: `0.178831`
  - `Threshold 0.50`: `F1+ = 0.255919`, `Recall+ = 0.403175`
  - `Threshold Opt (0.503159, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.258378`, `Recall+ = 0.400794`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
