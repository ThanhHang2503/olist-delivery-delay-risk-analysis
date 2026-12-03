# 01 — PREFLIGHT GATE & KHẮC PHỤC `W36–W42`

- **Kết luận Gate:** `PASS` toàn bộ 7/7 hạng mục ([task06_correction_register.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/training/task06_correction_register.csv)).
- **`W36` (Strict `<` Label Availability):** Xác minh Trường hợp A (`0` bản ghi `== cutoff` ở Outer Train `62,654`, Outer Val `11,560`, 5 CV folds và fixture `-1s/==/+1s/NaT`). Đã chuẩn hóa assertion `<` trong `baseline.py`, `baseline_cv.py` và đính chính báo cáo 02 của TASK 06.

| Warning_ID | Actual_Result | Status |
| --- | --- | --- |
| W36 | Case A confirmed: 0 records == cutoff in Train/Val/CV; Illegal_Included=0 across 9 slices + fixture; updated assertions & report 02 | PASS |
| W37 | All 9 fixtures PASS with exact brute-force match & [0, 1] compliance | PASS |
| W38 | 5 folds matched on exact CV Effective Validation slices; baseline Mean AP=0.153781 (ddof=1 std=0.032458) | PASS |
| W39 | Erratum added clarifying AP is primary metric and secondary Brier/LogLoss do not auto-disqualify weighted candidates | PASS |
| W40 | .git/HEAD=ref: refs/heads/main, logs_exist=False, pip_check_ok=True | PASS |
| W41 | average_precision_score verified; PR curve preserves recall=0.0, precision=1.0 endpoint=True | PASS |
| W42 | AP diff=0.00e+00 (< 1e-12); exact parity=True | PASS |

## Kiểm chứng Git & Environment (`W40`)

| Item | Result | Status |
| --- | --- | --- |
| Git_HEAD_ReadOnly | ref: refs/heads/main | PASS |
| Git_Commit_Log_Exists | False | PASS |
| Pip_Check | No broken requirements found. | PASS |
| Prior_Pytest_77_Baseline_Verification | Verified in TASK 06 final run (77/77); fresh regression scheduled end of TASK 07 | PASS |
