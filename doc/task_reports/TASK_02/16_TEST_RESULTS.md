# 16 — KẾT QUẢ KIỂM THỬ TASK 02 (TASK 02.20 & 02.21)

## 1. Các lệnh kiểm thử đã chạy trong `.venv`
1. `.\.venv\Scripts\python.exe -m src.preprocessing.run_integration` (Lần chạy 1: tái kiểm chứng raw + chạy lại audit TASK 01 + tích hợp + sinh metadata).
2. `.\.venv\Scripts\python.exe -m src.preprocessing.run_integration --skip-revalidation` (Lần chạy 2: kiểm tra khả năng chạy lại và đối chiếu SHA-256).
3. `.\.venv\Scripts\python.exe -m pytest -v D:\olist-delivery-delay-risk-analysis\tests` (38 tests qua cả TASK 00, TASK 01 và TASK 02).
4. `git.exe status -s` (xác nhận không tạo commit hoặc push mới).

## 2. Kết quả kiểm thử theo 8 nhóm A–H (bao phủ 70 hạng mục mục 25)

| Nhóm kiểm tra | Bài test pytest | Kết quả | Nội dung xác minh chính |
|---|---|---|---|
| TASK 00 Nền tảng (23 tests) | `tests/test_project_foundation.py` | **23/23 PASS** | Project root, `.venv`, 3 YAML configs, 19 imports, `main.py` |
| TASK 01 Kiểm toán (7 tests) | `tests/test_task01_data_audit.py` | **7/7 PASS** | 9 raw CSV, SHA-256 bất biến, Data Card/Dictionary, `pip check` sạch |
| Nhóm A — Nguồn & Tái lập | `test_group_a_raw_revalidation_and_audit_reproducibility` | **PASS** | `126,186,995` bytes, `1,550,922` dòng, `15/15` bảng audit tái lập khớp |
| Nhóm B — Geolocation | `test_group_b_geolocation_cleaning_and_entity_joins` | **PASS** | ZIP 5 ký tự, khử trùng trước median (W01), lọc ngoài Brazil, `19,015` ZIP duy nhất |
| Nhóm C — Items, Products & Bridges | `test_group_c_items_products_and_bridges` | **PASS** | `112,650` items, quy tắc đại diện `max(price)`, `1,278` đa seller, bridge grain duy nhất |
| Nhóm D — Payments & Reviews | `test_group_d_payments_and_reviews` | **PASS** | `99,440` payments, đơn thiếu giữ `NaN`, review mới nhất (kèm fixture test), `547`/`202`/`96` cờ |
| Nhóm E — Dataset tích hợp & Đối soát | `test_group_e_integrated_dataset_and_reconciliation` | **PASS** | `99,441 × 126`, `order_id` duy nhất, `join_audit` & đối soát `PASS`, parity Parquet/CSV |
| Nhóm F — Chỉ số giao hàng | `test_group_f_delivery_calendar_day_and_durations` | **PASS** | `1,292` edge-case cùng ngày không bị tính trễ, W03 `is_late=NA`, W02 không còn thời lượng âm |
| Nhóm G — Metadata, Leakage, 28 BQs | `test_group_g_metadata_leakage_time_and_28_bqs` | **PASS** | `126` cột trong Dictionary/Lineage/Registry, W07 leakage, `28` BQs, `26` tháng lịch |
| Nhóm H — Phạm vi & Quản lý | `test_group_h_scope_boundaries` | **PASS** | `data/processed/`, `models/`, `artifacts/metrics/`, `predictions/`, `tuning/` trống |

## 3. Minh chứng chạy lại Pipeline lần 2 (`TASK 02.21`)
- Đối chiếu giữa Lần chạy 1 và Lần chạy 2 trên toàn bộ **12 tệp tại `data/interim/`** (gồm `clean_orders.parquet`, `clean_orders.csv` và 10 bảng chi tiết/cầu nối):
  - `Row_Count match`: **`True` (`12/12`)**
  - `Column_Count match`: **`True` (`12/12`)**
  - `SHA256 match`: **`True` (`12/12` khớp tuyệt đối từng bit)**
- Tổng kết Pytest: **`38 passed in 21.63s`** (0 failed, 0 skipped).
