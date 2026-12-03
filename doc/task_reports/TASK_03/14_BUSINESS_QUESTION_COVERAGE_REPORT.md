# 14 — BUSINESS QUESTION COVERAGE REPORT (TASK 03.17 / W09)

Toàn bộ `28` câu hỏi nghiệp vụ `Q01–Q28` đã được rà soát, đối chiếu chuẩn xác với nội dung bản đặc tả gốc tại [business_question_analysis_v3.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/business_question_analysis_v3.csv) (giải quyết dứt điểm `W09`).

## 1. Tổng hợp trạng thái theo nhóm câu hỏi
- **`Q01–Q20` (Giai đoạn EDA & Business Analytics):**
  - **`19` câu `ANSWERED`:** `Q01, Q02, Q04, Q05, Q06, Q07, Q08, Q09, Q10, Q11, Q12, Q13, Q14, Q15, Q16, Q17, Q18, Q19, Q20` — đều có bảng định lượng, biểu đồ, cỡ mẫu, và kiểm định đi kèm.
  - **`1` câu `PARTIALLY_ANSWERED`:** `Q03` (*"Tại sao tỷ lệ giao trễ của một tháng tăng hoặc giảm?"*) — đã giải thích định lượng đầy đủ trong phạm vi đóng góp nội bộ bằng Kitagawa Decomposition (`Rate Effect` vs `Composition Effect`), nhưng ghi rõ giới hạn không có biến ngoại sinh (thời tiết, đình công hãng vận tải) nên không suy diễn nhân quả bên ngoài dataset.
- **`Q21` (Nhóm CSKH ưu tiên):** Trạng thái **`PARTIALLY_ANSWERED`** — phân tích lịch sử chỉ ra các nhóm nên ưu tiên (`trễ >=4 ngày`, `trễ nhẹ 1-3 ngày`, `multi-seller`, tuyến rủi ro cao), đồng thời phân tách rõ phần **cảnh báo đơn hàng tương lai** thuộc phạm vi mô hình học máy tại `TASK 05–08` & `TASK 11`.
- **`Q22–Q28` (Nhóm mô hình ML, SHAP, Threshold & What-if):** Giữ nguyên trạng thái **`PENDING_MODEL`** (`7/7` câu), tuyệt đối không huấn luyện mô hình hay bịa đặt kết quả trước `TASK 05–09`.
