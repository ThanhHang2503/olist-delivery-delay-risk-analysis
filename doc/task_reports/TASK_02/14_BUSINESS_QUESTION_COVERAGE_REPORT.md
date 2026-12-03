# 14 — BÁO CÁO BAO PHỦ 28 CÂU HỎI NGHIỆP VỤ (TASK 02.17 & W05)

Minh chứng chi tiết tại [business_question_coverage_v2.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/business_question_coverage_v2.csv).

## 1. Kết quả đối chiếu 19 câu hỏi TASK 01 với 28 câu hỏi đặc tả (`Q01–Q28`)

| Nhóm câu hỏi | Mã câu hỏi | Số lượng | Ánh xạ BQ cũ | Bổ sung mới (W05) |
|---|---|---:|---:|---:|
| Thời gian | `Q01–Q06` | 6 | 5 (`BQ-T1..T5`) | 1 (`Q06`) |
| Địa lý | `Q07–Q11` | 5 | 4 (`BQ-G1..G4`) | 1 (`Q11`) |
| Sản phẩm & Vận chuyển | `Q12–Q16` | 5 | 4 (`BQ-P1..P4`) | 1 (`Q16`) |
| Khách hàng & Rủi ro | `Q17–Q21` | 5 | 3 (`BQ-C1..C3`) | 2 (`Q19`, `Q20`) |
| Mô hình & Ứng dụng | `Q22–Q28` | 7 | 3 (`BQ-M1..M3`) | 4 (`Q23`, `Q24`, `Q26`, `Q27`) |
| **Tổng cộng** | **`Q01–Q28`** | **28** | **19** | **9** |

## 2. Trạng thái khả thi và giới hạn khoa học
- Phân bổ trạng thái trên 28 câu hỏi: **`14 FEASIBLE`**, **`14 CONDITIONALLY_FEASIBLE`**, **`0 NOT_FEASIBLE`**.
- Về tích hợp dữ liệu: **22 câu hỏi** đã sẵn sàng dữ liệu ở `data/interim/` (`clean_orders` + bảng chi tiết/bridge); **6 câu hỏi** (`Q21`, `Q23`, `Q24`, `Q25`, `Q27`, `Q28`) phụ thuộc kết quả mô hình từ `TASK 04–11` (`PENDING_MODEL`).
- **Cam kết chống suy diễn nhân quả:** Câu hỏi về nguyên nhân biến động (`Q02`) chỉ được trả lời bằng phân rã đóng góp và yếu tố liên quan trong dữ liệu Olist, tuyệt đối không tự suy diễn Black Friday, thời tiết, đình công hay khuyến mãi khi không có dữ liệu xác nhận.
