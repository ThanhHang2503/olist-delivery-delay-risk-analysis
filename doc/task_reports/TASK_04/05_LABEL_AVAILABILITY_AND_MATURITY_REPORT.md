# 05 — LABEL AVAILABILITY & MATURITY REPORT (TASK 04.4 & 04.16)

Xem [target_label_availability.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/target_label_availability.csv), [label_delay_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/label_delay_profile.csv) và [label_maturity_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/label_maturity_summary.csv).

## 1. Xác định `label_available_at`
- Gán `label_available_at = selected_review_answer_timestamp` (`100%` non-null trên đơn có review, `0` trường hợp nhỏ hơn `selected_review_creation_date`).
- Mọi đơn trong `POP_MODEL_ELIGIBLE_T1` (`94,472`) đều thỏa nghiêm ngặt `label_available_at > prediction_timestamp`.

## 2. Phân bố độ trễ nhãn (`T1 -> T4`) & Right Censoring
- **`T1` đến `label_available_at` (`n = 94,472`):** Mean `15.08` ngày, Median **`12.90` ngày**, Q1 `8.85`, Q3 `18.74`, P90 `25.76`, P95 **`30.53` ngày**, P99 `43.21` ngày, Max `528.13` ngày.
- **`Delivery T3` đến `label_available_at` (`n = 94,464`):** Median **`1.92` ngày** (P90 `5.25` ngày).
- **Độ trưởng thành nhãn (`Label Maturity`):**
  - Trong `30` ngày sau `T1`: quan sát được `89,396` nhãn (**`94.63%`**).
  - Trong `60` ngày sau `T1`: quan sát được `94,055` nhãn (**`99.56%`**).
  - **Right-censoring cuối dataset:** `6,542` đơn có `T1` cách thời điểm kết thúc quan sát review (`2018-10-29`) dưới `90` ngày, nhưng `0` đơn dưới `60` ngày (do `max(order_approved_at)` trong tập hợp lệ là `2018-08-29`). Không tự đổi nhãn sang cửa sổ cố định nếu chưa được duyệt.
- Xem [target_monthly_and_label_delay.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/feature_engineering/target_monthly_and_label_delay.png).
