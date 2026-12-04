# 14_ERROR_GROUP_EXPLAINABILITY_REPORT — EXPLAINABILITY THEO 4 NHÓM TP / TN / FP / FN

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

- Thực hiện trên mẫu chẩn đoán cân bằng `200` đơn Test (`50/nhóm`), tách biệt với mẫu đại diện `1,000` và đối chiếu với tổng thể Test `14,171` (`TP=374, FP=1,724, FN=984, TN=11,089`).

## Top đóng góp trung bình theo Error Group (20 dòng tiêu biểu)

| Error_Type | Sample_Size | Raw_Feature_Name | Vietnamese_Label | Mean_Abs_SHAP | Mean_Signed_SHAP | Mean_Score_Group | PostOutcome_Median_Delay_Days_ContextOnly | Epistemic_Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FN | 50 | purchase_month_cos | Chu kỳ tháng (cos) | 0.009833 | -0.009833 | 0.150276 | -11.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FN | 50 | total_freight | Tổng phí vận chuyển | 0.007347 | 0.004591 | 0.150276 | -11.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FN | 50 | customer_state_clean | Bang khách hàng | 0.007229 | 0.005622 | 0.150276 | -11.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FN | 50 | n_items | Tổng số mặt hàng | 0.006557 | -0.000863 | 0.150276 | -11.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FN | 50 | route_pair | Tuyến vận chuyển theo bang | 0.006366 | 0.003779 | 0.150276 | -11.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FP | 50 | is_multi_seller | Cờ đơn đa người bán | 0.061750 | 0.061750 | 0.401326 | -18.500000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FP | 50 | n_distinct_sellers | Số người bán khác nhau | 0.054169 | 0.054169 | 0.401326 | -18.500000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FP | 50 | n_items | Tổng số mặt hàng | 0.037614 | 0.037614 | 0.401326 | -18.500000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FP | 50 | n_distinct_products | Số sản phẩm khác nhau | 0.035078 | 0.035078 | 0.401326 | -18.500000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| FP | 50 | total_freight | Tổng phí vận chuyển | 0.022998 | 0.022998 | 0.401326 | -18.500000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TN | 50 | total_freight | Tổng phí vận chuyển | 0.010828 | 0.009407 | 0.154360 | -9.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TN | 50 | purchase_month_cos | Chu kỳ tháng (cos) | 0.009953 | -0.009953 | 0.154360 | -9.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TN | 50 | n_items | Tổng số mặt hàng | 0.007286 | -0.000133 | 0.154360 | -9.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TN | 50 | customer_state_clean | Bang khách hàng | 0.006966 | 0.004076 | 0.154360 | -9.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TN | 50 | distance_x_freight | Tương tác Khoảng cách × Phí ship | 0.006171 | 0.003895 | 0.154360 | -9.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TP | 50 | is_multi_seller | Cờ đơn đa người bán | 0.060835 | 0.060835 | 0.396672 | -15.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TP | 50 | n_distinct_sellers | Số người bán khác nhau | 0.054714 | 0.054714 | 0.396672 | -15.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TP | 50 | n_items | Tổng số mặt hàng | 0.036763 | 0.036763 | 0.396672 | -15.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TP | 50 | n_distinct_products | Số sản phẩm khác nhau | 0.034604 | 0.034604 | 0.396672 | -15.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
| TP | 50 | total_freight | Tổng phí vận chuyển | 0.022249 | 0.022249 | 0.396672 | -15.000000 | POST_HOC_EXPLORATORY (50/group balanced diagnostic sample, NOT full 14,171 Test) |
