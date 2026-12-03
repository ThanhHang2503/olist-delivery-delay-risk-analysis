# 00_TASK_08_EXECUTIVE_SUMMARY — TỔNG QUAN ĐIỀU HÀNH TASK 08

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Kết quả cốt lõi đã xác minh
- **Main Model chính thức (`DEC-038` / `DEC-041`):** `random_forest_a_after_tuning` (`RAND_A_19_4a7180`), `Feature Set A (66)`, `unweighted`, **Option A (`Effective Train = 62,654`)**, `Locked Threshold = 0.1547673640213468`, `SHA-256 = 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`.
- **Kết quả Main Model trên Nominal Test (`14,171` đơn, `Prevalence = 0.095830`):**
  - `Test AP` = **`0.171554`** (vượt `Dummy Baseline = 0.095830` mức `+0.075724`)
  - `Test ROC-AUC` = `0.585716`, `Test Brier Score` = `0.085264`, `Test LogLoss` = `0.311313`
  - Tại `Locked Opt Threshold = 0.15476736`: `Precision+ = 0.178265`, `Recall+ = 0.275405`, `F1+ = 0.216435`, `Alert Rate = 14.8049%` (`TN=11089, FP=1724, FN=984, TP=374`)
  - Tại `Reference 0.50`: `F1+ = 0.000000`, `Recall+ = 0.000000`
- **Xếp hạng mô tả Test (`DESCRIPTIVE_TEST_RANKING_ONLY`):** Mô hình đạt `Test AP` cao nhất trong 17 trạng thái là `random_forest_a_after_tuning` (`Test AP = 0.171554`); Main Model đứng hạng `1/17` và **được giữ nguyên bất biến theo `DEC-038`/`DEC-041`**.
- **Controlled Ablation (`DEC-040` / `W47`) trên Test:**

| Ablation_Variant | Model_ID | Feature_Count | Locked_Threshold | Test_AP | Delta_Test_AP_vs_A | Test_ROC_AUC | Test_Brier_Score | Test_F1_Pos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | random_forest_a_after_tuning | 66 | 0.154767 | 0.171554 | 0.000000 | 0.585716 | 0.085264 | 0.216435 |
| B1 | exp02_ablation_rf_b1 | 82 | 0.183138 | 0.165841 | -0.005712 | 0.590772 | 0.086713 | 0.203886 |
| B2 | exp02_ablation_rf_b2 | 77 | 0.194036 | 0.159567 | -0.011987 | 0.570592 | 0.088008 | 0.194021 |
| B3 | random_forest_b_after_tuning | 93 | 0.200417 | 0.159390 | -0.012163 | 0.574508 | 0.089438 | 0.199304 |

