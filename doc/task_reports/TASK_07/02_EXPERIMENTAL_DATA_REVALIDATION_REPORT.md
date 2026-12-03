# 02 — TÁI XÁC MINH DỮ LIỆU ĐẦU VÀO & TEST LOCK (`TASK 07.2`)

- `Effective Train`: `62,654` (`8,505` pos = `13.5746%`); `Effective Validation`: `11,560` (`1,260` pos = `10.8997%`); `Nominal Test`: `14,171` (KHÓA tuyệt đối).
- Ranh giới thời gian `T1`: Train kết thúc `2018-04-12 15:35:24`, Validation bắt đầu `2018-04-12 15:35:25` đến `2018-06-19 08:36:58`, Test bắt đầu `2018-06-19 08:56:46`.

| Check_Item | Status | Detail |
| --- | --- | --- |
| Raw_Interim_Processed_SHA256 | PASS | raw=9, interim=12, proc=6 |
| Baseline_Dummy_Artifact_SHA256 | PASS | e248bd347c17382b4b0b3164a951bde43092544cb6bc0a67ba220262d187f14c |
| Feature_Set_A_B_Population_Parity | PASS | Train+Val rows=80301, Set A=66, Set B=93 |
| Test_Lock_Boundary_Precedence | PASS | Val_max=2018-06-19 08:36:58 < Test_min=2018-06-19 08:56:46 (14,171 locked) |
| CV_Fold_Assignments_5Folds | PASS | Total CV assignment rows=224304 |
