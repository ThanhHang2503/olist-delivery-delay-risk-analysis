# 01_TASK_09_CORRECTIONS_AND_PREFLIGHT_REPORT — HOÀN THIỆN W58–W64 & PREFLIGHT TASK 10

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

## Đăng ký W58–W64

| Warning_ID | Requirement | Original_Issue | Verification_Method | Actual_Result | Evidence | Resolution | Status | Remaining_Work |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| W58 | TASK 09 Report Manifest | 26 TASK 09 files needed consolidated external SHA-256 verification manifest | Hash all 26 files into task09_report_manifest.csv + .sha256 sidecar | 26/26 files hashed and verified without modifying TASK 09 | artifacts/tables/explainability/task09_report_manifest.csv | Completed non-mutating SHA-256 manifest + sidecar | PASS | NaN |
| W59 | Secondary Contrasts & Holm-Bonferroni | EXP-PROP-02 secondary CIs reported unadjusted vs protocol mention | Retain confirmatory B3-A + marginal CIs; compute empirical two-sided sign p + Holm across 4 secondary contrasts | Primary B3-A confirmed negative; 2 contrasts significant at alpha=0.05 | artifacts/tables/explainability/exp02_secondary_multiple_comparisons.csv | Added Holm-Bonferroni supplement preserving original CIs | PASS | NaN |
| W60 | Scientific Wording Revision | Causal wording ('drives', 'suffered from') in INS-09-01/02 | Rewrite into non-causal descriptive associations preserving metrics | 2 insights standardized cleanly; reused across TASK 10 registry | artifacts/tables/explainability/scientific_wording_revision_w60.csv | Non-causal wording enforced in TASK 10 business insights | PASS | NaN |
| W61 | Full 19-Pipeline Replay Verification | TASK 09 detailed replay of 5 pipelines out of 19 evaluated | Read-only SHA-256 + inference replay on Test (14,171) across all 19 pipelines | 19/19 PASS; max_diff=2.22e-16 | artifacts/tables/explainability/all_19_pipelines_replay_verification.csv | Complete 19/19 replay parity confirmed | PASS | NaN |
| W62 | Binary Alert Policy Contract (DEC-047) | Provisional 3-tier risk_band & 0.65 sub-threshold present in PredictionService | Remove risk_band/0.65 sub-threshold; enforce alert + probability_score schema + audit | 4/4 payload checks PASS with NO risk_band field | artifacts/tables/explainability/binary_alert_contract_audit.csv; src/inference/prediction_service.py | Unified Binary Alert Policy across service, contract & model card | PASS | Streamlit UI enforcement in TASK 11 |
| W63 | Bootstrap Artifact Canonicalization | Two identical bootstrap replicate parquets in artifacts/experiments/ and artifacts/bootstrap/ | Compare SHA-256, schema, row count and document canonical vs mirror | Canonical vs mirror parity=True | artifacts/tables/explainability/artifact_canonicalization_map.csv | Mapped canonical source vs backward-compat mirror safely | PASS | NaN |
| W64 | Requirements & System Reproducibility Split | Distinguish model/service verification vs full Streamlit UI E2E | Update REQUIREMENTS_TRACEABILITY_MATRIX.csv & coverage separating TASK 10 vs 11-12 | Updated REQ-012/015/016 boundaries honestly | doc/requirements/REQUIREMENTS_TRACEABILITY_MATRIX.csv | Full UI & E2E system reproducibility retained for TASK 11-12 | PASS | TASK 11 Streamlit UI & TASK 12 full system E2E |

## W59 Kiểm soát đa kiểm định phụ (EXP-PROP-02)

| Contrast_ID | Contrast_Role | Original_Point_Estimate | Original_CI95_Lower | Original_CI95_Upper | Original_Epistemic_Status | Bootstrap_Replicates | Two_Sided_Bootstrap_Sign_P | Family_Included_In_Holm | Holm_Adjusted_P_Secondary_Family | Significant_Holm_Alpha05 | Multiplicity_Policy_Note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B3_minus_A | PRIMARY_CONFIRMATORY | -0.012163 | -0.018716 | -0.005795 | PRE_REGISTERED_CONFIRMATORY | 2000 | 0.001000 | False | NaN | True | Single pre-registered confirmatory primary hypothesis (B3 - A >= +0.005 rejected: negative degradation). |
| B1_minus_A | SECONDARY_MARGINAL_CI | -0.005712 | -0.012026 | 0.001472 | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | 2000 | 0.112944 | True | 0.225887 | False | Pre-registered marginal CI retained unchanged; Holm adjustment reported strictly as supplementary family check. |
| B2_minus_A | SECONDARY_MARGINAL_CI | -0.011987 | -0.017557 | -0.006673 | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | 2000 | 0.001000 | True | 0.003998 | True | Pre-registered marginal CI retained unchanged; Holm adjustment reported strictly as supplementary family check. |
| B3_minus_B1 | SECONDARY_MARGINAL_CI | -0.006451 | -0.012196 | -0.001167 | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | 2000 | 0.020990 | True | 0.062969 | False | Pre-registered marginal CI retained unchanged; Holm adjustment reported strictly as supplementary family check. |
| B3_minus_B2 | SECONDARY_MARGINAL_CI | -0.000177 | -0.003916 | 0.003729 | PRE_REGISTERED_MARGINAL_CI_UNADJUSTED | 2000 | 0.994503 | True | 0.994503 | False | Pre-registered marginal CI retained unchanged; Holm adjustment reported strictly as supplementary family check. |

## W60 Chuẩn hóa diễn đạt phi nhân quả

| Insight_ID | Original_TASK09_Text | Revised_NonCausal_Text | Metric_Preserved | Status |
| --- | --- | --- | --- | --- |
| INS-09-01 | T1 Information Ceiling drives False Negatives linked with unforeseen post-approval delays | Một phần False Negative có liên hệ mô tả với các sự cố giao hàng phát sinh sau T1; tập thông tin tại T1 có thể chưa đủ để nhận diện các trường hợp này. | Late_Share(FN)=21.75%, Late_Share(TP)=15.51%, FN=984, TP=374 | FIXED_NON_CAUSAL |
| INS-09-02 | Adding Seller & Route historical features (Feature Set B) did NOT improve AP on Test cohort ... historical late-rates suffered from non-stationary prevalence shift | Bổ sung đặc trưng lịch sử Seller & Route (Set B) cho thấy AP giảm trên tập Test (Delta_AP B3-A = -0.012163, 95% CI [-0.018716, -0.005795]); các đặc trưng lịch sử có mức độ drift đáng chú ý và là một hướng giải thích cần nghiên cứu thêm. | Delta_AP(B3-A)=-0.012163, CI95=[-0.018716, -0.005795] | FIXED_NON_CAUSAL |

## W63 Canonicalization Bootstrap

| Artifact_Path | Canonical_Role | Size_Bytes | SHA256 | Row_Count | Column_Count | Content_Parity_With_Mirror | Consumers | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| artifacts/experiments/exp_prop_02/bootstrap_replicates.parquet | CANONICAL_PRIMARY_SOURCE | 212564 | c8efb23b249b38d9c8b377de055a5da8bee8380f3d7f1be34b089c7195e913c9 | 2000 | 17 | True | paired_bootstrap.py; bootstrap_validation.py; task09_report_generator.py; task10_preflight.py | VERIFIED |
| artifacts/bootstrap/exp02_bootstrap_replicates.parquet | MIRROR_COPY_RETAINED_FOR_COMPATIBILITY | 212564 | c8efb23b249b38d9c8b377de055a5da8bee8380f3d7f1be34b089c7195e913c9 | 2000 | 17 | True | test_task09_advanced_analysis.py; backward compatibility | VERIFIED |
