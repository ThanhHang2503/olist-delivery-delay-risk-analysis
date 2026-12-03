# 10 — SELLER PERFORMANCE REPORT (TASK 03.10, W11 & W12)

## 1. Phân tích qua Seller Bridge & Phân khúc quy mô (`seller_performance.csv`, `seller_volume_segments.csv` & FIG-13)
Sử dụng bảng nối `order_seller_bridge.parquet` (mỗi `(order_id, seller_id)` duy nhất nên không đếm trùng item trong cùng 1 seller trên 1 đơn):
- Toàn bộ hệ thống ghi nhận `3,095` seller, trong đó `2,968` seller có ít nhất 1 đơn đủ điều kiện KPI (`97,769` lượt tham gia seller-order KPI).
- **Cấu trúc quy mô cực kỳ lệch (long-tail sellers):**
  - Nhóm `< 10` đơn: `1,858` seller (`60.03%` số seller) chỉ đóng góp `5,957` đơn tham gia (`6.09%`), tỷ lệ trễ gộp `6.75%`.
  - Nhóm `10–29` đơn: `610` seller (`19.71%`), `10,200` đơn, tỷ lệ trễ gộp `6.47%`.
  - Nhóm `30–99` đơn: `417` seller (`13.47%`), `22,693` đơn, tỷ lệ trễ gộp `6.61%`.
  - Nhóm `>= 100` đơn: `210` seller (`6.79%`) chiếm tới `58,919` lượt đơn KPI (`60.26%`), tỷ lệ trễ gộp `6.77%`.

## 2. Kiểm soát ngưỡng mẫu W11 (`seller_sample_quality.csv`)
Bảng [seller_sample_quality.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/seller_sample_quality.csv) chứng minh vì sao **không được xếp hạng thô seller ít mẫu**:
- Nếu không lọc ngưỡng (`>=1` đơn): seller cao nhất có tỷ lệ trễ `100.0%` chỉ từ `2` đơn!
- Ngưỡng `>= 30` đơn (khuyến nghị mặc định `W11`): giữ được `627` seller (`20.26%` số seller) nhưng bao phủ tới `83.47%` đơn tham gia và `83.78%` số đơn trễ; mức trễ cao nhất ở nhóm này là `32.56%` (`14/43`).
- Ngưỡng `>= 50` đơn: `425` seller, độ phủ đơn `75.64%`, max `30.14%` (`n=73`).
- Ngưỡng `>= 100` đơn: `210` seller, độ phủ đơn `60.26%`, max `19.02%` (`n=389`).

## 3. Lưu ý nghiệp vụ & chuyển giao TASK 04
- Không quy kết trách nhiệm giao trễ cho seller cụ thể chỉ từ `Rate` thô, vì mỗi bảng seller đính kèm `CI_Low`, `CI_High`, `Low_Sample_Flag`, `Median_Processing_Hours` và `Median_Distance_Km`.
- Ở TASK 04, mọi đặc trưng lịch sử của seller phải được tính bằng expanding/rolling window chỉ nhìn quá khứ để ngăn chặn triệt để data leakage.
