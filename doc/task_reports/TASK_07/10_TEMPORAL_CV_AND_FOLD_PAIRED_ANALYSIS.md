# 10 — PHÂN TÍCH 5-FOLD EXPANDING CV & DELTA AP THEO FOLD (`W31`, `W38`)

- Giữ nguyên đủ 5 folds bao gồm Fold 5 (`Val_Nominal=8,597`, `Val_Effective=5,231`, `Val_Purged=3,366 = 39.15%`).
- Toàn bộ `8` cặp `AFTER_TUNING` đều đạt **`Delta_AP_vs_Dummy > 0` trên cả 5/5 folds** (`+0.050` đến `+0.148`).

| Model_ID | Model_Family | Feature_Set | Training_Stage | Fold_ID | Val_Effective_Count | Val_Positive_Rate | Average_Precision | Dummy_Fold_AP | Delta_AP_vs_Dummy | Relative_AP_Gain_vs_Dummy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.205536 | 0.109571 | 0.095964 | 0.875813 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.284421 | 0.170547 | 0.113874 | 0.667695 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.247203 | 0.133473 | 0.113730 | 0.852081 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.329007 | 0.192249 | 0.136758 | 0.711358 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.284454 | 0.163066 | 0.121388 | 0.744407 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.204336 | 0.109571 | 0.094765 | 0.864867 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.290027 | 0.170547 | 0.119480 | 0.700567 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.226487 | 0.133473 | 0.093013 | 0.696869 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.338025 | 0.192249 | 0.145776 | 0.758265 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.292810 | 0.163066 | 0.129743 | 0.795648 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.159559 | 0.109571 | 0.049987 | 0.456207 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.241445 | 0.170547 | 0.070898 | 0.415711 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.203894 | 0.133473 | 0.070420 | 0.527598 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.268205 | 0.192249 | 0.075956 | 0.395089 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.234988 | 0.163066 | 0.071922 | 0.441059 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.164081 | 0.109571 | 0.054509 | 0.497478 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.250147 | 0.170547 | 0.079600 | 0.466731 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.213212 | 0.133473 | 0.079738 | 0.597410 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.290294 | 0.192249 | 0.098045 | 0.509989 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.259852 | 0.163066 | 0.096786 | 0.593535 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.207891 | 0.109571 | 0.098320 | 0.897309 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.277820 | 0.170547 | 0.107273 | 0.628992 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.247707 | 0.133473 | 0.114234 | 0.855857 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.310695 | 0.192249 | 0.118446 | 0.616106 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.285278 | 0.163066 | 0.122211 | 0.749458 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.203839 | 0.109571 | 0.094268 | 0.860331 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.285201 | 0.170547 | 0.114653 | 0.672269 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.241514 | 0.133473 | 0.108041 | 0.809456 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.340066 | 0.192249 | 0.147817 | 0.768882 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.299286 | 0.163066 | 0.136220 | 0.835363 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.186657 | 0.109571 | 0.077086 | 0.703520 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.278709 | 0.170547 | 0.108162 | 0.634205 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.240445 | 0.133473 | 0.106971 | 0.801442 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.303469 | 0.192249 | 0.111220 | 0.578521 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.269697 | 0.163066 | 0.106631 | 0.653911 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 1 | 8588 | 0.109571 | 0.185753 | 0.109571 | 0.076182 | 0.695272 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 2 | 8590 | 0.170547 | 0.271006 | 0.170547 | 0.100458 | 0.589036 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 3 | 8571 | 0.133473 | 0.242928 | 0.133473 | 0.109454 | 0.820045 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 4 | 8541 | 0.192249 | 0.320166 | 0.192249 | 0.127916 | 0.665368 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 5 | 5231 | 0.163066 | 0.289207 | 0.163066 | 0.126141 | 0.773557 |
