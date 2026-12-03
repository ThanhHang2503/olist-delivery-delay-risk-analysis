# 08 — BÁO CÁO KHẢ NĂNG TRẢ LỜI CÂU HỎI NGHIỆP VỤ (TASK 01.9)

Ma trận đánh giá chi tiết gồm **19 câu hỏi trọng tâm** được lưu tại [business_question_feasibility.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/business_question_feasibility.csv).

## 1. Tổng hợp mức độ khả thi theo 5 nhóm câu hỏi

| Nhóm câu hỏi | Số câu hỏi | `FEASIBLE` | `CONDITIONALLY_FEASIBLE` | `NOT_FEASIBLE` |
|---|---:|---:|---:|---:|
| Thời gian (`BQ-T1`..`BQ-T5`) | 5 | 3 | 2 | 0 |
| Địa lý (`BQ-G1`..`BQ-G4`) | 4 | 2 | 2 | 0 |
| Sản phẩm & Người bán (`BQ-P1`..`BQ-P4`) | 4 | 1 | 3 | 0 |
| Trải nghiệm khách hàng (`BQ-C1`..`BQ-C3`) | 3 | 2 | 1 | 0 |
| Mô hình & Ứng dụng (`BQ-M1`..`BQ-M3`) | 3 | 2 | 1 | 0 |
| **Tổng cộng** | **19** | **10** | **9** | **0** |

## 2. Những điểm cần lưu ý về giới hạn của dataset
1. **Phân biệt tương quan/đóng góp thống kê với quan hệ nhân quả (`BQ-T2`):** Dataset Olist không có dữ liệu ngoại sinh (thời tiết, đình công vận tải, năng lực từng hãng giao nhận, chương trình khuyến mãi). Do đó, Dashboard ở `TASK 03` & `TASK 10` có thể phân rã biến động theo tháng, bang, ngành hàng và thời gian xử lý/vận chuyển, nhưng **không được suy diễn nguyên nhân nhân quả tuyệt đối** khi thiếu bằng chứng.
2. **Khoảng cách địa lý (`BQ-G3`):** Khoảng cách tính từ tọa độ đại diện mỗi ZIP prefix chỉ là khoảng cách Haversine ước lượng, **không phải** quãng đường vận chuyển thực tế; `278` dòng khách hàng và `7` dòng người bán không khớp ZIP trong `geolocation`.
3. **Đơn đa người bán / đa danh mục (`BQ-G2`, `BQ-P1`, `BQ-P2`):** Có `1,278` đơn nhiều người bán và `727` đơn nhiều danh mục sản phẩm — đòi hỏi quy tắc tổng hợp minh bạch tại `TASK 02`.
4. **Hiệu suất người bán (`BQ-P4`):** Nhiều người bán có rất ít đơn hàng, dễ gây nhiễu tỷ lệ; cần áp dụng ngưỡng mẫu tối thiểu khi xếp hạng và dùng thống kê quá khứ chống rò rỉ thời gian ở `TASK 04`.
5. **Khả năng phục vụ Dashboard Streamlit 4 trang (`TASK 11`):** Dữ liệu thực tế đáp ứng đầy đủ cả 7 tab phân tích của Trang 03 (Dynamic Filters, Drill-down, Period-over-Period, Contribution, Segment Analysis) và luồng suy luận đơn lẻ/hàng loạt của Trang 04 với điều kiện chuẩn hóa schema đầu vào tại điểm cắt dự báo `TASK 04`.
