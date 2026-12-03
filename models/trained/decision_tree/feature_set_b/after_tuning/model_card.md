# Model Card — decision_tree_b_after_tuning

- **Model Family:** `decision_tree` (`AFTER_TUNING`, Feature Set `B`)
- **Training Scope:** Effective Train (`62,654` orders, cutoff `2018-04-12 15:35:25`, Option A)
- **Weighting Mode:** `balanced`
- **Validation Metrics (`11,560` orders):**
  - `Average Precision`: `0.172127`
  - `ROC-AUC`: `0.609480`
  - `Brier Score`: `0.243271`
  - `Threshold 0.50`: `F1+ = 0.225920`, `Recall+ = 0.662698`
  - `Threshold Opt (0.556326, CANDIDATE_THRESHOLD_ONLY)`: `F1+ = 0.253555`, `Recall+ = 0.332540`
- **Status:** `ELIGIBLE_FOR_TASK_08` (NOT main model selection)
