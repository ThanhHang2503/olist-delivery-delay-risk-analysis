# 03_SHAP_ENVIRONMENT_AND_RESOURCE_BENCHMARK — MÔI TRƯỜNG SHAP & RESOURCE BENCHMARK CPU

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

- **Python:** `3.12.0rc3` | **SHAP:** `0.54.1` | **scikit-learn:** `1.9.1` | **CPU:** `4 cores / 8 threads` | **RAM:** `23.69 GB` (CPU-only, không yêu cầu GPU).

## Pilot Benchmark (`32 / 128 / 512`)

| Sample_Size | Explainer_Init_Sec | Transform_Dense_Sec | SHAP_Calc_Sec | Rows_Per_Sec | Transformed_Cols | Dense_Matrix_MB | SHAP_Matrix_MB | Max_Additivity_Error | Mean_Additivity_Error | Peak_RSS_MB | Method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 32 | 0.221377 | 0.192025 | 29.867629 | 1.071394 | 563 | 0.137451 | 0.137451 | 0.000000 | 0.000000 | 434.343750 | TreeExplainer(tree_path_dependent) |
| 128 | 0.221377 | 0.324213 | 67.100718 | 1.907580 | 563 | 0.549805 | 0.549805 | 0.000000 | 0.000000 | 436.535156 | TreeExplainer(tree_path_dependent) |
| 512 | 0.221377 | 0.150128 | 273.493072 | 1.872077 | 563 | 2.199219 | 2.199219 | 0.000000 | 0.000000 | 428.851562 | TreeExplainer(tree_path_dependent) |

## Inference & Explanation Service Latency Benchmark

| Operation | N_Rows | Duration_Sec | Details |
| --- | --- | --- | --- |
| Cold_Service_Load_And_Explainer_Init | 1 | 1.117016 | Explainer init alone=0.1033s |
| Feature_Builder_Single_Payload | 1 | 0.084051 | 66 Set A features at T1 |
| Warm_Single_Prediction | 1 | 0.310731 | Score=0.100814, Alert=0 |
| Warm_Single_Predict_And_Explain_TreeSHAP | 1 | 0.830638 | Additivity_Err=2.78e-17, Parity_Diff=0.00e+00 |
| Batch_Prediction_10_Orders | 10 | 0.177887 | predict_from_feature_frame |
| Batch_Prediction_10_Plus_Explain_5_Orders | 5 | 2.996860 | Explanations returned=5 |
