# Model Card — lightgbm_b_before_tuning

- **Model Family:** `lightgbm` (`BEFORE_TUNING`, Feature Set `B`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `unweighted`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.161495`
  - `ROC-AUC`: `0.574947`
  - `Brier Score`: `0.099279`
  - `Threshold 0.50`: `F1+ = 0.033208`, `Recall+ = 0.017460`
  - `Threshold Opt (0.127561, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.220556`, `Recall+ = 0.361905`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
