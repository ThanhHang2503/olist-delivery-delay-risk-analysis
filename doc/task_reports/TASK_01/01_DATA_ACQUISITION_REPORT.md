# 01 — BÁO CÁO THU THẬP DỮ LIỆU OLIST (TASK 01.1 & 01.2)

## 1. Nguồn dữ liệu và phương thức thu thập
- **Tên dataset:** Brazilian E-Commerce Public Dataset by Olist (`olistbr/brazilian-ecommerce`).
- **URL chính thức:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- **Phiên bản xác minh qua Kaggle SDK:** Version `2` (`dataset_version: 2`, `metadata_verification_status: VERIFIED_VIA_KAGGLE_SDK`).
- **Tác giả / Đơn vị công bố trên Kaggle:** `Francisco Magioli` (Olist).
- **Giấy phép sử dụng:** `CC BY-NC-SA 4.0`.
- **Phương thức tải:** Tải trực tiếp vào `data/raw_data/` qua `kagglehub.dataset_download("olistbr/brazilian-ecommerce", output_dir=...)` (`kagglehub==1.0.3`, lưu ý chỉ cài trong `.venv/`, không dùng token người dùng và không lưu bản sao thừa).
- **Thời điểm thu thập:** `2026-12-03` (chi tiết lưu tại [dataset_source.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/dataset_source.json)).

## 2. Danh sách 9 tệp dữ liệu thực tế, dung lượng và SHA-256

Tổng cộng có **9 tệp CSV** khớp 100% với 9 bảng dự kiến, tổng **1,550,922 bản ghi**, tổng dung lượng **126,209,000 bytes (120.36 MB)**:

| Tên tệp | Số dòng | Số cột | Dung lượng (MB) | SHA-256 |
|---|---:|---:|---:|---|
| `olist_customers_dataset.csv` | 99,441 | 5 | 8.6155 | `983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2` |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | 58.4353 | `b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6` |
| `olist_order_items_dataset.csv` | 112,650 | 7 | 14.7235 | `0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279` |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | 5.5095 | `4f713964f2815dbbaa40b9488268c55aac3627bfce5aa96cf58d1f3616de3cc0` |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | 13.7822 | `012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7` |
| `olist_orders_dataset.csv` | 99,441 | 8 | 16.8370 | `8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf` |
| `olist_products_dataset.csv` | 32,951 | 9 | 2.2692 | `3e6569628a17fbc75fd206ee357b59e20364b9afa90f5b6cd5b4d624c58aa9cc` |
| `olist_sellers_dataset.csv` | 3,095 | 4 | 0.1666 | `1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e` |
| `product_category_name_translation.csv` | 71 | 2 | 0.0025 | `a81f0d1f27b27e7293f761bc79e3ce8f348ee39c4b3ed3e49bde38f478586278` |

## 3. Tính toàn vẹn và bảo toàn dữ liệu gốc
- Toàn bộ 9 tệp đọc được hoàn toàn (`Readable=True`, `Malformed_Rows=0`, không có tên cột trùng lặp).
- Định dạng mã hóa: 8 tệp `utf-8`, riêng `product_category_name_translation.csv` là `utf-8-sig`; dấu phân cách `,`.
- Dữ liệu gốc tại `data/raw_data/` được bảo toàn nguyên trạng; kiểm tra lặp lại SHA-256 trong `pytest` xác nhận 0 thay đổi.
- Chi tiết kiểm kê xem tại [raw_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/raw_data_manifest.csv) và [02_DATASET_INVENTORY.csv](file:///D:/olist-delivery-delay-risk-analysis/doc/task_reports/TASK_01/02_DATASET_INVENTORY.csv).
