# Model Card — lightgbm_a_before_tuning

- **Model Family:** `lightgbm` (`BEFORE_TUNING`, Feature Set `A`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `unweighted`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.183135`
  - `ROC-AUC`: `0.604050`
  - `Brier Score`: `0.095334`
  - `Threshold 0.50`: `F1+ = 0.040940`, `Recall+ = 0.021429`
  - `Threshold Opt (0.138776, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.240602`, `Recall+ = 0.368254`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
