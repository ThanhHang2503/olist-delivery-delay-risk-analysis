# 24 — BÁO CÁO TỔNG KẾT TASK 05 — EXPERIMENTAL SETUP, TEMPORAL SPLIT, PREPROCESSING PIPELINE & EXPERIMENT PROTOCOL LOCK

**Sinh viên thực hiện:** Bùi Thị Thanh Hằng (`3123410100` — Lớp `DCT1232`)  
**Đề tài:** PHÂN TÍCH ẢNH HƯỞNG CỦA ĐỘ TRỄ GIAO HÀNG ĐẾN RỦI RO HOÀN TRẢ ĐƠN HÀNG TRONG THƯƠNG MẠI ĐIỆN TỬ  
**Trạng thái đánh giá:** **`PASS`** (Chờ người dùng nghiệm thu — **`WAITING_FOR_USER_APPROVAL`**; `TASK 06–14`: `PENDING`)

---

## 1. Tóm tắt kết quả cốt lõi

1. **Tiếp nhận phê duyệt TASK 04 & Ban hành V1.6:** Ghi nhận `DEC-022..DEC-028` trong [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md) và ban hành [PROJECT_REQUIREMENTS_V1.6.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.6.md).
2. **Hoàn thiện `W22–W30` ([task04_correction_register.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/task04_correction_register.csv), `9/9 PASS`):**
   - `W22`: Tách riêng `Single-seller` (`96,653`, `13.7564%`), `Multi-seller` (`1,264`, `47.3101%`) và `No-item/Unknown-seller` (`756`, `79.4974%`) trên `POP_HAS_REVIEW`; cập nhật `population_registry.csv`, `customer_experience_segments.csv` và `INS-09`.
   - `W25`: Kiểm toán `44` cột `ALLOWED_WITH_CONDITIONS` chia làm 5 nhóm sensitivity cho TASK 09.
   - `W26`: Mở rộng Truncation (`3` mốc) & Future Perturbation (`4` kịch bản) + `7` edge cases trên **toàn bộ `27` đặc trưng lịch sử** (`Max_Abs_Diff = 0.0`, `0` missing/dtype mismatch).
   - `W27`: Xây dựng Shared Business Payload Engine (`src/inference/`) kiểm chứng `11/11` đơn đại diện từ `Nominal Train` khớp **`93/93` (`PARITY_PASS`)**.
   - `W28–W30`: Đo `psutil` Peak RSS (`1,002.70 MB` Run 2 / `1,029.86 MB` Run 1), khóa Rolling As-of History, kiểm tra 100% manifests TASK 03/04 (`0` thiếu) và đọc Git read-only (`.git/HEAD = ref: refs/heads/main`, remote Public).
3. **Temporal Split `T1` (`DEC-022 / W24`) & Label Availability Purging (`DEC-023 / W23`):**
   - Chia `94,472` đơn theo `prediction_timestamp = order_approved_at`: Nominal `Train = 66,130` (`70.00%`), `Validation = 14,171` (`15.00%`), `Test = 14,171` (`15.00%`); **`0` timestamp trùng bị chia đôi**, **`0` overlap**.
   - Purging ngoại biên: `Effective Train = 62,654` (`3,476` purged = `5.26%`; `13.5746%` pos); `Effective Validation = 11,560` (`2,611` purged = `18.42%`; `10.8997%` pos); `Refit Candidates Option B = 77,642` (`2,659` purged). Toàn bộ mẫu purge được bảo toàn nguyên vẹn trong `split_registry.parquet` và `purged_sample_registry.parquet`.
4. **Time-aware 5-Fold Expanding CV (`Nominal Train Only`):** `5/5` fold đạt `PASS` (`Train Eff = 21,244 → 53,214`; `Val Eff = 5,231..8,590`; không chứa Outer Val/Test; `label_available_at < Fold_Val_Start` / `< C_val`).
5. **Preprocessing Pipelines (`Effective Train Only` / `Fold Train Only`):** `LINEAR_PREPROCESSOR` (`StandardScaler(with_mean=False)` trên `42`/`63` cột số) vs `TREE_PREPROCESSOR` (`0` cột scaled), `OneHotEncoder(handle_unknown="ignore")` (`502` cột từ Train → Set A `563` cột / `40.57 MB` CSR, Set B `590` cột / `54.79 MB` CSR). Tất cả artifacts gắn `PREPROCESSOR_ONLY / NOT_A_TRAINED_CLASSIFIER`.
6. **Khóa giao thức đánh giá, Model/Threshold & `EXP-PROP-02` + Test Lock:**
   - Khóa `Average Precision` chính, 5 factory chưa fit (`Dummy`, `LogReg`, `DecisionTree`, `RandomForest`, `LightGBM`), search spaces & CPU resource budget (`n_jobs <= 4` không oversubscription), `EXP-PROP-02` (`ΔAP >= 0.005`, `Paired Bootstrap 2,000 replicates CI 95%`, `seed=42`, `A/B1/B2/B3`), và `TEST_LOCKED_FOR_MODEL_SELECTION`.
7. **Kiểm thử & Tái lập:** `pytest`: **`70/70` PASS** (`0` failed); `pip check` sạch; Tái lập hai lần: **`65/65` tệp xác định & `4/4` joblib khớp SHA-256 100%** + tham số logic khớp 100%.

## 2. Cảnh báo, Giới hạn & Blocker

- **Blocker kỹ thuật:** **Không có (`0` blockers).**
- **Cảnh báo minh bạch cần ghi nhận sang TASK 06–09:**
  1. `EDA Exposure`: TASK 03 từng khảo sát tổng hợp toàn giai đoạn `2016–2018`, nên Test không được tuyên bố chưa từng quan sát tổng hợp; từ TASK 05 Test được khóa hoàn toàn khỏi mọi quyết định mô hình.
  2. `Snapshot & Label Revision`: Chọn review mới nhất và thuộc tính sản phẩm/thanh toán từ snapshot cuối là giới hạn cấu trúc của Olist; nhãn Test chịu ảnh hưởng right-censoring ở cuối `08/2018`.
  3. `Purging Selection Bias`: `3,476` đơn bị purge khỏi Train có positive rate cao hơn (`21.17%` vs `13.57%`) và thời gian mở nhãn dài hơn (`18.25d` vs `13.90d` median).

## 3. Các quyết định đề xuất người dùng phê duyệt trước TASK 06

1. Phê duyệt kết quả **TASK 05** và chuyển sang **TASK 06 (Dummy Classifier Baseline)**.
2. Xác nhận phương án **Final Refit** dự kiến cho TASK 08: giữ **Phương án A** (dùng mô hình `Effective Train` + ngưỡng chọn trên `Effective Validation`, không dịch chuyển hiệu chuẩn) hay **Phương án B** (`Refit 77,642` đơn kèm OOF calibration).
3. Chốt các quy tắc ngưỡng bổ sung (ví dụ mức `Recall+` tối thiểu mong muốn nếu sử dụng tiêu chí `Min_Recall_Constraint`) trước khi lựa chọn threshold ở TASK 08.
