# 01 — BÁO CÁO KIỂM CHỨNG LẠI DỮ LIỆU THÔ VÀ TÁI LẬP TASK 01 (W06 & W08)

Minh chứng chi tiết tại [raw_data_revalidation.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/raw_data_revalidation.csv) và [audit_reproducibility_comparison.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/audit_reproducibility_comparison.csv).

## 1. Kiểm tra tính toàn vẹn 9 tệp CSV tại `data/raw_data/`
- Đủ **9/9** tệp dự kiến, đọc thành công `100%`, `0` dòng lỗi định dạng.
- Tổng số bản ghi khớp 100% với baseline TASK 01: **`1,550,922` dòng**.
- Toàn bộ **9/9** mã băm **SHA-256** khớp 100% với `data/metadata/raw_data_manifest.csv`.

## 2. Đính chính tổng dung lượng (Giải quyết W06)
- Kết quả đo trực tiếp từng tệp từ hệ thống tập tin và đối chiếu `raw_data_manifest.csv`:
  - Tổng dung lượng chính xác: **`126,186,995` bytes**.
  - Quy đổi hệ thập phân (`1 MB = 1,000,000 bytes`): **`126.1870 MB`**.
  - Quy đổi hệ nhị phân (`1 MiB = 1,048,576 bytes`): **`120.3413 MiB`**.
- **Nguyên nhân sai khác:** Báo cáo văn bản TASK 01 (`01_DATA_ACQUISITION_REPORT.md` và `12_TASK_01_FINAL_REPORT.md`) trước đây ghi nhầm tổng `126,209,000` bytes (`120.36 MiB`), chênh `22,005` bytes so với tổng thực tế `126,186,995` bytes trong bảng manifest. Các tệp báo cáo lịch sử TASK 01 được giữ nguyên không sửa âm thầm; số liệu chính thức từ TASK 02 trở đi thống nhất là **`126,186,995` bytes**.

## 3. Tái lập toàn bộ pipeline kiểm toán TASK 01 (Giải quyết W08)
- Đã chạy lại toàn bộ 4 bước kiểm toán offline (`inventory`, `schema_and_quality`, `keys_and_relationships`, `target_and_delivery`) vào thư mục đối chiếu riêng `artifacts/tables/data_audit_revalidation/` (bảo toàn hoàn toàn `artifacts/tables/data_audit/` và báo cáo TASK 01).
- Kết quả đối chiếu toàn bộ **15/15 bảng kiểm toán**: **`Content_Logically_Equal = True` (`15/15 PASS`)**.
