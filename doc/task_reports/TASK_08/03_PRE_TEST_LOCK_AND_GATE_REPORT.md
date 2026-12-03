# 03_PRE_TEST_LOCK_AND_GATE_REPORT — NIÊM PHONG PRE-TEST LOCK VÀ CỔNG KIỂM TRA

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Pre-Test Gate Results (`PRE_TEST_GATE_PASS`)

| Gate_Check_ID | Passed | Status | Notes |
| --- | --- | --- | --- |
| G01_PREFLIGHT_W43_W49 | True | PASS | All W43-W49 follow-ups PASS |
| G02_MAIN_MODEL_SELECTION_DOC | True | PASS | Decision doc recorded pre-Test |
| G03_MAIN_MODEL_SHA_MATCH | True | PASS | Byte-exact Main Model SHA-256 match |
| G04_VAL_PARITY_LT_1E12 | True | PASS | Max diff=1.6653345369377348e-16 |
| G05_ABLATION_LOCKED | True | PASS | A/B1/B2/B3 locked |
| G06_PRE_TEST_REGISTRY_19 | True | PASS | 17 official states + 2 B1/B2 = 19 distinct pipelines |
| G07_NO_PREMATURE_TEST_READ | True | PASS | 0 prior AUTHORIZED_TEST_READ rows |

## Chi tiết khóa Main Model (`models/main_model/main_model_lock.json`)
- `Source SHA-256`: `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`
- `Main Model SHA-256`: `8130bbb59c1e856ed11362e2e469301ddf7a312647f0f8adbc803c812e6cdf0c`
- `Validation Reload Parity Max Diff`: `1.6653345369377348e-16`
- `Calibration Applied`: `False`
- `Pre-Test Manifest SHA-256`: `61f94164b755b5d169e153e573ead15c14bafa853a5d0fba80dcc1f61142554c  PRE_TEST_LOCK_MANIFEST.json`
