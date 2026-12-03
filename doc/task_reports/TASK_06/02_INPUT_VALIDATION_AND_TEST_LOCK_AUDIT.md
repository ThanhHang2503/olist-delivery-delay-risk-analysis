# 02 — KIỂM ĐỊNH DỮ LIỆU ĐẦU VÀO, QUẦN THỂ & TEST LOCK AUDIT

## 1. Kết quả tái xác minh dữ liệu (`baseline_input_validation.csv`)
- Toàn bộ SHA-256 `raw_data` (`9` tệp), `interim` (`12` tệp) và `processed` (`6` tệp) trùng khớp `100%`.
- `Effective Train` (`62,654` đơn) hoàn toàn thuộc `Nominal Train` (`66,130`), có `label_available_at < 2018-04-12 15:35:25` (`C_val`) theo đúng `DEC-023` và giao với `Effective Validation` bằng `0` *(Đính chính W36 Trường hợp A: mã nguồn `label_purging.py` & `temporal_cv.py` đã áp dụng chuẩn `<` ngay từ TASK 05 với `0` bản ghi `== C_val` bị đưa vào; bản báo cáo trước viết nhầm ký hiệu `<=`)*.
- `Feature Set A` (`66` cột) và `Feature Set B` (`93` cột) khớp hàng `100%` trên `94,472` đơn hợp lệ (`768` thiếu review và `625` canceled bị loại khỏi tập mô hình từ TASK 04).

## 2. Quần thể & phân bố lớp (`baseline_population_summary.csv`, `baseline_class_distribution.csv`)

| Quần thể | Số đơn (`order_id`) | Dương (`review_score <= 2`) | Âm (`review_score > 2`) | Tỷ lệ dương | Vai trò trong TASK 06 |
|---|---|---|---|---|---|
| `Nominal Train` | `66,130` | — | — | — | Nguồn sinh `Effective Train` & 5-Fold CV (`3,476` đơn purged do `C_val`) |
| `Effective Train` | `62,654` | `8,505` | `54,149` | `13.5746%` | Fit chính thức Dummy Baseline (`Used_In_Baseline_Fit = True`) |
| `Nominal Validation` | `14,171` | — | — | — | `2,611` đơn purged cuối kỳ |
| `Effective Validation` | `11,560` | `1,260` | `10,300` | `10.8997%` | Đánh giá & threshold baseline (`BASELINE_THRESHOLD_ONLY`) |
| `Nominal Test` | `14,171` | **KHÓA** | **KHÓA** | **KHÓA** | Chỉ kiểm tra metadata timestamp biên; `0` dòng target/feature Test được đọc |

## 3. Kiểm toán Test Lock (`baseline_test_lock_audit.csv` & `TEST_ACCESS_LOG.csv`)
- Ranh giới thời gian `T1 = order_approved_at`: `max(Train) < min(Validation)` và `max(Validation) < min(Test)` đều đạt `PASS`.
- [TEST_ACCESS_LOG.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/logs/TEST_ACCESS_LOG.csv) ghi nhận `READ_METADATA_ONLY_TEST_LOCKED` và `READ_EXCLUDING_TEST`, không có bất kỳ bản ghi `AUTHORIZED_TEST_READ` nào trong TASK 06.
