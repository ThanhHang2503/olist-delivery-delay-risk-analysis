# 04_CONTROLLED_ABLATION_PRE_TEST_LOCK_REPORT — CHUẨN BỊ & KHÓA CONTROLLED ABLATION A/B1/B2/B3 TRƯỚC TEST

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Cấu hình và Kết quả Effective Validation (`62,654` Train / `11,560` Val)

| Ablation_Variant | Model_ID | Source_Mode | N_Input_Features | N_Transformed_Features | Locked_Opt_Threshold | Val_AP | Val_ROC_AUC | Val_Brier_Score | Val_Opt_F1_Pos | Val_Opt_Recall_Pos | Val_Opt_Precision_Pos | Fit_Time_Sec | Model_Size_Bytes | Pipeline_Path | Pipeline_SHA256 | Reload_Max_Abs_Diff |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | random_forest_a_after_tuning | REUSED_FROM_TASK_07_EXACT_MATCH | 66 | 563 | 0.154767 | 0.216009 | 0.626193 | 0.093723 | 0.263716 | 0.345238 | 0.213340 | 46.623483 | 21739115 | models/trained/random_forest/feature_set_a/after_tuning/pipeline.joblib | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 0.000000 |
| B1 | exp02_ablation_rf_b1 | FITTED_IN_TASK_08_BEFORE_TEST_UNLOCK | 82 | 579 | 0.183138 | 0.211645 | 0.632947 | 0.094804 | 0.261101 | 0.350000 | 0.208215 | 56.234266 | 28349675 | models/experiments/exp_prop_02/ablation_b1/pipeline.joblib | 8ec679f1a602a774f3af64bc4608afd1a202d006b310db367f87a93bbd50defd | 0.000000 |
| B2 | exp02_ablation_rf_b2 | FITTED_IN_TASK_08_BEFORE_TEST_UNLOCK | 77 | 574 | 0.194036 | 0.208232 | 0.620583 | 0.095229 | 0.255552 | 0.315079 | 0.214943 | 47.375097 | 25632827 | models/experiments/exp_prop_02/ablation_b2/pipeline.joblib | b5195885e69385e6ac04cbb0a504873a4ae94f359267135fbfb08fa656ee6923 | 0.000000 |
| B3 | random_forest_b_after_tuning | REUSED_FROM_TASK_07_EXACT_MATCH | 93 | 590 | 0.200417 | 0.207890 | 0.623191 | 0.096548 | 0.254446 | 0.369048 | 0.194154 | 53.372143 | 30879195 | models/trained/random_forest/feature_set_b/after_tuning/pipeline.joblib | 1699d3245c4ba7281fe07de811d6b60534b9f40d4b6041b12e5e8d150c888d3e | 0.000000 |

- `Controlled Ablation Lock SHA-256`: `6806f726cae71ff5fab2d9228c9a1279d0c8bc317657d824fc325af59f1b279f`
