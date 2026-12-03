# 12 — BÁO CÁO TỔNG HỢP CUỐI TASK 01 (DATA ACQUISITION & DATA QUALITY AUDIT)

## 1. Mục tiêu và công việc đã thực hiện
- **TASK 01.0:** Tiếp nhận phê duyệt TASK 00; cập nhật bản đặc tả thành [PROJECT_REQUIREMENTS_V1.2.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.2.md) (Visibility: `Public`), giữ nguyên V1.1 và báo cáo TASK 00; cập nhật `PROJECT_STATUS.csv`, `REQUIREMENTS_TRACEABILITY_MATRIX.csv`, `DECISION_LOG.md`, `configs/project_config.yaml`.
- **TASK 01.1 & 01.2:** Cài `kagglehub==1.0.3` vào `.venv/`, tải đầy đủ 9 tệp CSV Olist từ Kaggle (`olistbr/brazilian-ecommerce`, Version `2`, giấy phép `CC BY-NC-SA 4.0`) vào `data/raw_data/`, tính SHA-256 và lập manifest.
- **TASK 01.3 – 01.10:** Xây dựng hệ thống module kiểm toán tái lập tại `src/data_ingestion/` (`acquire.py`, `inventory.py`, `schema_and_quality.py`, `keys_and_relationships.py`, `target_and_delivery.py`, `metadata_generator.py`, `run_audit.py`), sinh toàn bộ Data Card, Data Dictionary (`52` cột), ERD (`.mmd` & `.png`), 15 bảng kiểm toán chất lượng/khóa/target/delivery và kế hoạch tích hợp/câu hỏi nghiệp vụ.
- **TASK 01.11:** Viết bộ kiểm thử `tests/test_task01_data_audit.py` và chạy xác nhận `30/30` test PASSED.

## 2. Kết quả thu thập và quy mô thực tế
- **Số bảng:** `9/9` bảng dự kiến, đọc thành công `100%`, `0` dòng lỗi định dạng.
- **Tổng số bản ghi:** `1,550,922` dòng (`120.36 MB`), trung tâm là `olist_orders_dataset.csv` (`99,441` đơn hàng).
- **Khoảng thời gian đặt hàng:** `2016-09-04 21:15:19` đến `2018-10-17 17:30:18` (25 tháng có đơn, ổn định nhất từ `2017-01` đến `2018-08`).

## 3. Các vấn đề chất lượng dữ liệu, khóa và target trọng tâm
1. **Rủi ro nhân bản khi JOIN:** `geolocation` (`1,000,163` dòng cho `19,015` ZIP, tối đa `1,146` tọa độ/ZIP) có mức rủi ro **CRITICAL** nếu JOIN thô; `order_items`, `payments`, `order_reviews` đều là `N:1` cần tổng hợp/khử trùng trước khi JOIN về `order_id`.
2. **Đa đánh giá và xung đột nhãn:** `547` đơn có `>1` review (`202` đơn khác điểm, `96` đơn xung đột nhãn nhị phân `<=2` vs `>2`); `768` đơn thiếu review; `625` đơn `canceled` (`605` có review). Tỷ lệ lớp dương sơ bộ cấp `order_id` đạt **`~14.67% – 14.69%`**.
3. **Bất thường timestamp & quy tắc tính giao trễ:** Có `1,359` đơn `carrier < approved`, `166` đơn `carrier < purchase`, `23` đơn `customer < carrier`. Đặc biệt, có **`1,292` đơn** giao đúng ngày dự kiến nhưng khác giờ sẽ bị tính sai thành giao trễ nếu không chuẩn hóa theo ngày lịch (`.dt.normalize()`).
4. **Dữ liệu thiếu & giá trị đặc biệt:** Thiếu có ý nghĩa nghiệp vụ ở timestamp giao hàng (`2,965` đơn) và comment review; `610` sản phẩm thiếu danh mục; `31` tọa độ ngoài khung Brazil; `4` sản phẩm `weight == 0`.

## 4. Khả năng trả lời câu hỏi nghiệp vụ & tích hợp
- **10/19** câu hỏi `FEASIBLE`, **9/19** `CONDITIONALLY_FEASIBLE`, **0** `NOT_FEASIBLE`.
- Toàn bộ 7 bước JOIN về cấp `order_id` đã được đặc tả trong [integration_plan.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integration_plan.csv) và [09_DATA_INTEGRATION_AND_CLEANING_PLAN.md](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_01/09_DATA_INTEGRATION_AND_CLEANING_PLAN.md).

## 5. Kết quả kiểm thử & Acceptance Criteria
- `pytest -v tests`: **`30 passed`** (bao gồm `23` test TASK 00 + `7` test TASK 01).
- `pip check`: `No broken requirements found.`
- SHA-256 dữ liệu gốc bất biến `100%`; không có tệp trong `data/interim/`, `data/processed/`, `models/`, `artifacts/metrics/`; không có commit/push mới.
- Toàn bộ Acceptance Criteria của TASK 01 đều đạt **PASS**.

## 6. Trạng thái cuối cùng, cảnh báo và điều kiện chuyển TASK 02
- **Trạng thái cuối TASK 01:** **`PASS`** (`Approval_Status`: **`WAITING_FOR_USER_APPROVAL`**).
- **Cảnh báo:** Không có blocker kỹ thuật. Lưu ý 4 điểm dữ liệu cần quản lý chặt ở TASK 02 (đa review, đa seller/category, `geolocation` phân tán, timestamp bất thường và `1,292` edge-case cùng ngày).
- **Điều kiện chuyển TASK 02:** Người dùng phê duyệt kết quả TASK 01 và xác nhận 4 quyết định tích hợp/làm sạch nêu tại Mục 4 của [09_DATA_INTEGRATION_AND_CLEANING_PLAN.md](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_01/09_DATA_INTEGRATION_AND_CLEANING_PLAN.md).
