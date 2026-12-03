# 18 — TEST LOCK & LEAKAGE PREVENTION REPORT (TASK 05.22)

Xem chính sách khóa tập kiểm thử tại [test_access_policy.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/test_access_policy.yaml), nhật ký truy cập tại [TEST_ACCESS_LOG.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/TEST_ACCESS_LOG.csv), kiểm toán tại [test_lock_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/test_lock_validation.csv) và hợp đồng thực nghiệm tại [experimental_data_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/experimental_data_contract.yaml).

## 1. Trạng thái khóa chính thức: `TEST_LOCKED_FOR_MODEL_SELECTION`

- **Được phép trong TASK 05 (đã ghi log vào `TEST_ACCESS_LOG.csv`):** Xác định danh sách `order_id` của Nominal Test (`14,171` đơn), mốc `min(Test.T1) = 2018-06-19 08:56:46`, SHA-256 (`987e135134bd475a...`), kiểm tra thứ tự thời gian và kiểm chứng tương thích schema cơ học — **tuyệt đối không** tính phân phối target Test, không fit preprocessor, không tính metric mô hình trên Test.
- **Cấm đến trước khi khóa hoàn toàn ở TASK 08:** Dùng Test để chọn feature, tuning hyperparameters, xác định threshold, ước lượng class weights hoặc lựa chọn mô hình chính.
- **Kiểm soát code-level:** Hàm `load_experimental_data(allow_test=False)` mặc định loại trừ hoàn toàn `Test` và ghi nhật ký từng lần truy cập vào `doc/logs/TEST_ACCESS_LOG.csv` (lưu ý minh bạch: kiểm soát bằng policy + logic + log, không tự mã hóa file gây cản trở người dùng kiểm tra).

## 2. Giới hạn minh bạch về EDA toàn giai đoạn (TASK 03)

Vì TASK 03 đã phân tích mô tả tổng hợp trên toàn bộ giai đoạn `2016-09..2018-10`, báo cáo không tuyên bố tập Test chưa từng được quan sát ở mức tổng hợp EDA. Từ TASK 05 trở đi, mọi quyết định học máy, tiền xử lý, mô hình và ngưỡng quyết định được cô lập hoàn toàn khỏi tập Test cho đến giai đoạn đánh giá cuối cùng ở TASK 08.
