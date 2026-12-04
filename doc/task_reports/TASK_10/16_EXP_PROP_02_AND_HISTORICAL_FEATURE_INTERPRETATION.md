# 16_EXP_PROP_02_AND_HISTORICAL_FEATURE_INTERPRETATION — GIẢI THÍCH KẾT HỢP EXP-PROP-02 & HISTORICAL DRIFT

_Ngày xuất tự động từ artifact thật: 2026-12-04 14:57:57_

- Main Model (`random_forest_a_after_tuning`) sử dụng `66` Base Features (`Set A`); **không gán bất kỳ SHAP attribution nào của Set A cho 27 đặc trưng lịch sử của Set B**.
- Kết luận khóa `EXP-PROP-02`: `NEGATIVE_DEGRADATION_IN_TEST_COHORT` (`Delta_AP B3-A = -0.012163`, `95% CI = [-0.018716, -0.005795]`).
