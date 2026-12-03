# 11 — SO SÁNH PHƯƠNG ÁN KHÔNG WEIGHTING VS CLASS WEIGHTING (`DEC-036`)

- Kết quả Controlled Matched-Pairs (`Adjusted Delta AP = balanced - unweighted` trên cùng cấu hình cơ sở) cho thấy: weighting cải thiện rõ rệt `Decision Tree` (`+0.0080` A / `+0.0091` B trên Mean CV AP), xấp xỉ/giảm nhẹ ở `Logistic Regression`, `Random Forest` và `LightGBM` xét trên Mean AP toàn nhóm nhưng đẩy mạnh `Recall+@0.50` (`+0.18` đến `+0.46`) đồng thời làm tăng `Brier Score` (xác suất bị đẩy cao hơn tỷ lệ tự nhiên).

| Analysis_Type | Model_Family | Feature_Set | Weighting_Mode | N_Candidates | Best_CV_Mean_AP | Mean_CV_AP | Median_CV_AP | Std_CV_AP_Across_Cands | Mean_Recall_Ref05 | Mean_Precision_Ref05 | Mean_F1_Ref05 | Mean_Brier_Score | Mean_Fit_Time_Sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Optimized_Weighting_Group_CV | logistic_regression | A | balanced | 8 | 0.266574 | 0.260229 | 0.259984 | 0.004714 | 0.461246 | 0.238144 | 0.309171 | 0.223046 | 11.032496 |
| Optimized_Weighting_Group_CV | logistic_regression | A | unweighted | 8 | 0.270124 | 0.262693 | 0.262322 | 0.005155 | 0.014346 | 0.605446 | 0.027970 | 0.127422 | 10.911606 |
| Optimized_Weighting_Group_CV | logistic_regression | B | balanced | 8 | 0.268075 | 0.260931 | 0.260024 | 0.004839 | 0.457529 | 0.243609 | 0.308970 | 0.212859 | 23.654416 |
| Optimized_Weighting_Group_CV | logistic_regression | B | unweighted | 8 | 0.270337 | 0.263292 | 0.263665 | 0.005335 | 0.014767 | 0.586797 | 0.028744 | 0.127883 | 21.793364 |
| Optimized_Weighting_Group_CV | decision_tree | A | balanced | 12 | 0.221618 | 0.212866 | 0.212121 | 0.004354 | 0.394570 | 0.231712 | 0.260149 | 0.226029 | 1.617691 |
| Optimized_Weighting_Group_CV | decision_tree | A | unweighted | 12 | 0.218325 | 0.204834 | 0.207221 | 0.008977 | 0.004409 | 0.548356 | 0.008379 | 0.129362 | 1.592454 |
| Optimized_Weighting_Group_CV | decision_tree | B | balanced | 12 | 0.235517 | 0.225771 | 0.230074 | 0.009114 | 0.464008 | 0.225853 | 0.272870 | 0.232201 | 2.448760 |
| Optimized_Weighting_Group_CV | decision_tree | B | unweighted | 12 | 0.229942 | 0.216644 | 0.220145 | 0.010125 | 0.005471 | 0.420867 | 0.010108 | 0.128163 | 2.409005 |
| Optimized_Weighting_Group_CV | random_forest | A | balanced | 8 | 0.264239 | 0.258853 | 0.258073 | 0.003652 | 0.251349 | 0.297958 | 0.265494 | 0.197657 | 26.911869 |
| Optimized_Weighting_Group_CV | random_forest | A | balanced_subsample | 8 | 0.263950 | 0.255368 | 0.256378 | 0.005710 | 0.163159 | 0.366202 | 0.213746 | 0.179239 | 30.239939 |
| Optimized_Weighting_Group_CV | random_forest | A | unweighted | 8 | 0.265878 | 0.261441 | 0.261774 | 0.003138 | 0.002933 | 0.771174 | 0.005798 | 0.127686 | 29.447553 |
| Optimized_Weighting_Group_CV | random_forest | B | balanced | 8 | 0.270957 | 0.263161 | 0.264679 | 0.004955 | 0.230855 | 0.325123 | 0.260609 | 0.186760 | 33.876327 |
| Optimized_Weighting_Group_CV | random_forest | B | balanced_subsample | 8 | 0.270226 | 0.259377 | 0.261294 | 0.008188 | 0.137625 | 0.402717 | 0.191543 | 0.167047 | 39.608392 |
| Optimized_Weighting_Group_CV | random_forest | B | unweighted | 8 | 0.273981 | 0.264403 | 0.263329 | 0.004926 | 0.003011 | 0.757473 | 0.005922 | 0.126140 | 35.968947 |
| Optimized_Weighting_Group_CV | lightgbm | A | balanced | 12 | 0.255539 | 0.240377 | 0.245460 | 0.011490 | 0.220934 | 0.282839 | 0.231476 | 0.170386 | 1.908051 |
| Optimized_Weighting_Group_CV | lightgbm | A | unweighted | 12 | 0.255795 | 0.240510 | 0.243055 | 0.011800 | 0.009283 | 0.555323 | 0.018150 | 0.130729 | 1.887507 |
| Optimized_Weighting_Group_CV | lightgbm | B | balanced | 12 | 0.261812 | 0.240047 | 0.242893 | 0.013265 | 0.190636 | 0.307044 | 0.217724 | 0.159697 | 2.651897 |
| Optimized_Weighting_Group_CV | lightgbm | B | unweighted | 12 | 0.261222 | 0.242568 | 0.245127 | 0.012423 | 0.009886 | 0.532873 | 0.019306 | 0.130709 | 2.640726 |
| Controlled_Matched_Pairs_CV_MeanDiff | decision_tree | A | balanced_minus_unweighted | 12 | 0.016709 | 0.008033 | 0.008143 | 0.007369 | 0.390162 | NaN | 0.251770 | 0.096666 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | decision_tree | B | balanced_minus_unweighted | 12 | 0.015129 | 0.009127 | 0.008202 | 0.006269 | 0.458537 | NaN | 0.262763 | 0.104039 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | lightgbm | A | balanced_minus_unweighted | 12 | 0.003301 | -0.000133 | 0.000051 | 0.002376 | 0.211651 | NaN | 0.213326 | 0.039657 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | lightgbm | B | balanced_minus_unweighted | 12 | 0.006197 | -0.002522 | -0.002742 | 0.004434 | 0.180750 | NaN | 0.198418 | 0.028988 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | logistic_regression | A | balanced_minus_unweighted | 8 | -0.001569 | -0.002464 | -0.002473 | 0.000576 | 0.446900 | NaN | 0.281202 | 0.095624 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | logistic_regression | B | balanced_minus_unweighted | 8 | 0.000798 | -0.002361 | -0.002741 | 0.001566 | 0.442762 | NaN | 0.280226 | 0.084976 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | random_forest | A | balanced_minus_unweighted | 8 | 0.000730 | -0.002588 | -0.001801 | 0.002841 | 0.248416 | NaN | 0.259696 | 0.069972 | NaN |
| Controlled_Matched_Pairs_CV_MeanDiff | random_forest | B | balanced_minus_unweighted | 8 | 0.002078 | -0.001242 | -0.001373 | 0.002320 | 0.227844 | NaN | 0.254687 | 0.060621 | NaN |
