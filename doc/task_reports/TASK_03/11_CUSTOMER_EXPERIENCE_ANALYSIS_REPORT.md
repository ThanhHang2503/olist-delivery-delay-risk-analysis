# 11 — CUSTOMER EXPERIENCE & PROXY RISK ANALYSIS REPORT (TASK 03.12)

## 1. Phân bố Review Score (`review_distribution.csv`)
Trên `POP_HAS_REVIEW` (`n = 98,673` đơn có review):
- Có `14,495` đơn (`14.69%`, Wilson 95% CI `[14.47%, 14.91%]`) rơi vào nhóm đánh giá thấp `review_score <= 2` (target proxy dương). Điểm trung bình toàn sàn đạt `4.086`.
- `768` đơn (`0.77%`) thiếu review hoàn toàn được tách riêng tại `missing review` — không gán thành lớp tích cực hay tiêu cực.

## 2. Độ trễ giao hàng vs Đánh giá thấp (`delay_vs_review.csv` & FIG-14)
Trên `POP_DELIVERY_REVIEW` (`n = 95,801`):
- **Giao sớm (`< 0` ngày, `n = 88,140`):** `9.21%` đánh giá thấp (`8,120` đơn).
- **Giao đúng ngày (`0` ngày, `n = 1,280`):** `12.42%` đánh giá thấp (`159` đơn).
- **Không trễ gộp (`is_late == 0`, `n = 89,420`):** `9.26%` đánh giá thấp (`8,279` đơn).
- **Giao trễ (`is_late == 1`, `n = 6,381`):** `62.40%` đánh giá thấp (`3,982` đơn) → **chênh `+53.15 pp`, Risk Ratio `6.74x`**.

## 3. Đường cong leo thang theo mức độ trễ (`delay_severity_vs_low_review.csv` & FIG-15)
Phân tích `7` bậc mức độ trễ cho thấy đường cong tăng rất dốc:
1. `Sớm (> 7 ngày)` (`n = 70,906`): `8.96%` (Mean score `4.32`).
2. `Sớm (1–7 ngày)` (`n = 17,234`): `10.25%` (Mean score `4.20`).
3. `Đúng ngày (0 ngày)` (`n = 1,280`): `12.42%` (Mean score `4.03`).
4. `Trễ nhẹ (1–3 ngày)` (`n = 1,852`): **`32.13%`** (CI `[30.04%, 34.29%]`, Mean score `3.29`).
5. `Trễ vừa (4–7 ngày)` (`n = 1,748`): **`67.62%`** (CI `[65.39%, 69.77%]`, Mean score `2.10`).
6. `Trễ nặng (8–14 ngày)` (`n = 1,446`): **`80.15%`** (CI `[78.02%, 82.13%]`, Mean score `1.67`).
7. `Trễ nghiêm trọng (> 14 ngày)` (`n = 1,335`): **`78.35%`** (CI `[76.06%, 80.48%]`, Mean score `1.72`).

## 4. Nhóm trải nghiệm tiêu cực ngoài yếu tố trễ (`customer_experience_segments.csv` & FIG-16)
- Trong nhóm giao **không trễ (`is_late == 0`)**, vẫn có `8,279` đơn (`9.26%`) đánh giá thấp `<= 2` sao (chiếm phần lớn lượng bất mãn tuyệt đối vì khối lượng đơn đúng hạn rất lớn).
- Phân khúc có tỷ lệ đánh giá thấp cao nổi bật gồm: đơn không có item/hủy/chưa giao (`76.86%–92.88%`), đơn **multi-seller** (`47.31%` trên `1,264` đơn vs `14.27%` ở single-seller), đơn nhiều sản phẩm (`2–3` items và `>= 4` items dù không trễ vẫn có `23.71%–32.19%` review thấp), và đơn giá trị `> 500 BRL` (`19.62%` vs `12.32%` ở `<= 50 BRL`).
- **Tuyên bố phạm vi:** Mọi kết quả chỉ phản ánh tín hiệu `review_score <= 2` đại diện cho sự không hài lòng, không phải tỷ lệ hoàn trả/trả hàng vật lý thực tế.
