# 19 — BÁO CÁO TỔNG HỢP CUỐI TASK 02 (DATA INTEGRATION & DATA CLEANING)

## 1. Mục tiêu và công việc đã thực hiện
- Tiếp nhận phê duyệt TASK 01, ban hành đặc tả [PROJECT_REQUIREMENTS_V1.3.md](file:///D:/olist-delivery-delay-risk-analysis/doc/requirements/PROJECT_REQUIREMENTS_V1.3.md) và cấu hình tập trung [data_integration_config.yaml](file:///D:/olist-delivery-delay-risk-analysis/configs/data_integration_config.yaml).
- Kiểm chứng lại `9/9` tệp raw (SHA-256 khớp `100%`), đính chính tổng dung lượng chính xác **`126,186,995` bytes** (`126.1870 MB` / `120.3413 MiB`) (W06) và chạy lại toàn bộ `15/15` bảng kiểm toán TASK 01 vào thư mục riêng khớp `100%` (W08).
- Xây dựng mã nguồn chuẩn hóa, làm sạch, tổng hợp và kiểm soát tích hợp tại `src/preprocessing/` (`revalidation.py`, `normalizers.py`, `aggregators.py`, `order_integrator.py`, `metadata_builder.py`, `run_integration.py`).
- Xuất tập dữ liệu chính cấp `order_id`: `data/interim/clean_orders.parquet` và `clean_orders.csv` (**`99,441` dòng × `126` cột**) cùng 10 bảng chi tiết/cầu nối (`geolocation_by_zip`, `customers_enriched`, `sellers_enriched`, `products_enriched`, `order_items_enriched`, `order_items_aggregated`, `order_payments_aggregated`, `order_reviews_selected`, `order_seller_bridge`, `order_category_bridge`).
- Sinh đầy đủ bộ metadata (`integrated_data_dictionary`, `integrated_data_contract.yaml`, `integrated_dataset_schema.json`, `integrated_data_lineage.csv`, `feature_availability_registry.csv`, `business_question_coverage_v2.csv`, `interim_data_manifest.csv`) và `19` bảng audit/đối soát tại `artifacts/tables/data_integration/`.

## 2. Kết quả đối soát trọng tâm
- **Quần thể & JOIN:** `4/4` bước JOIN (`validate="one_to_one"`) đạt `PASS`, `0` nhân bản bản ghi, giữ nguyên `99,441` `order_id` (`96,478` `delivered`, `625` `canceled`, `768` thiếu review, `775` thiếu item, `1` thiếu payment).
- **Số học:** `sum(n_items) = 112,650`, `sum(total_price) = 13,591,643.70 BRL`, `sum(total_freight) = 2,251,909.54 BRL`, `sum(total_payment_value) = 16,008,872.12 BRL`, `sum(review_count) = 99,224` — sai lệch bằng `0.0`.
- **Chỉ số giao trễ (Calendar Day):** Trên `96,476` đơn có cặp ngày giao (Nhóm A): `6,535` trễ theo ngày lịch vs `7,827` theo timestamp thô (chênh `1,292` edge-case cùng ngày). Trên tập KPI chính thức (Nhóm B, `96,447` đơn): `6,534` đơn giao trễ (`6.7747%`).
- **Quyết định & W01–W08:** Thực hiện đầy đủ DECISION 01–04 và W01–W08 (`14/14` hạng mục trong `18_REQUIREMENTS_COVERAGE.csv` đạt `PASS`).

## 3. Kiểm thử & Tái lập
- Chạy lại pipeline lần 2: **12/12 tệp tại `data/interim/` khớp 100% SHA-256**.
- `pytest -v tests`: **`38/38 PASSED`** (`23` TASK 00 + `7` TASK 01 + `8` nhóm kiểm thử toàn diện TASK 02).

## 4. Trạng thái cuối cùng, cảnh báo và điều kiện chuyển TASK 03
- **Trạng thái cuối TASK 02:** **`PASS`** (`Approval_Status`: **`WAITING_FOR_USER_APPROVAL`**).
- **Cảnh báo / Blocker:** Không có blocker kỹ thuật. Các lưu ý về rò rỉ dữ liệu (`feature_availability_registry.csv`), `215` ZIP có độ phân tán cao và `96` đơn xung đột nhãn review đã được gắn cờ đầy đủ để xử lý đúng tại TASK 03–09.
- **Điều kiện chuyển TASK 03:** Người dùng nghiệm thu kết quả TASK 02 và xác nhận 2 quyết định kỹ thuật bổ sung (`DEC-012`: ngưỡng `low_sample_period_flag < 500`, `DEC-013`: quy tắc chuẩn hóa chuỗi thành phố không fuzzy merge).
