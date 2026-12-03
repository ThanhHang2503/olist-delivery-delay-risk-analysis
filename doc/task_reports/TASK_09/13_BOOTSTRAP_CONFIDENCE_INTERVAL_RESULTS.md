# 13_BOOTSTRAP_CONFIDENCE_INTERVAL_RESULTS — KẾT QUẢ KHOẢNG TIN CẬY 95% PAIRED BOOTSTRAP (2,000 REPLICATES)

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Primary & Secondary Contrasts (Day-Cluster Bootstrap 95% Percentile CI)

| Contrast_ID | Contrast_Role | Sampling_Scheme | Requested_Replicates | Valid_Replicates | Invalid_Replicates | Original_Point_Estimate | Bootstrap_Mean | Bootstrap_Median | Bootstrap_SE | CI95_Lower | CI95_Upper | Point_Estimate_Meets_0005 | CI_Excludes_Zero | CI_Strictly_Positive | CI_Strictly_Negative | CI_Lower_Meets_0005 | CI_Upper_Below_0005 | Epistemic_Status | Protocol_Reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B3_minus_A | PRIMARY_CONFIRMATORY | paired_day_cluster_bootstrap | 2000 | 2000 | 0 | -0.012163 | -0.012043 | -0.012007 | 0.003361 | -0.018716 | -0.005795 | False | True | False | True | False | True | PRE_REGISTERED_CONFIRMATORY | EXP_02_FINAL_PRE_TEST_PROTOCOL + DEC-043 |
| B1_minus_A | SECONDARY_MARGINAL_CI | paired_day_cluster_bootstrap | 2000 | 2000 | 0 | -0.005712 | -0.005331 | -0.005289 | 0.003365 | -0.012026 | 0.001472 | False | False | False | False | False | True | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | EXP_02_FINAL_PRE_TEST_PROTOCOL |
| B2_minus_A | SECONDARY_MARGINAL_CI | paired_day_cluster_bootstrap | 2000 | 2000 | 0 | -0.011987 | -0.011997 | -0.012019 | 0.002827 | -0.017557 | -0.006673 | False | True | False | True | False | True | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | EXP_02_FINAL_PRE_TEST_PROTOCOL |
| B3_minus_B1 | SECONDARY_MARGINAL_CI | paired_day_cluster_bootstrap | 2000 | 2000 | 0 | -0.006451 | -0.006713 | -0.006674 | 0.002847 | -0.012196 | -0.001167 | False | True | False | True | False | True | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | EXP_02_FINAL_PRE_TEST_PROTOCOL |
| B3_minus_B2 | SECONDARY_MARGINAL_CI | paired_day_cluster_bootstrap | 2000 | 2000 | 0 | -0.000177 | -0.000047 | 0.000011 | 0.001928 | -0.003916 | 0.003729 | False | False | False | False | False | True | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | EXP_02_FINAL_PRE_TEST_PROTOCOL |

## Exploratory Sensitivity: 7-Day Moving Block Bootstrap (`POST_HOC_EXPLORATORY`)

| Contrast_ID | Sampling_Scheme | Block_Length_Days | Valid_Replicates | Original_Point_Estimate | Bootstrap_Mean | Bootstrap_SE | CI95_Lower | CI95_Upper | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B3_minus_A | POST_HOC_EXPLORATORY_moving_block_7d | 7 | 2000 | -0.012163 | -0.011547 | 0.004111 | -0.019776 | -0.003488 | POST_HOC_EXPLORATORY |
| B1_minus_A | POST_HOC_EXPLORATORY_moving_block_7d | 7 | 2000 | -0.005712 | -0.004990 | 0.003254 | -0.011264 | 0.001657 | POST_HOC_EXPLORATORY |
| B2_minus_A | POST_HOC_EXPLORATORY_moving_block_7d | 7 | 2000 | -0.011987 | -0.011636 | 0.003480 | -0.018462 | -0.004708 | POST_HOC_EXPLORATORY |
| B3_minus_B1 | POST_HOC_EXPLORATORY_moving_block_7d | 7 | 2000 | -0.006451 | -0.006557 | 0.002084 | -0.010952 | -0.002812 | POST_HOC_EXPLORATORY |
| B3_minus_B2 | POST_HOC_EXPLORATORY_moving_block_7d | 7 | 2000 | -0.000177 | 0.000090 | 0.001342 | -0.002400 | 0.002740 | POST_HOC_EXPLORATORY |
