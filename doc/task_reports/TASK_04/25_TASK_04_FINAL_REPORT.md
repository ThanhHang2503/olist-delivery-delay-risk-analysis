# 25 — BÁO CÁO TỔNG KẾT TASK 04 — FEATURE ENGINEERING, TARGET CONSTRUCTION & POINT-IN-TIME VALIDATION

**Sinh viên thực hiện:** Bùi Thị Thanh Hằng (`3123410100` — Lớp `DCT1232`)  
**Đề tài:** PHÂN TÍCH ẢNH HƯỞNG CỦA ĐỘ TRỄ GIAO HÀNG ĐẾN RỦI RO HOÀN TRẢ ĐƠN HÀNG TRONG THƯƠNG MẠI ĐIỆN TỬ  
**Trạng thái:** `COMPLETED — WAITING FOR USER APPROVAL` (`TASK 05–14`: `PENDING`)

---

## 1. Tóm tắt kết quả cốt lõi đạt được

1. **Hoàn thiện phê duyệt & đính chính TASK 03 (`W15–W19`):**
   - Ban hành đặc tả [PROJECT_REQUIREMENTS_V1.5.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.5.md) và cập nhật `DEC-015..021` trong [DECISION_LOG.md](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/DECISION_LOG.md).
   - Bảo toàn nguyên vẹn báo cáo lịch sử TASK 03; bổ sung giải thích định lượng `2018-06` (`1.1647%`, `Rate Effect = -5.47 pp` vs `2018-05`, [june_2018_lowest_late_case_study.md](file:///D:/olist-delivery-delay-risk-analysis/artifacts/business_insights/june_2018_lowest_late_case_study.md)), loại bỏ diễn giải nhân quả (`W17`), đối soát chênh lệch mẫu số `756` đơn itemless giữa Báo cáo 04 (`13.76%`) và Báo cáo 11 (`14.27%`) (`W18`), và chuẩn hóa [hypothesis_registry.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/hypothesis_registry.csv) gồm `13` `Test_ID` riêng biệt `T01–T13` (`W19`).
2. **Xác lập Prediction Cutoff `T1`, Target & Quần thể mô hình (`94,472` đơn):**
   - Thời điểm dự đoán chính thức: `T1 = order_approved_at`.
   - Biến mục tiêu đại diện: `target_low_review` (`1` nếu `review_score <= 2`, `0` nếu `>= 3`; `selected_review_answer_timestamp` làm `label_available_at`; giữ `86` đơn xung đột review hợp lệ kèm cờ, đạt `48` positive = `55.81%`).
   - Phễu loại trừ 8 bước chuẩn mực từ `99,441 → 94,472` đơn (`95.0031%` giữ lại; `12,140` positive = `12.8504%`, Wilson 95% CI `[12.64%, 13.07%]`).
   - Thời gian mở nhãn (`T1 → label_available_at`): Trung bình `15.08 ngày`, trung vị `12.90 ngày`, `94.63%` hoàn tất phản hồi trong `30 ngày`, ghi nhận `6,542` đơn ở vùng `< 90 ngày` trước mốc cuối dataset (`0` đơn `< 60 ngày`).
3. **Kiểm toán 126 cột (`W20`) & Xây dựng Feature Set A (`66`) và Feature Set B (`93`):**
   - Toàn bộ `126` cột của `clean_orders.parquet` được phân loại rõ tại [feature_availability_registry_v2.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/feature_availability_registry_v2.csv) (`5 ALLOWED_AT_T1`, `44 ALLOWED_WITH_CONDITIONS`, `26 EXCLUDED_POST_EVENT`, `21 BUSINESS_ANALYSIS_ONLY`, `11 EXCLUDED_TARGET_LEAKAGE`, `7 REQUIRES_VERIFICATION`, `7 EXCLUDED_IDENTIFIER`, `5 EXCLUDED_REDUNDANT`).
   - **`Feature Set A` (`66` đặc trưng cơ sở tại `T1`):** [feature_set_a.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_a.parquet) (`94,472 × 67`).
   - **`Feature Set B` (`93` đặc trưng = `66` Set A + `16` Seller PIT + `11` Route PIT):** [feature_set_b.parquet](file:///D:/olist-delivery-delay-risk-analysis/data/processed/feature_set_b.parquet) (`94,472 × 94`).
   - Tỷ lệ cold-start được bảo toàn tự nhiên không xóa mẫu: Seller `5,008 / 94,472` (`5.3010%`); Route `726 / 94,472` (`0.7685%`).
4. **Kiểm chứng Point-in-Time, Temporal & Target Leakage (`W21`):**
   - `0` vi phạm Point-in-Time trên toàn bộ `94,472` đơn (`Available_At < T1` nghiêm ngặt và tự loại trừ `Source_Order_ID != Current_Order_ID`); `5/5` mẫu khớp thủ công.
   - **Truncation Test (`3` mốc `2017-09-01`, `2018-02-01`, `2018-05-01`):** `Max_Abs_Diff = 0.0` (`PASS`).
   - **Future Perturbation Test (`48,677` dòng tương lai bị đột biến tại `2018-02-01`):** `Max_Abs_Diff = 0.0` trên toàn bộ `50,144` đơn trước cutoff (`PASS`).
   - **Sẵn sàng chia tập thời gian & `EXP-PROP-02`:** Đối soát rõ chênh lệch `T0` vs `T1` (`15,809` đơn trễ duyệt `>24h`; `96` đơn chồng lấn `T1` nếu xếp theo `T0` so với `0` đơn nếu xếp theo `T1`), ban hành hợp đồng suy diễn Streamlit tại [inference_feature_contract.yaml](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/inference_feature_contract.yaml) và giao thức thí nghiệm tại [EXP_02_HISTORICAL_FEATURES_PROTOCOL.md](file:///D:/olist-delivery-delay-risk-analysis/doc/experiments/EXP_02_HISTORICAL_FEATURES_PROTOCOL.md).
5. **Kiểm thử tự động & Tái lập hai lần:**
   - Bộ kiểm thử hợp nhất `tests/`: **`63/63` tests PASS** (gồm `8` nhóm kiểm thử mới của TASK 04).
   - Chạy tái lập hai lần (`Run 1 = 68.414s`, `Run 2 = 69.017s`): **`47/47`** tệp đầu ra trùng khớp SHA-256 (`diff_files = []`), `raw_ok = true`, `interim_ok = true`.

## 2. Xác nhận ranh giới phạm vi trước khi chuyển TASK 05

- Không có mô hình nào được huấn luyện, tuning hay đánh giá tại TASK 04 (`models/`, `artifacts/metrics/`, `artifacts/predictions/`, `artifacts/tuning/`, `app/` hoàn toàn trống).
- Chưa chia tệp `train/validation/test` và chưa fit `Imputer/Scaler/Encoder` (trạng thái dữ liệu: `UNFITTED_RAW_MODEL_READY_NO_LEAKAGE`).
- **Sẵn sàng trình người dùng nghiệm thu TASK 04 và xác nhận chuyển sang TASK 05.**
