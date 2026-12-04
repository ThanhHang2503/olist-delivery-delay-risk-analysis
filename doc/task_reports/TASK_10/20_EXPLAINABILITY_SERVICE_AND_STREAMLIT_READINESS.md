# 20_EXPLAINABILITY_SERVICE_AND_STREAMLIT_READINESS — EXPLANATION SERVICE, BINARY ALERT & BÀN GIAO TASK 11

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Dashboard Artifact Registry (4 Trang / 7 Tab)

| Page_Or_Tab | Primary_Artifact | Purpose |
| --- | --- | --- |
| Page 1 — Tổng quan nghiên cứu | artifacts/tables/eda/monthly_kpis.csv; artifacts/business/advanced_insights/business_question_coverage.csv | Dataset summary, target proxy, methodology & KPI |
| Page 2 — So sánh mô hình | artifacts/metrics/model_comparison_registry.csv; artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv | Dummy + 16 candidates before/after tuning + Main Model rationale |
| Page 3 / Tab 1 — Model Performance | artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv; artifacts/tables/advanced_analysis/task08_classification_reports_complete.csv | PR/ROC, confusion matrices, CV, calibration & locked threshold |
| Page 3 / Tab 2 — Temporal Analysis | artifacts/drift/monthly_performance_diagnostics.csv; artifacts/tables/eda/monthly_kpis.csv | 26-month EDA & Test monthly stability/2018-07 |
| Page 3 / Tab 3 — Geographic Analysis | artifacts/tables/eda/customer_state_analysis.csv; artifacts/error_analysis/advanced/segment_error_metrics.csv | Customer/seller states, routes, distance bands & low-sample warnings |
| Page 3 / Tab 4 — Business Factor Analysis | artifacts/tables/eda/product_characteristic_analysis.csv; artifacts/tables/eda/seller_performance.csv | Volume, product mix, processing/transit times & Kitagawa contributions |
| Page 3 / Tab 5 — Error & Research Experiments | artifacts/error_analysis/advanced/error_population_summary.csv; artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv; artifacts/business/cost_analysis/business_cost_break_even.csv | FP/FN, threshold/capacity/cost, Ablation & EXP-PROP-02 Bootstrap |
| Page 3 / Tab 6 — Model Explainability | artifacts/explainability/global/global_shap_raw_importance.csv; artifacts/explainability/comparison/importance_method_comparison.csv; artifacts/explainability/local/local_case_summary.csv | Global/Local SHAP, Permutation AP, RF Native & Dependence |
| Page 3 / Tab 7 — Business Insights | artifacts/business/advanced_insights/business_insight_registry.csv; artifacts/business/advanced_insights/business_recommendation_registry.csv | Evidence-based insights, playbook, KPIs & future research |
| Page 4 — Dự báo đơn hàng | src/inference/explanation_service.py; artifacts/explainability/feature_mapping/vietnamese_feature_display_registry.csv | Single/batch T1 inference, DEC-047 binary alert, local SHAP & What-if simulation |

## Readiness Checklist

| Item | Status | Evidence |
| --- | --- | --- |
| Main Model Package Immutable | READY | models/main_model/main_model.joblib |
| DEC-047 Binary Alert Policy | READY | artifacts/dashboard_handoff/binary_alert_policy.yaml |
| ExplanationService + Vietnamese Registry | READY | src/inference/explanation_service.py |
| Global/Local SHAP + Permutation + Native | READY | artifacts/explainability/ |
| Advanced Business Insights & Playbook | READY | artifacts/business/advanced_insights/ |
| Streamlit 4-Page App UI | PENDING_TASK_11 | app/ remains empty by TASK 10 scope |
| End-to-End System Parity & Seed=42 Audit | PENDING_TASK_12 | Deferred full UI E2E to TASK 12 (W64) |

## Business Questions Coverage (`v5`)

| Question_ID | Business_Question | Population | Required_Data | Analysis_Method | Metric | Result_Summary | Evidence_Table | Evidence_Figure | Statistical_Test_ID | Insight_ID | Limitation | Answer_Status | Assigned_Task |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q22 | Mô hình nào có hiệu suất tốt nhất? | TBD_MODEL_POPULATION | Model evaluation artifacts (TASK 05-08) | Cross-validation + Test benchmarking | ROC-AUC, PR-AUC, F1, Brier | Random Forest (Feature Set A, After-Tuning) dẫn đầu cả Validation (AP=0.216009) lẫn Test (AP=0.171554, ROC-AUC=0.585716, Opt F1+=0.216435). | artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv | NaN | NaN | NaN | Phụ thuộc mô hình thực nghiệm TASK 05–08. | ANSWERED | TASK_08; TASK_09 |
| Q23 | Tại sao lựa chọn mô hình đó làm mô hình chính? | TBD_MODEL_POPULATION | Benchmarking, calibration & interpretability (TASK 08-09) | Model selection & trade-off audit | PR-AUC, Calibration, Latency, Stability | Dẫn đầu Val & Test AP không làm tròn, Brier thấp (0.085264), PSI thấp (0.0203), không phụ thuộc dữ liệu lịch sử (EXP-PROP-02 Delta_AP B3-A âm). | doc/experiments/MAIN_MODEL_SELECTION_DECISION.md; artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv | NaN | NaN | NaN | Phụ thuộc kết quả lựa chọn mô hình tại TASK 08. | ANSWERED | TASK_08; TASK_09 |
| Q24 | Đặc trưng nào có ảnh hưởng mạnh đến kết quả dự đoán? | TBD_MODEL_POPULATION | Feature importance / SHAP artifacts (TASK 09) | Global SHAP & Permutation Importance | Mean /SHAP/, Permutation drop | Global TreeSHAP (Val n=1,000, probability space) xác định nhóm nổi bật là Geography & Haversine Distance (26.42%) và top raw features (purchase_month_cos (0.00838); n_items (0.00716); total_freight (0.00592)); đối chiếu 3 phương pháp SHAP vs Permutation AP đạt Spearman rho=0.316. | artifacts/explainability/global/global_shap_raw_importance.csv; artifacts/explainability/comparison/importance_method_comparison.csv | NaN | NaN | NaN | Phụ thuộc mô hình đã huấn luyện ở TASK 08–09. | ANSWERED | TASK_10 |
| Q25 | Tại sao một đơn hàng được dự đoán có rủi ro cao? | TBD_MODEL_POPULATION | Local SHAP waterfall (TASK 09 & TASK 11) | Local SHAP explanation | SHAP contribution per feature | Đã hoàn thành Local TreeSHAP (20 cases TP/TN/FP/FN, additive error < 1e-6), waterfall & ExplanationService tiếng Việt ở TASK 10; giao diện tương tác Trang 4 Streamlit hoàn tất ở TASK 11. | artifacts/explainability/local/local_case_summary.csv; artifacts/dashboard_handoff/explainability_service_contract.yaml | NaN | NaN | NaN | Phụ thuộc mô hình và SHAP tại TASK 09. | PARTIALLY_ANSWERED | TASK_10; TASK_11 |
| Q26 | Mô hình thường dự đoán sai ở nhóm nào? | TBD_MODEL_POPULATION | Error analysis by subgroup (TASK 09) | False Positive / False Negative slice audit | Subgroup FPR, FNR, ECE | Đã phân tách chi tiết TP=374, FP=1,724, FN=984, TN=11,089 cùng FNR/FPR/Contribution theo bang, tuyến, khoảng cách, danh mục, đa người bán và độ trễ hậu nghiệm. | artifacts/error_analysis/advanced/segment_error_metrics.csv | NaN | NaN | NaN | Phụ thuộc dự đoán trên validation/test tại TASK 09. | ANSWERED | TASK_09 |
| Q27 | Thay đổi threshold ảnh hưởng thế nào đến chi phí cảnh báo nhầm và bỏ sót? | TBD_MODEL_POPULATION | Threshold tuning & cost matrix (TASK 08-09) | Threshold sweep & expected cost curve | Precision, Recall, Cost vs Threshold | Đã phân tích đánh đổi threshold [0,1], Top-K Capacity (1-30%) và hòa vốn chi phí giả định (lợi thế Main Model trong khoảng 4.61 < Cost_FN/Cost_FP < 11.27). | artifacts/sensitivity/threshold_sensitivity_test.csv; artifacts/business/cost_analysis/business_cost_break_even.csv | NaN | NaN | NaN | Phụ thuộc xác suất dự đoán hiệu chỉnh tại TASK 08. | ANSWERED | TASK_09 |
| Q28 | Nếu thay đổi một đặc trưng đầu vào hợp lệ thì kết quả dự đoán thay đổi như thế nào? | TBD_MODEL_POPULATION | What-if simulator on trained pipeline (TASK 09 & 11) | Counterfactual / What-if inference | Delta predicted probability | Đã kiểm chứng What-If T1 (64 evaluations TASK 09) và What-If Local SHAP reconciliation (ΔScore khớp ΣΔSHAP < 1e-6, phi nhân quả) ở TASK 10; UI giả lập tương tác hoàn tất ở TASK 11. | artifacts/whatif/whatif_score_change_summary.csv; artifacts/explainability/whatif/original_scenario_shap_comparison.csv | NaN | NaN | NaN | Phụ thuộc pipeline đã fit từ TASK 04–08. | PARTIALLY_ANSWERED | TASK_10; TASK_11 |
