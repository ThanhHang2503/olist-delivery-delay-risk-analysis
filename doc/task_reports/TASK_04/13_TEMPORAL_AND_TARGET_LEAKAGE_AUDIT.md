# 13 — TEMPORAL & TARGET LEAKAGE AUDIT REPORT (TASK 04.13 / W21)

Xem đầy đủ kết quả kiểm toán tại [feature_leakage_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/feature_leakage_audit.csv), [historical_feature_leakage_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/historical_feature_leakage_audit.csv), [truncation_test_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/truncation_test_results.csv) và [future_perturbation_test_results.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/future_perturbation_test_results.csv).

## 1. Kiểm toán Feature & Historical Leakage
- **`Feature Set A` (`66` cols) & `Feature Set B` (`93` cols):** `0` cột trùng blacklist, `0` cột chứa review/target, `0` cột hậu kiểm giao hàng (`PASS`).
- **`Historical Leakage Audit` (`6` hạng mục):** `0` future approvals, `0` future deliveries, `0` future reviews, `0` same-timestamp ties, `0` self-inclusion, `0` global aggregations (`PASS`).

## 2. Truncation Test & Future Perturbation Test
- **Truncation Test (`3` mốc cắt lịch sử: `2017-09-01` (`21,960` đơn), `2018-02-01` (`50,144` đơn), `2018-05-01` (`69,832` đơn)):** Cắt bỏ toàn bộ đơn mua sau cutoff và đặt `NaT` cho mọi sự kiện approval/delivery `>= cutoff` trước khi dựng Event Store → đối chiếu `7` cột lịch sử cốt lõi với kết quả full-dataset: **`Max_Abs_Diff = 0.0`** trên cả `3/3` mốc (`PASS`). *(Ghi chú: ở lần chạy nháp đầu tiên, bài test này phát hiện 1 lỗi lọc nhầm đơn có `delivery < cutoff <= approval` trong script test truncation và đã được sửa triệt để ngay trong TASK 04)*.
- **Future Perturbation Test (`cutoff = 2018-02-01`):** Đột biến toàn bộ `48,677` bản ghi tương lai trên bản sao bộ nhớ (`is_late = 1`, `delivery_delay_days = 99`, `review_score = 1.0`) → các feature của `50,144` đơn trước cutoff cho **`Max_Abs_Diff = 0.0` (`PASS`)**.

## 3. Giới hạn EDA toàn giai đoạn
Do TASK 03 đã thực hiện EDA trên toàn bộ lịch sử, từ TASK 04 trở đi tuyệt đối không lựa chọn feature dựa trên hiệu suất trên Test và không tạo cờ đánh dấu tháng bất thường (`2018-03`).
