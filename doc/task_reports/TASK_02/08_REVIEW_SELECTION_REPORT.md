# 08 — BÁO CÁO XỬ LÝ VÀ CHỌN REVIEWS (TASK 02.10 & DECISION 01)

Minh chứng tại [review_selection_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/review_selection_summary.csv), [review_conflict_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/review_conflict_summary.csv) và `data/interim/order_reviews_selected.parquet`.

## 1. Bảo toàn dữ liệu chi tiết và thực hiện DECISION 01
- Nguồn `olist_order_reviews_dataset.csv`: **`99,224` bản ghi** thuộc **`98,673` đơn hàng**, cặp `(review_id, order_id)` duy nhất `100%` (không loại bản ghi dựa trên `review_id` đơn lẻ).
- **Quy tắc chọn bản ghi mới nhất:** Sắp xếp tăng dần theo `(order_id, review_creation_date, review_answer_timestamp, review_id)` (`na_position="first"`) và chọn bản ghi cuối cùng cho mỗi `order_id`. Có `0` trường hợp đa review bị hòa hoàn toàn cả hai mốc thời gian phải phân xử bằng `review_id`.
- Toàn bộ **`547` đơn đa review**, **`202` đơn khác điểm**, và **`96` đơn xung đột nhãn nhị phân (`<=2` vs `>2`)** được giữ lại đầy đủ kèm các cờ `has_multi_review`, `has_review_score_conflict`, `has_review_binary_conflict` để phục vụ Sensitivity Analysis tại `TASK 09`.

## 2. So sánh phân bố trước và sau tổng hợp (Kiểm tra chất lượng dữ liệu)
- Trước tổng hợp (`99,224` bản ghi): `14,575` bản ghi `<= 2` (`14.69%`), `84,649` bản ghi `> 2` (`85.31%`).
- Sau tổng hợp cấp `order_id` (`98,673` đơn có review): `14,495` đơn `review_score <= 2` (`14.69%`), `84,178` đơn `review_score > 2` (`85.31%`).
- **`768` đơn không có đánh giá** (`has_review = False`) giữ `review_score = NaN`.
- **Kiểm soát Leakage (W07):** Mọi cột liên quan đến review (`review_score`, `has_review`, `review_count`, `has_multi_review`, các cờ xung đột, timestamps) đều được đánh dấu hậu nghiệm (`AVAILABLE_AFTER_REVIEW`) và **cấm dùng làm feature dự báo sớm**.
