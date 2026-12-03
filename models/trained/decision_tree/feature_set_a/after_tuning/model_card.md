# Model Card — decision_tree_a_after_tuning

- **Model Family:** `decision_tree` (`AFTER_TUNING`, Feature Set `A`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `balanced`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.160561`
  - `ROC-AUC`: `0.573358`
  - `Brier Score`: `0.207948`
  - `Threshold 0.50`: `F1+ = 0.223868`, `Recall+ = 0.323810`
  - `Threshold Opt (0.494821, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.225184`, `Recall+ = 0.328571`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
