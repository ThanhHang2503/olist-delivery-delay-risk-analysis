# 14_EXP_PROP_02_RESEARCH_CONCLUSION — KẾT LUẬN CHÍNH THỨC THÍ NGHIỆM EXP-PROP-02

_Ngày xuất tự động từ artifact thật: 2026-12-04 03:33:28_

## Tóm tắt kết luận thực nghiệm (`NEGATIVE_DEGRADATION_IN_TEST_COHORT`)
```json
{
  "protocol_id": "EXP-PROP-02",
  "dec_reference": "DEC-043",
  "primary_contrast": "B3 - A",
  "original_delta_ap": -0.012163330975370645,
  "ci95_lower": -0.018716152727439875,
  "ci95_upper": -0.0057946199961164116,
  "practical_threshold": 0.005,
  "point_estimate_meets_practical": false,
  "ci_excludes_zero": true,
  "ci_upper_below_practical": true,
  "statistical_outcome_classification": "NEGATIVE_DEGRADATION_IN_TEST_COHORT",
  "hypothesis_h1_supported": false,
  "main_model_kept_unchanged": "random_forest_a_after_tuning",
  "n_unique_prediction_days": 70,
  "valid_replicates": 2000
}
```

- **Diễn giải trung thực:** Trên quần thể Nominal Test (`14,171` đơn / `70` ngày dự đoán), việc bổ sung 27 đặc trưng lịch sử Seller & Route (`B3`) làm `AP` giảm `-0.012163` (`95% CI [-0.018716, -0.005795]`), nằm hoàn toàn dưới ngưỡng thực tế `+0.005` và dưới `0`. Không ủng hộ giả thuyết `H1`; **Feature Set A (Main Model)** tiếp tục được giữ nguyên bất biến (`DEC-042`).
