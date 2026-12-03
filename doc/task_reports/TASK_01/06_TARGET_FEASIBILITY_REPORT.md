# 06 — BÁO CÁO TÍNH KHẢ THI CỦA TARGET ĐẠI DIỆN (TASK 01.7)

Chi tiết số liệu xem tại [review_score_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/review_score_profile.csv), [review_multiplicity.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/review_multiplicity.csv), [target_feasibility.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_audit/target_feasibility.csv) và hình [order_status_and_review_audit.png](file:///D:/olist-delivery-delay-risk-analysis/artifacts/figures/data_audit/order_status_and_review_audit.png).

## 1. Phân bố `review_score` (cấp bản ghi review)
- Tổng số bản ghi review: **`99,224`**, `0` giá trị thiếu, `0` giá trị ngoài miền `[1..5]`.
- Phân bố chi tiết:
  - `1 sao`: `11,424` (`11.51%`) — Lớp dương (`<= 2`)
  - `2 sao`: `3,151` (`3.18%`) — Lớp dương (`<= 2`)
  - `3 sao`: `8,179` (`8.24%`) — Lớp âm (`> 2`)
  - `4 sao`: `19,142` (`19.29%`) — Lớp âm (`> 2`)
  - `5 sao`: `57,328` (`57.78%`) — Lớp âm (`> 2`)
- **Tổng hợp thô cấp bản ghi:** `14,575` bản ghi `review_score <= 2` (**`14.69%`**) và `84,649` bản ghi `review_score > 2` (`85.31%`). Đây chỉ là thống kê cấp bản ghi, chưa phải tỷ lệ target cuối cùng cấp `order_id`.

## 2. Phân tích cấp `order_id` và trường hợp đa đánh giá
- Tổng đơn hàng trong `orders`: **`99,441`**.
- Đơn có ít nhất 1 review: **`98,673`** (`99.23%`).
- Đơn **không có review**: **`768`** (`0.77%`, trong đó có `646` đơn `delivered` và `20` đơn `canceled`).
- Đơn có đúng 1 review: **`98,126`**.
- **Đơn có nhiều hơn 1 review:** **`547` đơn** (chiếm `1,098` dòng):
  - `345` đơn có cùng `review_score` giữa các lần đánh giá.
  - `202` đơn có `review_score` khác nhau giữa các bản ghi.
  - **`96` đơn có xung đột trực tiếp đến nhãn nhị phân (`<= 2` và `> 2` cùng xuất hiện)**.

## 3. Mức độ mất cân bằng sơ bộ cấp `order_id` (tùy quy tắc chọn)
- Nếu giữ bản ghi đánh giá mới nhất theo thời gian (`keep='last'`): `14,495 / 98,673` lớp dương (**`14.69%`**).
- Nếu giữ bản ghi đánh giá đầu tiên (`keep='first'`): `14,475 / 98,673` lớp dương (**`14.67%`**).
- **Nhận xét:** Mức độ mất cân bằng khoảng **~14.7% lớp dương vs ~85.3% lớp âm** (tỷ lệ ~1 : 5.8). Điều này hoàn toàn phù hợp với việc ưu tiên chỉ số `PR-AUC`, `Recall` và `F1-score` của lớp dương thay vì chỉ nhìn `Accuracy`.

## 4. Rủi ro thiên lệch và giới hạn nhãn đại diện
- **Không đồng nhất với hoàn trả thực tế:** Target `review_score <= 2` là **tín hiệu trải nghiệm tiêu cực**, không phải nhãn hoàn trả hay hoàn tiền thực tế (`claim_actual_return = false`).
- **Thiên lệch chọn mẫu:** `768` đơn không có review không thể gắn nhãn supervised mà phải tách phân tích riêng; `625` đơn `canceled` (trong đó `605` có review) có cơ chế phát sinh khác với đơn giao trễ thông thường nên cần tách phân tích riêng theo đặc tả V1.2.
- **Đề xuất cho TASK 02 (cần người dùng duyệt):** Khi một `order_id` có nhiều review, đề xuất giữ bản ghi đánh giá mới nhất (`review_creation_date`, `review_answer_timestamp`) kèm cờ `has_multi_review=1` và `has_review_conflict=1` để đánh giá độ nhạy (loại/kiểm tra riêng 96 đơn xung đột nhị phân ở bước phân tích độ nhạy). Không tự lấy trung bình `review_score`.
