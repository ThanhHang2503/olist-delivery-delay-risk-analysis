# 09 — PRODUCT & CATEGORY ANALYSIS REPORT (TASK 03.10 & W12)

## 1. Phân biệt danh mục đại diện vs danh mục tham gia (W12)
- **`primary_category_analysis.csv` (`74` danh mục):** mỗi `order_id` gắn với duy nhất 1 danh mục đại diện → tổng mẫu số cộng dồn khớp tuyệt đối `96,447` đơn KPI (không đếm trùng).
- **`category_participation_analysis.csv` (`74` danh mục):** sử dụng `order_category_bridge.parquet` → phản ánh đầy đủ sự tham gia ở đơn đa danh mục, kèm cảnh báo `Warning` tổng `Participating_Orders` lớn hơn số đơn duy nhất (`97,231` dòng KPI tham gia vs `96,447` đơn duy nhất).

## 2. Ngành hàng có tỷ lệ trễ cao (`primary_category_analysis.csv` & FIG-11)
Trong các danh mục đủ mẫu (`n >= 30` đơn KPI):
- `furniture_mattress_and_upholstery`: `13.51%` (`5/37` — sát ngưỡng cảnh báo mẫu nhỏ).
- `audio`: `11.92%` (`41/344`), `Low_Review_Rate = 21.57%`.
- `home_confort`: `9.51%` (`35/368`), `Low_Review_Rate = 18.50%`.
- `fashion_underwear_beach`: `9.40%` (`11/117`).
- `books_technical`: `8.27%` (`21/254`).
- `baby`: `8.11%` (`224/2,761`), `Low_Review_Rate = 15.54%`.
- `office_furniture`: `8.08%` (`101/1,250`), `Low_Review_Rate = 22.62%`.
Xem thêm bảng đóng góp tích lũy tại [category_pareto_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/category_pareto_analysis.csv) (không áp đặt kết luận Pareto 80/20 khi phân bố số lượng trải trên nhiều ngành hàng).

## 3. Thuộc tính vật lý & độ phủ 100% (W12)
Bảng [product_characteristic_analysis.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/eda/product_characteristic_analysis.csv) và biểu đồ [weight_volume_vs_delay.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/eda/product/weight_volume_vs_delay.png):
- Độ bao phủ `has_complete_weight` và `has_complete_volume` trong tập KPI đạt `96,431 / 96,447` (`99.98%`).
- Trên tập `100% weight coverage`: tỷ lệ trễ tăng từ `6.53%` (`<= 500 g`, `Mean_Freight = 16.14 BRL`) và `6.61%` (`500 g – 2 kg`) lên `6.97%` (`2–5 kg`), `7.06%` (`5–10 kg`) và `8.87%` (`> 10 kg`, `Mean_Freight = 64.50 BRL`, `Low_Review_Rate = 20.70%`).
