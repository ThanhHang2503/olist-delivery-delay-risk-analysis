# 02 — INPUT DATA REVALIDATION REPORT (TASK 05.2)

Xem chi tiết log kiểm chứng tại [experimental_setup_summary.json](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/experimental_setup/experimental_setup_summary.json) và [dataset_loader.py](file:///D:/olist-delivery-delay-risk-analysis/src/training/dataset_loader.py).

## 1. Kiểm chứng SHA-256 bất biến

- **Dữ liệu gốc (`data/raw_data/`):** `9/9` tệp CSV gốc khớp SHA-256 với [raw_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/raw_data_manifest.csv) (`raw_ok = true`).
- **Dữ liệu tích hợp (`data/interim/`):** `12/12` tệp khớp SHA-256 với [interim_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/interim_data_manifest.csv) (`interim_ok = true`).
- **Dữ liệu model-ready (`data/processed/`):** `6/6` tệp Parquet khớp SHA-256 với [processed_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/processed_data_manifest.csv) (`processed_ok = true`).

## 2. Đối soát chỉ số nền tảng & Feature Set A/B (tính lại từ dữ liệu thật)

| Chỉ số kiểm chứng | Giá trị quan sát | Baseline TASK 04 | Kết quả |
|---|---:|---:|---|
| Tổng đơn hàng tích hợp (`clean_orders`) | `99,441` | `99,441` | Khớp 100% |
| Đơn đủ điều kiện mô hình (`T1`) | `94,472` | `94,472` | Khớp 100% |
| Đơn loại khỏi quần thể mô hình | `4,969` | `4,969` | Khớp 100% |
| `Target = 1` / `Target = 0` | `12,140` / `82,332` | `12,140` / `82,332` | Khớp 100% |
| Tỷ lệ Positive (`review_score <= 2`) | `12.8504%` | `12.8504%` | Khớp 100% |
| Số đặc trưng `Feature Set A` / `Feature Set B` | `66` / `93` | `66` / `93` | Khớp 100% |
| Đặc trưng lịch sử `Seller` / `Route` | `16` / `11` | `16` / `11` | Khớp 100% |
| `Seller` / `Route` cold-start (`0` đơn hoàn tất `< T1`) | `5,008` / `726` | `5,008` / `726` | Khớp 100% |
| Đơn xung đột review nhị phân giữ trong tập | `86` | `86` | Khớp 100% |

- Kiểm tra căn chỉnh: `order_id` duy nhất, không `null`, thứ tự dòng của Set A, Set B, `model_targets`, `seller_historical_features` và `route_historical_features` trùng khớp 1-1; toàn bộ `66` cột cơ sở giữa A và B giống nhau từng bit (`equals()`); `0` cột trùng blacklist (`77` cột); `0` giá trị `Inf`.
