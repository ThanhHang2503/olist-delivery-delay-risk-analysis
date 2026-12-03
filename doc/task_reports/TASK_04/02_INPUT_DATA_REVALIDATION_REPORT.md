# 02 — INPUT DATA REVALIDATION REPORT (TASK 04.2)

- **Raw Data (`data/raw_data/`, `9` tệp CSV):** Khớp SHA-256 `9/9` tệp (`1,550,922` dòng, `126,186,995` bytes).
- **Interim Data (`data/interim/`, `12` tệp):** Khớp SHA-256 `12/12` tệp; tệp trung tâm [clean_orders.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/interim/clean_orders.parquet) có `99,441` dòng × `126` cột (`SHA256: 4736cc5f164d8ed159795b3ef7ce36a511cfb48b2361e9229510bf62d2a7cb36`), khóa `order_id` duy nhất 100%.
- **Baseline đối chiếu TASK 02/03 khớp tuyệt đối:** `delivered = 96,478`, `canceled = 625`, `has_review = 98,673`, `missing_review = 768`, `review <= 2 = 14,495`, `eligible_delivery_kpi = 96,447`, `is_late = 6,534` (`6.7747%`).
- Số lượng cuối cùng của dataset mô hình (`94,472`) không dùng mặc định con số `95,801` của EDA mà được xác định tường minh qua các quy tắc `T1` và điều kiện hợp lệ ở TASK 04.
