# 12 — POINT-IN-TIME CORRECTNESS REPORT (TASK 04.12)

Xem kết quả đối chiếu tại [point_in_time_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/point_in_time_validation.csv) và [historical_feature_sample_validation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/feature_engineering/historical_feature_sample_validation.csv).

## 1. Các bất biến Point-in-Time đã xác minh trên `94,472 / 94,472` đơn
- **`Max(Source_Event_Available_At) < prediction_timestamp`:** **`0`** vi phạm trên cả 4 luồng sự kiện (`Seller Approval`, `Seller Delivery`, `Route Approval`, `Route Delivery`).
- **Xử lý trùng timestamp (`Available_At == T1`):** Từ chối nghiêm ngặt bằng `np.searchsorted(..., side="left")` (`0` sự kiện trùng mốc thời gian được phép lọt vào lịch sử) — đã kiểm chứng thêm bằng unit test tổng hợp ở dây chuyền `pytest`.
- **Chống tự gộp chính mình (`Source_Order_ID != Current_Order_ID`):** **`0`** vi phạm trên toàn bộ `94,472` đơn.

## 2. Kiểm chứng tái hiện thủ công (`historical_feature_sample_validation.csv`)
Đối chiếu `5` đơn đại diện trải đều từ `2016-09` (cold-start `0/0`) đến `2017-11` (seller lớn `876` đơn lịch sử, tỷ lệ trễ `3.7671%`, route `SP -> RJ` `2,954` đơn) trực tiếp từ luồng sự kiện thô vs Point-in-Time Engine: **`5/5` khớp tuyệt đối `Exact_Match = True`**.

## 3. Giới hạn trung thực về Snapshot
Do Olist là dataset lịch sử tĩnh chứ không có event log thay đổi từng cột sản phẩm/giá/địa chỉ, chỉ các sự kiện có timestamp tường minh (`order_approved_at`, `order_delivered_customer_date`) mới được xác minh Point-in-Time tuyệt đối; các thuộc tính tĩnh của sản phẩm/giỏ hàng mang giả định cố định từ lúc đặt hàng.
