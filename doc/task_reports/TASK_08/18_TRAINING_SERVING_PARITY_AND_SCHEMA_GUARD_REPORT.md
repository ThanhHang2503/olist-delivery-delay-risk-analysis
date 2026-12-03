# 18_TRAINING_SERVING_PARITY_AND_SCHEMA_GUARD_REPORT — TRAINING–SERVING PARITY VÀ KIỂM SOÁT HỢP ĐỒNG ĐẦU VÀO

_Ngày xuất tự động từ artifact đã kiểm chứng: 2026-12-04 02:11:03_

## Kết quả kiểm thử Payload vs Batch & Edge-Case Guards

| Nominal_Split | order_id | Payload_Prob | Batch_Prob | Abs_Score_Diff | Pred_Match | Risk_Band | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Train | bfbd0f9bdef84302105ad712db648a6c | 0.193605 | 0.193605 | 0.000000 | True | HIGH_RISK | PASS |
| Train | 1ff217aa612f6cd7c4255c9bfe931c8b | 0.110190 | 0.110190 | 0.000000 | True | MEDIUM_RISK | PASS |
| Train | cd3b8574c82b42fc8129f6d502690c3e | 0.122900 | 0.122900 | 0.000000 | True | MEDIUM_RISK | PASS |
| Train | ed8c7b1b3eb256c70ce0c74231e1da88 | 0.201461 | 0.201461 | 0.000000 | True | HIGH_RISK | PASS |
| Validation | 78319eed3d0e14a32693dcb23db4c0d6 | 0.100814 | 0.100814 | 0.000000 | True | MEDIUM_RISK | PASS |
| Validation | 9b3149eabe3d80fae592727f31f103dd | 0.101172 | 0.101172 | 0.000000 | True | MEDIUM_RISK | PASS |
| Validation | a6cf11644446a2f66b35c06a3b61917a | 0.103064 | 0.103064 | 0.000000 | True | MEDIUM_RISK | PASS |
| Validation | e34b841641aa07f65aedb6b71194a2e2 | 0.109179 | 0.109179 | 0.000000 | True | MEDIUM_RISK | PASS |
| Test | 0865bf48f1aecd458a5a2ff3211dee8c | 0.113355 | 0.113355 | 0.000000 | True | MEDIUM_RISK | PASS |
| Test | 18898a06fcd1e440c28bd18943ea0e92 | 0.097724 | 0.097724 | 0.000000 | True | LOW_RISK | PASS |
| Test | 298b1dfbb58e9e8e2a9413528c1da46f | 0.124522 | 0.124522 | 0.000000 | True | MEDIUM_RISK | PASS |
| Test | 160420ae694e387c891a4443edb1466d | 0.077818 | 0.077818 | 0.000000 | True | LOW_RISK | PASS |
| CONTRACT_GUARD | forbidden_is_late | NaN | NaN | 0.000000 | True | REJECTED_AS_EXPECTED | PASS |
| CONTRACT_GUARD | zero_items | NaN | NaN | 0.000000 | True | REJECTED_AS_EXPECTED | PASS |
| CONTRACT_GUARD | t1_before_t0 | NaN | NaN | 0.000000 | True | REJECTED_AS_EXPECTED | PASS |
