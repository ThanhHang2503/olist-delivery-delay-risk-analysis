# 15 — BÁO CÁO DATASET TÍCH HỢP ĐẦU RA (TASK 02.18)

Minh chứng tại [interim_data_manifest.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/interim_data_manifest.csv), [integrated_data_dictionary.md](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_data_dictionary.md), [integrated_data_lineage.csv](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_data_lineage.csv) và [integrated_dataset_schema.json](file:///D:/olist-delivery-delay-risk-analysis/data/metadata/integrated_dataset_schema.json).

## 1. Dataset chính cấp `order_id`
- `data/interim/clean_orders.parquet`: **`99,441` dòng × `126` cột**, dung lượng `32,880,569` bytes (`32.88 MB`).
- `data/interim/clean_orders.csv`: **`99,441` dòng × `126` cột**, dung lượng `108,738,056` bytes (`108.74 MB`).
- Không có dữ liệu dự đoán, không có nhãn huấn luyện chính thức, không chia Train/Val/Test.

## 2. Các bảng chi tiết, bảng tổng hợp và bảng cầu nối tại `data/interim/`
1. `geolocation_by_zip.parquet` (`19,015 × 15`, `1.00 MB`)
2. `customers_enriched.parquet` (`99,441 × 12`, `7.87 MB`)
3. `sellers_enriched.parquet` (`3,095 × 11`, `0.20 MB`)
4. `products_enriched.parquet` (`32,951 × 18`, `1.58 MB`)
5. `order_items_enriched.parquet` (`112,650 × 45`, `13.89 MB`)
6. `order_items_aggregated.parquet` (`98,666 × 44`, `13.61 MB`)
7. `order_payments_aggregated.parquet` (`99,440 × 10`, `3.53 MB`)
8. `order_reviews_selected.parquet` (`98,673 × 12`, `7.45 MB`)
9. `order_seller_bridge.parquet` (`100,010 × 9`, `4.87 MB`)
10. `order_category_bridge.parquet` (`99,470 × 7`, `3.67 MB`)

## 3. Metadata đầy đủ
- `integrated_data_dictionary.csv` & `.md` (`126` cột), `integrated_data_contract.yaml`, `integrated_dataset_schema.json`, `integrated_data_lineage.csv` (`126` cột), `feature_availability_registry.csv` (`126` cột), `business_question_coverage_v2.csv` (`28` câu hỏi), `interim_data_manifest.csv` (`12` tệp).
- Toàn bộ sẵn sàng phục vụ **TASK 03 (EDA và phân tích nghiệp vụ ban đầu)**.
