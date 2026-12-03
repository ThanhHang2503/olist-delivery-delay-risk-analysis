# 20_RUNTIME_MEMORY_AND_DEPLOYMENT_FOOTPRINT — THỜI GIAN SUY LUẬN, PEAK RSS VÀ DUNG LƯỢNG TRIỂN KHAI

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Bảng đo lường Test Inference Runtime, Throughput & Peak RSS (`19` pipelines)

| Model_ID | Model_Family | Feature_Set | Training_Stage | N_Test_Orders | Model_Load_Time_Sec | Test_Inference_Time_Sec | Test_Throughput_Orders_Per_Sec | Peak_RSS_MB | Pipeline_Size_Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dummy_prior | DUMMY_BASELINE | A_B_INVARIANT | BASELINE | 14171 | 0.004903 | 0.169236 | 83735.337003 | 484.720000 | 4985 |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | 14171 | 0.015795 | 0.270298 | 52427.262765 | 489.290000 | 21482 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | 14171 | 0.008284 | 0.137285 | 103223.447331 | 491.410000 | 1279828 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | 14171 | 0.533680 | 0.604131 | 23456.840803 | 614.360000 | 291943739 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | 14171 | 0.047563 | 0.235959 | 60056.916550 | 614.120000 | 1054879 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | 14171 | 0.009199 | 0.179221 | 79070.107417 | 333.480000 | 24826 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | 14171 | 0.027286 | 0.227733 | 62226.351811 | 334.990000 | 1159108 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | 14171 | 0.547650 | 0.672862 | 21060.797802 | 573.690000 | 252272779 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | 14171 | 0.084003 | 0.213571 | 66352.548305 | 577.440000 | 1057839 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 14171 | 0.011052 | 0.122288 | 115882.558811 | 337.700000 | 21482 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 14171 | 0.018141 | 0.174892 | 81027.240852 | 338.200000 | 24826 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 14171 | 0.006718 | 0.119587 | 118499.601552 | 338.940000 | 38244 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 14171 | 0.015843 | 0.139900 | 101293.781287 | 339.050000 | 21204 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 14171 | 0.302204 | 0.622689 | 22757.760017 | 358.140000 | 21739115 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 14171 | 0.279207 | 0.546505 | 25930.210389 | 378.180000 | 30879195 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 14171 | 0.030647 | 0.312967 | 45279.476396 | 378.040000 | 1854063 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 14171 | 0.025277 | 0.234589 | 60407.828507 | 345.310000 | 1419007 |
| exp02_ablation_rf_b1 | random_forest | B1 | CONTROLLED_ABLATION | 14171 | 0.434911 | 0.526325 | 26924.454400 | 371.890000 | 28349675 |
| exp02_ablation_rf_b2 | random_forest | B2 | CONTROLLED_ABLATION | 14171 | 0.334164 | 0.548668 | 25828.005278 | 375.090000 | 25632827 |
