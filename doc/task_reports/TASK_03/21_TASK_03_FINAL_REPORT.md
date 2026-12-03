# 21 — BÁO CÁO TỔNG HỢP HOÀN THÀNH TASK 03 (EXPLORATORY DATA ANALYSIS & BUSINESS ANALYTICS)

- **Đề tài:** PHÂN TÍCH ẢNH HƯỞNG CỦA ĐỘ TRỄ GIAO HÀNG ĐẾN RỦI RO HOÀN TRẢ ĐƠN HÀNG TRONG THƯƠNG MẠI ĐIỆN TỬ (*Delivery Delay & Return Risk Analysis*).
- **Sinh viên:** Bùi Thị Thanh Hằng (`3123410100`, `DCT1232`).
- **Trạng thái đề xuất TASK 03:** **`PASS`** — chờ người dùng kiểm tra và phê duyệt (`WAITING_FOR_USER_APPROVAL`). Không tự động chuyển sang TASK 04.

## 1. Mục tiêu và công việc đã thực hiện
Hoàn thiện toàn bộ hệ thống phân tích EDA, thống kê suy luận, phân tích nghiệp vụ thương mại điện tử, giải thích biến động theo tháng (Kitagawa Contribution Analysis), phân tích thiên lệch/độ nhạy, chuẩn hóa `Population Registry` (`15`) & `KPI Registry` (`30`), ánh xạ chuẩn `Q01–Q28` (`W09`), và đóng gói logic phân tích độc lập phục vụ Streamlit 4 trang (`TASK 11`) cùng danh sách `Feature Candidate` chống leakage chuyển sang `TASK 04`.

## 2. Kết quả cốt lõi đã kiểm chứng từ dữ liệu thật
1. **Dữ liệu đầu vào bất biến:** `clean_orders.parquet` (`99,441 × 126`, SHA-256 khớp TASK 02), `raw_data` (`9/9`) và `interim` (`12/12`) nguyên vẹn 100%.
2. **KPI nền tảng (`POP_DELIVERY_KPI`, `n = 96,447`):** `6,534` đơn giao trễ (`6.7747%`, 95% CI `[6.62%, 6.94%]`), Median ngày trễ trên đơn trễ `7.0` ngày (Mean `10.62`, P95 `31.0`). Trên `POP_HAS_REVIEW` (`98,673`), có `14,495` đơn `review_score <= 2` (`14.69%`), tách biệt `768` đơn thiếu review và `625` đơn `canceled`.
3. **Liên hệ Độ trễ ↔ Trải nghiệm tiêu cực (`H01–H03`):**
   - `is_late == 1` có tỷ lệ review thấp **`62.40%`** vs **`9.26%`** ở `is_late == 0` (`RD = +53.15 pp`, `RR = 6.74x`, `OR = 16.27`, `Chi2 = 15,073.2`, Holm `p < 1e-16`, `Cramér's V = 0.3967`). Không xuất hiện Simpson's Paradox trên bất kỳ tầng nào (`27/27` strata đồng nhất).
   - Đường cong leo thang (`7` bậc): `8.96%` (sớm `>7d`) → `12.42%` (`0d`) → `32.13%` (`1–3d`) → `67.62%` (`4–7d`) → `80.15%` (`8–14d`) → `78.35%` (`>14d`).
4. **Xu hướng thời gian & Phân rã Kitagawa (`Q01–Q06`, `Q10`):**
   - Đỉnh cao nhất giai đoạn ổn định (`2017-01..2018-08`): **`2018-03` (`18.96%`, `1,328/7,003`)**; thấp nhất: **`2018-06` (`1.16%`, `71/6,096`)**; Black Friday **`2017-11`** đạt đỉnh sản lượng (`7,544` đơn, `12.40%` trễ, processing median vọt lên `75.9h`).
   - Phân rã Kitagawa chứng minh biến động ở `2018-02` (`+8.43 pp`), `2018-03` (`+4.84 pp`) và `2018-04` (`-14.46 pp`) chủ yếu do **`Within-group Rate Effect`** (tỷ lệ trễ nội nhóm tại `RJ, SP, MG...` cùng biến động mạnh) chứ không phải dịch chuyển cơ cấu bang (`Composition Effect`).
5. **Địa lý, Sản phẩm, Người bán (`Q07–Q16`):**
   - `Inter-state` (`8.06%`) cao gấp `1.79x` `Intra-state` (`4.52%`); `Non-SP` (`8.42%`) cao hơn `SP` (`4.50%`) `+3.93 pp`. Kết quả giữ vững khi loại `215` ZIP phân tán cao (`W10`).
   - Thời gian vận chuyển (`transit_time_hours`: `628.8h` vs `166.7h`) là điểm nghẽn lớn nhất và là biến hậu kiểm bị cấm dùng khi dự báo sớm.
   - `Seller` cần kiểm soát cỡ mẫu `W11` (`627` seller `>=30` đơn phủ `83.47%` đơn hàng); `multi-seller` ít trễ hơn (`1.04%` vs `6.85%`) nhưng có tỷ lệ review thấp cao (`47.31%`).
6. **Thiên lệch & Độ nhạy (`W14`):** `768` đơn thiếu review có tỷ lệ trễ `23.68%`; `96` đơn xung đột review nhị phân chỉ tạo biên độ tối đa `0.10 pp`.

## 3. Kiểm thử, Tái lập & Phạm vi
- **Kiểm thử:** `55 passed in 24.43s` (`pytest -v tests`), bao gồm cả TASK 00, 01, 02 và `17` hàm test trong `test_task03_eda.py` phủ `12` nhóm A–L.
- **Tái lập:** Chạy lại toàn bộ pipeline 2 lần (`220.93s` và `191.52s`), `55 / 55` tệp CSV đạt SHA-256 giống hệt `100%`.
- **Phạm vi tuân thủ nghiêm ngặt:** Không tạo dữ liệu huấn luyện, không chia Train/Val/Test, không huấn luyện mô hình, không xây UI Streamlit, không commit/push Git.

## 4. Quyết định cần người dùng phê duyệt trước TASK 04
1. **Phê duyệt nghiệm thu TASK 03** và bộ đặc tả `V1.4` (`DEC-012`, `DEC-013`, `W09–W14`).
2. **Phê duyệt `DEC-015`..`DEC-017`** trong `DECISION_LOG.md` (ngưỡng mặc định `min_sample = 30` + nhạy `30/50/100`, khoảng phân nhóm độ trễ/khoảng cách, chuẩn kiểm định `alpha = 0.05` + Holm-Bonferroni).
3. **Chọn/duyệt phương án Prediction Cutoff, Target Leakage Rules và ít nhất 1 Thí nghiệm sinh viên tự thiết kế** (`EXP-PROP-01..03` trong Báo cáo `16`) trước khi khởi chạy `TASK 04`.
