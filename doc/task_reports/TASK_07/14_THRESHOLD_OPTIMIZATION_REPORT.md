# 14 — TỐI ƯU THRESHOLD THEO `F1+` (`DEC-030`, `W37`)

- Lưu đầy đủ độ chính xác float64 tại [candidate_threshold_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/metrics/candidate_threshold_registry.csv) với trạng thái `CANDIDATE_THRESHOLD_ONLY` (`selected_threshold = null`).
- Đáng chú ý: `Random Forest A/B` sau tuning (`unweighted`, độ sâu 16) tạo xác suất phân bố gọn dưới `0.50` nên tại ngưỡng tham chiếu `0.50` có `Recall+=0.0`, nhưng tại ngưỡng tối ưu `0.154767` / `0.200417` đạt `F1+ = 0.263716 / 0.254446`.

| Model_ID | Model_Family | Feature_Set | Training_Stage | Reference_Threshold | Optimized_Threshold | Ref_Precision_Pos | Opt_Precision_Pos | Ref_Recall_Pos | Opt_Recall_Pos | Ref_F1_Pos | Opt_F1_Pos | Ref_Accuracy | Opt_Accuracy | Ref_Specificity | Opt_Specificity | Ref_Alert_Rate | Opt_Alert_Rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_regression_a_before_tuning | logistic_regression | A | BEFORE_TUNING | 0.500000 | 0.149263 | 0.434783 | 0.195581 | 0.031746 | 0.379365 | 0.059172 | 0.258099 | 0.889965 | 0.762284 | 0.994951 | 0.809126 | 0.007958 | 0.211419 |
| decision_tree_a_before_tuning | decision_tree | A | BEFORE_TUNING | 0.500000 | 0.000000 | 0.153168 | 0.108997 | 0.220635 | 1.000000 | 0.180813 | 0.196568 | 0.782093 | 0.108997 | 0.850777 | 0.000000 | 0.157007 | 1.000000 |
| random_forest_a_before_tuning | random_forest | A | BEFORE_TUNING | 0.500000 | 0.180000 | 0.521739 | 0.171761 | 0.009524 | 0.410317 | 0.018706 | 0.242155 | 0.891090 | 0.720069 | 0.998932 | 0.757961 | 0.001990 | 0.260381 |
| lightgbm_a_before_tuning | lightgbm | A | BEFORE_TUNING | 0.500000 | 0.138776 | 0.457627 | 0.178668 | 0.021429 | 0.368254 | 0.040940 | 0.240602 | 0.890571 | 0.746626 | 0.996893 | 0.792913 | 0.005104 | 0.224654 |
| logistic_regression_b_before_tuning | logistic_regression | B | BEFORE_TUNING | 0.500000 | 0.179028 | 0.354167 | 0.189850 | 0.067460 | 0.400794 | 0.113333 | 0.257653 | 0.884948 | 0.748270 | 0.984951 | 0.790777 | 0.020761 | 0.230104 |
| decision_tree_b_before_tuning | decision_tree | B | BEFORE_TUNING | 0.500000 | 0.000000 | 0.107565 | 0.108997 | 0.382540 | 1.000000 | 0.167915 | 0.196568 | 0.586765 | 0.108997 | 0.611748 | 0.000000 | 0.387630 | 1.000000 |
| random_forest_b_before_tuning | random_forest | B | BEFORE_TUNING | 0.500000 | 0.255000 | 0.487805 | 0.186286 | 0.015873 | 0.388095 | 0.030746 | 0.251737 | 0.890917 | 0.748529 | 0.997961 | 0.792621 | 0.003547 | 0.227076 |
| lightgbm_b_before_tuning | lightgbm | B | BEFORE_TUNING | 0.500000 | 0.127561 | 0.338462 | 0.158609 | 0.017460 | 0.361905 | 0.033208 | 0.220556 | 0.889187 | 0.721194 | 0.995825 | 0.765146 | 0.005623 | 0.248702 |
| logistic_regression_a_after_tuning | logistic_regression | A | AFTER_TUNING | 0.500000 | 0.151248 | 0.417722 | 0.200178 | 0.026190 | 0.356349 | 0.049291 | 0.256352 | 0.889879 | 0.774654 | 0.995534 | 0.825825 | 0.006834 | 0.194031 |
| logistic_regression_b_after_tuning | logistic_regression | B | AFTER_TUNING | 0.500000 | 0.189154 | 0.365385 | 0.191434 | 0.060317 | 0.407937 | 0.103542 | 0.260583 | 0.886159 | 0.747664 | 0.987184 | 0.789223 | 0.017993 | 0.232266 |
| decision_tree_a_after_tuning | decision_tree | A | AFTER_TUNING | 0.500000 | 0.494821 | 0.171069 | 0.171287 | 0.323810 | 0.328571 | 0.223868 | 0.225184 | 0.755277 | 0.753547 | 0.808058 | 0.805534 | 0.206315 | 0.209083 |
| decision_tree_b_after_tuning | decision_tree | B | AFTER_TUNING | 0.500000 | 0.556326 | 0.136171 | 0.204890 | 0.662698 | 0.332540 | 0.225920 | 0.253555 | 0.505017 | 0.786592 | 0.485728 | 0.842136 | 0.530450 | 0.176903 |
| random_forest_a_after_tuning | random_forest | A | AFTER_TUNING | 0.500000 | 0.154767 | NaN | 0.213340 | 0.000000 | 0.345238 | 0.000000 | 0.263716 | 0.891003 | 0.789879 | 1.000000 | 0.844272 | 0.000000 | 0.176384 |
| random_forest_b_after_tuning | random_forest | B | AFTER_TUNING | 0.500000 | 0.200417 | NaN | 0.194154 | 0.000000 | 0.369048 | 0.000000 | 0.254446 | 0.891003 | 0.764273 | 1.000000 | 0.812621 | 0.000000 | 0.207180 |
| lightgbm_a_after_tuning | lightgbm | A | AFTER_TUNING | 0.500000 | 0.137449 | 0.489796 | 0.204117 | 0.019048 | 0.377778 | 0.036669 | 0.265033 | 0.890917 | 0.771626 | 0.997573 | 0.819806 | 0.004239 | 0.201730 |
| lightgbm_b_after_tuning | lightgbm | B | AFTER_TUNING | 0.500000 | 0.503159 | 0.187454 | 0.190638 | 0.403175 | 0.400794 | 0.255919 | 0.258378 | 0.744464 | 0.749221 | 0.786214 | 0.791845 | 0.234429 | 0.229152 |
