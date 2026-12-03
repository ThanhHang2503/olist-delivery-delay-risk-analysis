# 10 — MISSING VALUE STRATEGY REPORT (TASK 05.12)

Xem chi tiết tại [missing_strategy_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/missing_strategy_registry.csv), [train_missing_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/train_missing_profile.csv), [imputation_fit_scope.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/imputation_fit_scope.csv), [missing_edge_case_tests.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/missing_edge_case_tests.csv) và biểu đồ [09_missing_before_after_preprocessing.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/09_missing_before_after_preprocessing.png).

## 1. Nguyên tắc bất di bất dịch

- Không tính median toàn bộ dataset, không dùng Validation/Test để học giá trị điền khuyết, không ghi đè `NaN` trong `data/processed/`.
- Mọi bộ điền khuyết (`SimpleImputer`) chỉ được `fit` trên **`Effective Train`** (cho mô hình Outer) hoặc **`Fold Train Effective`** (độc lập cho từng fold CV).

## 2. Chiến lược theo nhóm biến

1. **Biến số liên tục & tỷ lệ (`Continuous / Ratio`):** `SimpleImputer(strategy="median", keep_empty_features=True)`.
2. **Biến lịch sử Point-in-Time (`Historical Counts & Rates`):**
   - Các biến đếm (`*_count`): giữ `0` nguyên thủy khi thực sự chưa có sự kiện trước `T1`.
   - Các biến tỷ lệ/trung bình (`seller_hist_late_rate`, `route_hist_late_rate`, ...): giữ nguyên `NaN` ở dữ liệu model-ready khi mẫu số bằng `0`; không gán thành `0%`. Trong fitted pipeline, `SimpleImputer(strategy="median")` điền giá trị trung vị từ Effective Train đi kèm các cờ `seller_cold_start_flag`, `seller_low_history_sample_flag`, `route_cold_start_flag`, `route_low_history_sample_flag` để mô hình phân biệt rạch ròi đơn chưa có lịch sử.
3. **Cờ thiếu dữ liệu (`Missing Indicators`):** Không bật `add_indicator=True` máy móc vì đã có sẵn các cờ chuyên biệt (`missing_weight_flag`, `missing_volume_flag`, `missing_distance_flag`, `seller_cold_start_flag`, `route_cold_start_flag`).
4. **Biến phân loại (`Categorical`):** `SimpleImputer(strategy="constant", fill_value="__MISSING__")` tách riêng giá trị thiếu thật sự khỏi category `'unknown'` hợp lệ của Olist hoặc category chưa từng gặp trong Train.

## 3. Kiểm chứng Edge Cases (`missing_edge_case_tests.csv = 3/3 PASS`)

- `Transform_All_Missing_Numeric_With_Train_Imputer`: PASS (`0` `NaN` ở đầu ra).
- `Transform_Unseen_And_Missing_Categorical`: PASS (không lỗi, `0` `NaN`).
- `Fit_With_All_Missing_Column_keep_empty_features`: PASS (giữ ổn định schema khi cột rỗng hoàn toàn trong mini-batch).
