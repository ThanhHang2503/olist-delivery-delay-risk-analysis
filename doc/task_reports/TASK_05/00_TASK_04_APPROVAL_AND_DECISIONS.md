# 00 — TIẾP NHẬN PHÊ DUYỆT TASK 04 & CÁC QUYẾT ĐỊNH KỸ THUẬT CHO TASK 05

- **Ngày thực hiện:** `2026-12-03`
- **Trạng thái phê duyệt từ người dùng:**
  - `TASK PRE-00`: `PASS — APPROVED`
  - `TASK 00`: `PASS — APPROVED`
  - `TASK 01`: `PASS — APPROVED`
  - `TASK 02`: `PASS — APPROVED`
  - `TASK 03`: `PASS — APPROVED`
  - `TASK 04`: `PASS — APPROVED`
  - `TASK 05`: `IN_PROGRESS` (`TASK 06–14`: `PENDING`)

## 1. Các quyết định `DEC-022..DEC-028` đã phê duyệt chính thức

1. **DEC-022 (Temporal Split):** Chuyển trục chia dữ liệu chính thức sang `prediction_timestamp = order_approved_at` (`T1`), tỷ lệ `70/15/15`, `shuffle=False`, kiểm soát timestamp trùng theo timestamp group (`W24`).
2. **DEC-023 (Label Availability Purging):** Áp dụng trực tiếp quy tắc `prediction_timestamp < Cutoff AND label_available_at < Cutoff` trên Outer Train/Validation, từng CV fold, tuning, threshold, A/B, ablation và mọi refit hợp lệ; không áp khoảng đệm cứng `30 ngày`.
3. **DEC-024 (Rolling As-of History):** Cập nhật lịch sử seller/route theo sự kiện thực sự khả dụng (`Available_At < prediction_timestamp`, `Source_Order_ID != Current_Order_ID`); không cập nhật model hoặc fitted preprocessing bằng Test.
4. **DEC-025 (Practical Improvement):** Metric chính `EXP-PROP-02` là `Average Precision` (`PR-AUC / AP`); mức cải thiện có ý nghĩa thực tế `ΔAP >= 0.005`; không ép Set B thắng Set A.
5. **DEC-026 (Thin History):** Phân khúc lịch sử `0` (cold-start), `1–4` (thin history) và `>=5` (sufficient history); không tự loại đơn cold-start khỏi quần thể.
6. **DEC-027 (Feature Set A/B):** Giữ `Feature Set A` (`66` đặc trưng) và `Feature Set B` (`93` đặc trưng: `+16 Seller + 11 Route`) cùng giả định snapshot có điều kiện (kiểm toán `W25`).
7. **DEC-028 (EXP-PROP-02):** `AP` chính; `Recall+`, `F1+`, `ROC-AUC`, `Brier` hỗ trợ; `Paired Bootstrap CI 95%` (`seed=42`, ưu tiên block/cluster), Ablation `A/B1/B2/B3` & so sánh công bằng.

## 2. Yêu cầu bổ sung `W22–W30` và Cập nhật đặc tả V1.6

- Đã ban hành [PROJECT_REQUIREMENTS_V1.6.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.6.md) (bảo toàn toàn bộ V1.1–V1.5 và báo cáo lịch sử TASK 00–04).
- Đã cập nhật [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md), [PROJECT_STATUS.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_STATUS.csv) và [project_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/project_config.yaml).
