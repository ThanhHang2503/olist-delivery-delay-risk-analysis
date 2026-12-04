"""Streamlit 4-Page / 7-Tab Dashboard Handoff Artifacts & Contracts Generator (TASK 10.22)."""

from __future__ import annotations

import json
from typing import Any

import pandas as pd
import yaml

from src.explainability.explainability_config import load_task10_configs
from src.inference.output_schema import OFFICIAL_OUTPUT_SCHEMA
from src.utils.paths import resolve_project_path


def build_dashboard_handoff_package() -> dict[str, Any]:
    """Emit all Streamlit handoff contracts, data registries & readiness checklist without building UI."""
    cfgs = load_task10_configs()
    out_dir = resolve_project_path(cfgs["handoff"]["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    artifact_reg = pd.DataFrame(
        [
            {"Page_Or_Tab": "Page 1 — Tổng quan nghiên cứu", "Primary_Artifact": "artifacts/tables/eda/monthly_kpis.csv; artifacts/business/advanced_insights/business_question_coverage.csv", "Purpose": "Dataset summary, target proxy, methodology & KPI"},
            {"Page_Or_Tab": "Page 2 — So sánh mô hình", "Primary_Artifact": "artifacts/metrics/model_comparison_registry.csv; artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv", "Purpose": "Dummy + 16 candidates before/after tuning + Main Model rationale"},
            {"Page_Or_Tab": "Page 3 / Tab 1 — Model Performance", "Primary_Artifact": "artifacts/metrics/final_evaluation/test_official_17_states_metrics.csv; artifacts/tables/advanced_analysis/task08_classification_reports_complete.csv", "Purpose": "PR/ROC, confusion matrices, CV, calibration & locked threshold"},
            {"Page_Or_Tab": "Page 3 / Tab 2 — Temporal Analysis", "Primary_Artifact": "artifacts/drift/monthly_performance_diagnostics.csv; artifacts/tables/eda/monthly_kpis.csv", "Purpose": "26-month EDA & Test monthly stability/2018-07"},
            {"Page_Or_Tab": "Page 3 / Tab 3 — Geographic Analysis", "Primary_Artifact": "artifacts/tables/eda/customer_state_analysis.csv; artifacts/error_analysis/advanced/segment_error_metrics.csv", "Purpose": "Customer/seller states, routes, distance bands & low-sample warnings"},
            {"Page_Or_Tab": "Page 3 / Tab 4 — Business Factor Analysis", "Primary_Artifact": "artifacts/tables/eda/product_characteristic_analysis.csv; artifacts/tables/eda/seller_performance.csv", "Purpose": "Volume, product mix, processing/transit times & Kitagawa contributions"},
            {"Page_Or_Tab": "Page 3 / Tab 5 — Error & Research Experiments", "Primary_Artifact": "artifacts/error_analysis/advanced/error_population_summary.csv; artifacts/experiments/exp_prop_02/bootstrap_ci_summary.csv; artifacts/business/cost_analysis/business_cost_break_even.csv", "Purpose": "FP/FN, threshold/capacity/cost, Ablation & EXP-PROP-02 Bootstrap"},
            {"Page_Or_Tab": "Page 3 / Tab 6 — Model Explainability", "Primary_Artifact": "artifacts/explainability/global/global_shap_raw_importance.csv; artifacts/explainability/comparison/importance_method_comparison.csv; artifacts/explainability/local/local_case_summary.csv", "Purpose": "Global/Local SHAP, Permutation AP, RF Native & Dependence"},
            {"Page_Or_Tab": "Page 3 / Tab 7 — Business Insights", "Primary_Artifact": "artifacts/business/advanced_insights/business_insight_registry.csv; artifacts/business/advanced_insights/business_recommendation_registry.csv", "Purpose": "Evidence-based insights, playbook, KPIs & future research"},
            {"Page_Or_Tab": "Page 4 — Dự báo đơn hàng", "Primary_Artifact": "src/inference/explanation_service.py; artifacts/explainability/feature_mapping/vietnamese_feature_display_registry.csv", "Purpose": "Single/batch T1 inference, DEC-047 binary alert, local SHAP & What-if simulation"},
        ]
    )
    artifact_reg.to_csv(out_dir / "dashboard_artifact_registry.csv", index=False, encoding="utf-8")

    data_contract = {
        "contract_version": "2.1",
        "language": "Vietnamese",
        "num_main_pages": 4,
        "num_dashboard_tabs": 7,
        "main_model_id": "random_forest_a_after_tuning",
        "main_model_sha256": str(cfgs["main_lock"]["main_model_joblib_sha256"]),
        "locked_threshold": 0.1547673640213468,
        "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
        "official_three_tier_risk_bands": False,
        "prohibit_calibration_or_threshold_override_in_ui": True,
        "pages": cfgs["handoff"]["required_pages"],
        "page3_tabs": cfgs["handoff"]["required_tabs_page3"],
    }
    (out_dir / "dashboard_data_contract.yaml").write_text(yaml.safe_dump(data_contract, sort_keys=False, allow_unicode=True), encoding="utf-8")

    svc_contract = {
        "service_class": "src.inference.explanation_service.ExplanationService",
        "prediction_class": "src.inference.prediction_service.PredictionService",
        "single_api": "predict_and_explain(payload, threshold=None, top_n=12)",
        "batch_api": "explain_batch(feature_frame, selected_ids=None)",
        "max_batch_explain_rows": 50,
        "shap_method": "TreeExplainer(tree_path_dependent)",
        "output_space": "native_rf_class1_probability",
        "cache_key_components": ["main_model_joblib_sha256", "shap_config_hash"],
        "display_registry": "artifacts/explainability/feature_mapping/vietnamese_feature_display_registry.csv",
    }
    (out_dir / "explainability_service_contract.yaml").write_text(yaml.safe_dump(svc_contract, sort_keys=False, allow_unicode=True), encoding="utf-8")

    alert_policy = {
        "dec_reference": "DEC-047",
        "official_risk_policy": "BINARY_ALERT_WITH_PROBABILITY_SCORE",
        "official_three_tier_risk_bands": False,
        "deprecated_policy": "LOW_RISK / MEDIUM_RISK / HIGH_RISK (0.65 * threshold)",
        "threshold": 0.1547673640213468,
        "rule": "alert = int(probability_score >= 0.1547673640213468)",
        "label_1": "Có cảnh báo nguy cơ review thấp",
        "label_0": "Không có cảnh báo nguy cơ review thấp",
        "mandatory_disclaimers": [
            "alert = 0 không đồng nghĩa đơn hàng chắc chắn an toàn.",
            "probability_score là điểm số cho proxy review_score <= 2, không phải xác suất hoàn trả thực tế đã hiệu chuẩn.",
        ],
    }
    (out_dir / "binary_alert_policy.yaml").write_text(yaml.safe_dump(alert_policy, sort_keys=False, allow_unicode=True), encoding="utf-8")
    (out_dir / "prediction_explanation_output_schema.json").write_text(json.dumps(OFFICIAL_OUTPUT_SCHEMA, indent=2, ensure_ascii=False), encoding="utf-8")

    readiness = pd.DataFrame(
        [
            {"Item": "Main Model Package Immutable", "Status": "READY", "Evidence": "models/main_model/main_model.joblib"},
            {"Item": "DEC-047 Binary Alert Policy", "Status": "READY", "Evidence": "artifacts/dashboard_handoff/binary_alert_policy.yaml"},
            {"Item": "ExplanationService + Vietnamese Registry", "Status": "READY", "Evidence": "src/inference/explanation_service.py"},
            {"Item": "Global/Local SHAP + Permutation + Native", "Status": "READY", "Evidence": "artifacts/explainability/"},
            {"Item": "Advanced Business Insights & Playbook", "Status": "READY", "Evidence": "artifacts/business/advanced_insights/"},
            {"Item": "Streamlit 4-Page App UI", "Status": "PENDING_TASK_11", "Evidence": "app/ remains empty by TASK 10 scope"},
            {"Item": "End-to-End System Parity & Seed=42 Audit", "Status": "PENDING_TASK_12", "Evidence": "Deferred full UI E2E to TASK 12 (W64)"},
        ]
    )
    readiness.to_csv(out_dir / "streamlit_readiness_checklist.csv", index=False, encoding="utf-8")
    return {"registry": artifact_reg, "readiness": readiness}
