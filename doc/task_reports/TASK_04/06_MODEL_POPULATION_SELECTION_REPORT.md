# 06 — MODEL POPULATION SELECTION & SELECTION BIAS REPORT (TASK 04.5)

Xem [model_population_funnel.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/model_population_funnel.csv), [model_population_exclusions.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/model_population_exclusions.csv), [population_bias_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/population_bias_comparison.csv), [model_eligibility.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/model_eligibility.parquet) và [model_population_funnel_and_target.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/feature_engineering/model_population_funnel_and_target.png).

## 1. Phễu lọc quần thể mô hình (`99,441 → 94,472`)
1. Tất cả `clean_orders`: `99,441` (`14.69%` dương trên đơn có review).
2. `delivered`: `96,478` (loại `2,963` đơn chưa giao/hủy: `shipped 1,107`, `canceled 625`, `unavailable 609`, `invoiced 314`, `processing 301`, `created 5`, `approved 2`).
3. Có review hợp lệ `[1, 5]`: `95,832` (loại `646` đơn delivered thiếu review).
4. `T1` hợp lệ (`>= T0`): `95,818` (loại `14` đơn thiếu `order_approved_at`).
5. `label_available_at > T1`: `95,804` (loại `14` đơn đã có review tại/trước `T1`).
6. Chưa giao cho khách tại/trước `T1`: `95,756` (loại `48` đơn đã giao tại/trước `T1`).
7. **Chưa bàn giao vận chuyển tại/trước `T1` (Model-Ready T1):** **`94,472`** (`95.00%` tổng đơn; loại `1,284` đơn `CARRIER_HANDOFF_AT_OR_BEFORE_T1`; giữ `12,140` dương = **`12.8504%`**).

## 2. Phân tích Selection Bias (Bắt buộc công bố khi suy luận)
- Nhóm bị loại có tỷ lệ trải nghiệm tiêu cực hoàn toàn khác biệt: `canceled` (`76.86%`), `unavailable` (`84.87%`), `processing/invoiced/shipped` (`69.67%–92.88%`).
- Mô hình học trên tập `eventually delivered & reviewed`. Khi dự đoán thực tế tại `T1`, hệ thống **không biết trước** đơn có `delivered` hay có `review` hay không — tuyệt đối không yêu cầu người dùng nhập thông tin hậu nghiệm này và không tuyên bố mô hình đã được kiểm chứng trên đơn bị hủy hoặc thiếu review.
