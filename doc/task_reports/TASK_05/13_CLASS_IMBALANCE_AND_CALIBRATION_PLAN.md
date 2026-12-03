# 13 — CLASS IMBALANCE & PROBABILITY CALIBRATION PLAN (TASK 05.16)

Xem phân bố lớp chi tiết tại [train_validation_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/train_validation_distribution.csv), [cv_fold_distribution.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/cv_fold_distribution.csv) và biểu đồ [08_train_val_class_distribution.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/experimental_setup/08_train_val_class_distribution.png).

## 1. Phân bố mất cân bằng lớp trên các tập hợp lệ (chỉ Train & Validation)

- **`Train Effective` (`62,654`):** Positive = `8,505` (`13.5746%`), Negative = `54,149` (`Imbalance Ratio = 6.3667 : 1`).
- **`Validation Effective` (`11,560`):** Positive = `1,260` (`10.8997%`), Negative = `10,300` (`Imbalance Ratio = 8.1746 : 1`) — phản ánh xu hướng dịch chuyển tỷ lệ đánh giá thấp giảm dần theo thời gian (`target drift`).
- **Trong `5` CV Folds:** Positive Rate của Fold Train tăng dần `10.53% → 12.14%`; Fold Val dao động tự nhiên `10.96% → 19.22%` (`853..1,642` positive samples/fold).

## 2. Chiến lược kiểm soát mất cân bằng lớp đề xuất cho TASK 06–07

1. **Giữ phân bố tự nhiên (không SMOTE / không oversampling / không undersampling trong TASK 05):** Bảo toàn tỷ lệ nền thực tế của Olist.
2. **So sánh có kiểm soát `class_weight=None` vs `class_weight="balanced"` (hoặc `"balanced_subsample"` cho Random Forest):** Đưa `class_weight` vào search space của `Logistic Regression`, `Decision Tree`, `Random Forest`, `LightGBM` mà không chồng chéo nhiều cơ chế weighting cùng lúc. Mọi trọng số đều tự động tính theo tần suất lớp của từng `Fold Train` / `Effective Train`, tuyệt đối không dùng tỷ lệ của Validation/Test.
3. **Kế hoạch Calibration (TASK 08):** Vì `class_weight="balanced"` làm dịch chuyển xác suất dự đoán về vùng `0.5`, các task sau bắt buộc đánh giá `Brier Score` và biểu đồ `Reliability Diagram` trước khi khóa ngưỡng quyết định; nếu thực hiện post-hoc calibration (Platt/Isotonic), chỉ được fit trên tập con hợp lệ theo thời gian tách biệt hoàn toàn với Test.
