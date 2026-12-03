# KẾ HOẠCH PHÂN TÍCH TASK 09 ĐÃ KHÓA TRƯỚC KHI MỞ TEST

1. **Nguyên tắc chống p-hacking & sửa giả thuyết:** Mọi thống kê bootstrap `2,000` lần (`EXP-PROP-02`), Error Analysis, Độ nhạy Threshold (`cost-sensitive`), Độ nhạy `96` đơn xung đột review và phân tích Cold-start/Rolling-vs-Frozen History đều dùng trực tiếp frozen Test predictions (`exp02_test_paired_predictions.parquet` & `main_model_test_error_population.parquet`) sinh từ TASK 08.
2. **Bắt buộc giữ nguyên Main Model (`random_forest_a_after_tuning`) và ngưỡng `0.1547673640213468`:** Tuyệt đối không chọn lại mô hình hay chỉnh threshold sau khi mở Test.
3. **Danh mục phân tích khóa sẵn:**
   - Error Analysis: FP/FN taxonomy theo bang, tuyến, mùa vụ, độ trễ ước lượng, multi-seller, missing distance/weight.
   - Controlled Ablation A -> B1 -> B2 -> B3 Paired Bootstrap CI 95% & 7 historical segments.
   - Calibration & Cost-Sensitive Threshold Sensitivity (`FN:FP = 2:1, 3:1, 5:1`).
   - Review Conflict Sensitivity (`96` đơn xung đột) & Frozen-vs-Rolling History Sensitivity.
