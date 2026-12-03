# 19_REPRODUCIBILITY_AND_HASH_INTEGRITY_REPORT — KIỂM CHỨNG TÁI LẬP KHÔNG REFIT & TOÀN VẸN SHA-256

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Non-Refit Replay Determinism trên Test (`Max_Abs_Diff < 1e-12`)

| Model_ID | Pipeline_SHA256_Match | Replay_Max_Abs_Diff | Frozen_Max_Abs_Diff | Status |
| --- | --- | --- | --- | --- |
| dummy_prior | True | 0.000000 | 0.000000 | PASS |
| random_forest_a_after_tuning | True | 0.000000 | 0.000000 | PASS |
| random_forest_b_after_tuning | True | 0.000000 | 0.000000 | PASS |
| lightgbm_a_after_tuning | True | 0.000000 | 0.000000 | PASS |
| exp02_ablation_rf_b1 | True | 0.000000 | 0.000000 | PASS |
| exp02_ablation_rf_b2 | True | 0.000000 | 0.000000 | PASS |

## W49 Hash Audit

| Component | Check_Type | Expected | Observed | Status |
| --- | --- | --- | --- | --- |
| Raw_Interim_Processed_Integrity | SHA256_MANIFEST | 9/12/6 valid | 9/12/6 valid | PASS |
| Split_And_CV_Parquet_Manifest | SHA256_MANIFEST | 9/9 valid | 1 * 9 valid | PASS |
| Dummy_Baseline_Pipeline | SHA256 | e248bd347c17382b4b0b3164a951bde43092544cb6bc0a67ba220262d187f14c | e248bd347c17382b4b0b3164a951bde43092544cb6bc0a67ba220262d187f14c | PASS |
| Model_logistic_regression_a_before_tuning | SHA256_AND_RELOAD | 8639ea97bcd1daa34ce256ef83bed4fd3791d7390dda8dd24b6c5556d2874ecd | 8639ea97bcd1daa34ce256ef83bed4fd3791d7390dda8dd24b6c5556d2874ecd | PASS |
| Model_decision_tree_a_before_tuning | SHA256_AND_RELOAD | e6434297586e4a970e0accde1ede6937db9da2e28dc02c58fda584c9b17e92de | e6434297586e4a970e0accde1ede6937db9da2e28dc02c58fda584c9b17e92de | PASS |
| Model_random_forest_a_before_tuning | SHA256_AND_RELOAD | c70b083ff59bb14b7d95cc4ed66ec84c9350b3801bca9ac3b553f2925e5e7ed0 | c70b083ff59bb14b7d95cc4ed66ec84c9350b3801bca9ac3b553f2925e5e7ed0 | PASS |
| Model_lightgbm_a_before_tuning | SHA256_AND_RELOAD | 1ae8fd1c9f398c40d757244e944e4dd153f43bc938f8f4d8aa0cc4c13601aad2 | 1ae8fd1c9f398c40d757244e944e4dd153f43bc938f8f4d8aa0cc4c13601aad2 | PASS |
| Model_logistic_regression_b_before_tuning | SHA256_AND_RELOAD | 9850a321ae6e9a1e0b98348b53969a8ebf7ce23c9dc1f9c8ef5be94e54209b46 | 9850a321ae6e9a1e0b98348b53969a8ebf7ce23c9dc1f9c8ef5be94e54209b46 | PASS |
| Model_decision_tree_b_before_tuning | SHA256_AND_RELOAD | 0c14836f86db05427ce0a72479ff11a3c65c259eceb21ba5abe992fcccbc9374 | 0c14836f86db05427ce0a72479ff11a3c65c259eceb21ba5abe992fcccbc9374 | PASS |
| Model_random_forest_b_before_tuning | SHA256_AND_RELOAD | 048c870f247bb9a170580918bf90f15f5e33178fb36d9960afa8ba6d54b5a35b | 048c870f247bb9a170580918bf90f15f5e33178fb36d9960afa8ba6d54b5a35b | PASS |
| Model_lightgbm_b_before_tuning | SHA256_AND_RELOAD | bf07d6b81984198627463a05a6ec249aa8f8be8f4d4137a5fbef08c58e882c72 | bf07d6b81984198627463a05a6ec249aa8f8be8f4d4137a5fbef08c58e882c72 | PASS |
| Model_logistic_regression_a_after_tuning | SHA256_AND_RELOAD | c635f09630e2d5c5b3b6f93ca8053c3e7bfd1d79371ceac9346ac1492a9a7d31 | c635f09630e2d5c5b3b6f93ca8053c3e7bfd1d79371ceac9346ac1492a9a7d31 | PASS |
| Model_logistic_regression_b_after_tuning | SHA256_AND_RELOAD | 834290e5af91ebac441edb37af23fbd264b06356dda13c564e3c733e4ed04f8d | 834290e5af91ebac441edb37af23fbd264b06356dda13c564e3c733e4ed04f8d | PASS |
| Model_decision_tree_a_after_tuning | SHA256_AND_RELOAD | 9cdafef9584bfcb7761710ef863703cec8abaf48c39d3470ac83814fa0985e6c | 9cdafef9584bfcb7761710ef863703cec8abaf48c39d3470ac83814fa0985e6c | PASS |
| Model_decision_tree_b_after_tuning | SHA256_AND_RELOAD | 763503967e2a0bcfeb3ab1fa81dc84e70eb97f3f978aafaccd7232329034ee96 | 763503967e2a0bcfeb3ab1fa81dc84e70eb97f3f978aafaccd7232329034ee96 | PASS |
| Model_random_forest_a_after_tuning | SHA256_AND_RELOAD | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | 8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c | PASS |
| Model_random_forest_b_after_tuning | SHA256_AND_RELOAD | 1699d3245c4ba7281fe07de811d6b60534b9f40d4b6041b12e5e8d150c888d3e | 1699d3245c4ba7281fe07de811d6b60534b9f40d4b6041b12e5e8d150c888d3e | PASS |
| Model_lightgbm_a_after_tuning | SHA256_AND_RELOAD | 9be502fc30a896978b254c8c17e0c493f89ea5999c9a9877b9dc60244c7cb6e1 | 9be502fc30a896978b254c8c17e0c493f89ea5999c9a9877b9dc60244c7cb6e1 | PASS |
| Model_lightgbm_b_after_tuning | SHA256_AND_RELOAD | 8455ec1da4057c0a6c5be61cc102a0953f2178e4ff2cdd78920a98fe4e01d12c | 8455ec1da4057c0a6c5be61cc102a0953f2178e4ff2cdd78920a98fe4e01d12c | PASS |
| Git_ReadOnly_State | HEAD_AND_LOGS | ref: refs/heads/main / logs/HEAD=False | ref: refs/heads/main / logs/HEAD=False | PASS |
| Pre_Test_Isolation_Log | TEST_ACCESS_LOG | 0 AUTHORIZED_TEST_READ before lock | 0 AUTHORIZED_TEST_READ rows | PASS |
