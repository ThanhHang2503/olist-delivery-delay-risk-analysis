# GIAO THỨC EXP-PROP-02 CHÍNH THỨC TRƯỚC KHI MỞ TEST (`EXP_02_FINAL_PRE_TEST_PROTOCOL`)

- **Trạng thái:** `LOCKED_BEFORE_TEST_UNLOCK` (`DEC-040`)
- **Cấu trúc so sánh chính:** `Feature Set B (93)` vs `Feature Set A (66)` trên cùng họ mô hình (`Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM`) và **Controlled Ablation A / B1 / B2 / B3** dùng cố định siêu tham số `RAND_A_19_4a7180`.
- **Siêu tham số cố định cho Ablation (`RAND_A_19`):** `n_estimators=300, max_depth=16, min_samples_leaf=20, min_samples_split=10, max_features='sqrt', class_weight=None, n_jobs=4, random_state=42`.
- **Metric chính:** `Average Precision (AP)` với ngưỡng có ý nghĩa thực tế `ΔAP >= 0.005` (`DEC-025`).
- **Kiểm định thống kê ở TASK 09:** `Paired Block Bootstrap` `2,000` lần lặp theo ngày (`seed=42`, `CI 95%`) + `Holm-Bonferroni` (`alpha=0.05`).
- **7 phân khúc lịch sử phân tích tại TASK 09:** Seller Cold-Start (`0`), Seller Thin (`1–4`), Seller Sufficient (`>=5`), Route Cold-Start (`0`), Route Thin (`1–4`), Route Sufficient (`>=5`), Mixed Cold-Start (`>=1` đầu cold-start).

## Bảng cấu hình Controlled Ablation đã khóa trước Test

| Variant | Model_ID | Features | Transformed | Locked Threshold | Val AP | Nguồn | SHA-256 Prefix |
|---|---|---:|---:|---:|---:|---|---|
| `A` | `random_forest_a_after_tuning` | 66 | 563 | 0.15476736 | 0.216009 | `REUSED_FROM_TASK_07_EXACT_MATCH` | `8130bbb59c1e856e...` |
| `B1` | `exp02_ablation_rf_b1` | 82 | 579 | 0.18313835 | 0.211645 | `FITTED_IN_TASK_08_BEFORE_TEST_UNLOCK` | `8ec679f1a602a774...` |
| `B2` | `exp02_ablation_rf_b2` | 77 | 574 | 0.19403585 | 0.208232 | `FITTED_IN_TASK_08_BEFORE_TEST_UNLOCK` | `b5195885e69385e6...` |
| `B3` | `random_forest_b_after_tuning` | 93 | 590 | 0.20041726 | 0.207890 | `REUSED_FROM_TASK_07_EXACT_MATCH` | `1699d3245c4ba728...` |
