# Model Card — `random_forest_a_after_tuning` (`RAND_A_19_4a7180`)

## 1. Model Identity & Lock Status
- **Model ID:** `random_forest_a_after_tuning` (`RAND_A_19_4a7180`)
- **Algorithm:** `RandomForestClassifier(n_estimators=300, max_depth=16, min_samples_leaf=20, min_samples_split=10, max_features='sqrt', class_weight=None, random_state=42, n_jobs=4)`
- **Feature Set:** `Feature Set A` (`66` Base Features at `T1 = order_approved_at`, `563` transformed features via `TREE_PREPROCESSOR`; zero seller/route historical dependency)
- **Training Refit Policy (`DEC-029` / `DEC-041`):** Option A (`Effective Train = 62,654` orders); zero Train+Val refit, zero post-hoc calibration.
- **Official Binary Threshold:** `0.1547673640213468` (selected strictly on `Effective Validation` via `DEC-030`).
- **SHA-256 (`models/main_model/main_model.joblib`):** `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c` (`21,739,115` bytes).

## 2. Intended Use & Scope
- **Intended Use:** Early-warning prioritization of newly approved orders (`T1 = order_approved_at`) at elevated risk of receiving a **low customer review score (`review_score <= 2`)** — used strictly as an exploratory **negative customer experience proxy** for CSKH / operations triage and academic analysis.
- **Out-of-Scope & Prohibited Uses:**
  - **MUST NOT** be used as the sole basis to automatically cancel, block, or reject customer orders (`W55`).
  - **MUST NOT** interpret output probability as a verified physical product return probability (dataset lacks physical return labels).
  - **MUST NOT** infer causal treatment effects from predicted scores or What-if perturbations.

## 3. Performance Trajectory (Temporal Validation & Frozen Test)
| Population | N | Positives (Prev) | AP | ROC-AUC | Brier | F1+ (@0.1548) | Recall+ | Precision+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Effective Train | 62,654 | 8,505 (13.57%) | 0.397488 | 0.788645 | — | — | — | — |
| 5-Fold Expanding CV | Mean | — | 0.265878 ± 0.039434 | — | — | — | — | — |
| Effective Validation | 11,560 | 1,260 (10.90%) | 0.216009 | 0.626193 | 0.093723 | 0.263716 | 0.345238 | 0.213340 |
| **Nominal Test (Frozen)** | **14,171** | **1,358 (9.58%)** | **0.171554** | **0.585716** | **0.085264** | **0.216435** | **0.275405** | **0.178265** |

## 4. Calibration, Data Availability & Known Failure Modes (`W55`)
- **Calibration Limitation:** Uncalibrated Random Forest scores overestimate Test prevalence (`Mean Score = 0.123527` vs `Test Prevalence = 0.095830`, `Abs Cal Gap = 0.027697`, `10-bin ECE = 0.029655`).
- **T1 Information Ceiling & Failure Modes:** Because `T1` precedes carrier handoff (`order_delivered_carrier_date`) and transit events, unforeseen post-approval shipping delays (carrier bottlenecks, peak spikes, remote-route delays) are associated with a notable share of False Negatives (`984` FN on Test, of which `21.75%` were delivered late post-`T1`), while False Positives (`1,724` FP) reflect elevated baseline risk characteristics where delivery ultimately succeeded cleanly.
- **Snapshot Assumptions:** Item/payment/weight/distance attributes come from static Olist relational snapshots assumed settled at `T1`.
- **Governance Note (`DEC-047` / `W62`):** Official inference policy is strictly **Binary Alert with Uncalibrated Class-1 Probability Score** (`alert = int(score >= 0.1547673640213468)`). Three-tier `LOW/MEDIUM/HIGH` risk bands and `0.65 * threshold` sub-thresholds are deprecated and excluded from official policy; `alert = 0` must never be interpreted as a guarantee of zero operational risk.
