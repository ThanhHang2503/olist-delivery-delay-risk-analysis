# 01 — BÁO CÁO HOÀN THIỆN & ĐÍNH CHÍNH CHUYỂN TIẾP TỪ TASK 04 (`W22–W30`)

Xem sổ đăng ký đầy đủ tại [task04_correction_register.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/task04_correction_register.csv) và mã nguồn tại [task04_corrections.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/task04_corrections.py).

## 1. `W22` — Chuẩn hóa 3 nhóm cấu trúc người bán (`Single-seller`, `Multi-seller`, `No-item/Unknown-seller`)

- **Nguyên nhân chênh lệch cũ:** Trong TASK 03/04, bộ lọc `~is_multi_seller` trên `POP_HAS_REVIEW` (`98,673`) vô tình gộp `756` đơn không có item (`has_items=False`, trong đó `601/756 = 79.50%` có review `<=2`) vào nhóm `Single-seller`, kéo tỷ lệ đánh giá thấp tăng từ `13.76%` lên `14.27%`.
- **Xử lý thực tế (tính lại từ `clean_orders.parquet`, giữ nguyên raw & interim):** Xem [seller_population_correction.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/seller_population_correction.csv):
  - `POP_HAS_REVIEW` (`98,673`): `Single-seller (1)` = `96,653` đơn (`13,296` review `<=2` = **`13.7564%`**, 95% Wilson CI `[13.54%, 13.98%]`); `Multi-seller (>=2)` = `1,264` (`598` = **`47.3101%`**); `No-item/Unknown-seller` = `756` (`601` = **`79.4974%`**).
  - `POP_MODEL_ELIGIBLE_T1` (`94,472`): `Single-seller (1)` = `93,244` (`98.70%`, `11,562` positive = **`12.3997%`**); `Multi-seller (>=2)` = `1,228` (`1.30%`, `578` positive = **`47.0684%`**); `No-item/Unknown-seller` = `0`.
- **Artifact cập nhật:** Thêm `POP_SINGLE_SELLER`, `POP_MULTI_SELLER`, `POP_NO_ITEM_UNKNOWN_SELLER` vào [population_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/population_registry.csv); tách `Seller_Structure_Group` tại [customer_experience.py](file:///D:/olist-delivery-delay-risk-analysis/src/business_analysis/customer_experience.py); đính chính `INS-09` trong [business_insight_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/business_insight_registry.csv) và lưu vết tại [insight_revision_history.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/insight_revision_history.md) (báo cáo lịch sử TASK 03/04 giữ nguyên).

## 2. `W25` — Rà soát giả định Snapshot (`44` cột `ALLOWED_WITH_CONDITIONS`)

Xem bảng chi tiết 44 cột tại [snapshot_feature_assumption_audit.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/snapshot_feature_assumption_audit.csv), phân thành `5` nhóm nhạy cảm chuẩn bị cho TASK 09 (`Payment Features`, `Product Snapshot Features`, `Basket Composition & Value`, `Seller & Geo Association`, `Estimated Delivery Commitment`). Toàn bộ `44` cột có trạng thái tái tạo `REPRODUCIBLE_VIA_STRUCTURED_PAYLOAD (W27)`.

## 3. Tóm tắt `W23–W24`, `W26–W30`

- **`W23` & `W24`:** Triển khai trực tiếp Label Availability Purging & chia tập theo timestamp group `T1` (`PASS`, xem Báo cáo `04`, `05`, `06`).
- **`W26`:** Mở rộng Truncation Test (3 mốc) & Perturbation Test (4 kịch bản + 7 edge cases) trên toàn bộ **`27` đặc trưng lịch sử** (`PASS`, Báo cáo `03`).
- **`W27`:** Kiểm chứng Training–Serving Parity qua payload nghiệp vụ (`11/11` mẫu Train thực tế khớp `93/93`, Báo cáo `08`).
- **`W28`:** Đo `psutil` Peak RSS & `tracemalloc` peak tách bạch (Báo cáo `20`).
- **`W29`:** Khóa giao thức `Rolling As-of History` (`DEC-024`, Báo cáo `07`).
- **`W30`:** Kiểm tra 100% manifest TASK 03 (`18/19/20`, `0` thiếu), TASK 04 (`22/23/24`, `0` thiếu) và đọc trạng thái Git read-only (`.git/HEAD = ref: refs/heads/main`, remote `https://github.com/ThanhHang2503/olist-delivery-delay-risk-analysis`, visibility `Public` theo V1.2/V1.6).
