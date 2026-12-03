# 11 — BÁO CÁO LÀM SẠCH VÀ CHẤT LƯỢNG DỮ LIỆU TRƯỚC/SAU (TASK 02.14)

Minh chứng tại [cleaning_log.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/cleaning_log.csv), [data_quality_before_after.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/data_quality_before_after.csv) và [integrated_dataset_profile.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/integrated_dataset_profile.csv).

## 1. Quy tắc xử lý Missing Values và Outliers
- **Không áp dụng một công thức chung hay xóa bỏ dòng tùy tiện:**
  - Ngày giao thiếu (`2,965`), review thiếu (`768`), đơn không có payment (`1`), đơn không có item (`775`), tọa độ thiếu (`279` customers, `7` sellers) đều giữ nguyên `NaT`/`NaN` và gắn cờ phân biệt (`has_items`, `has_payment_record`, `has_review`, `has_delivery_date_pair`, `customer_has_valid_geo`).
  - Danh mục sản phẩm thiếu (`610`) gán `'unknown'` và cờ `missing_category`; `13` sản phẩm chưa có bản dịch giữ tên gốc kèm `missing_category_translation`.
  - Thời lượng âm (`166` processing, `23` transit) gắn cờ và đặt `NaN` ở cột thời lượng hợp lệ (W02).
  - Giá trị bằng `0` (`4` sản phẩm `weight == 0`, `383` item `freight == 0`, `9` payment `value == 0`, `2` `installments == 0`) và các ngoại lai thống kê hợp lệ (đơn giá trị/khối lượng cao) đều được **bảo toàn**, không loại bỏ bằng IQR hay winsorization trên toàn dataset.
- **Khử trùng và làm sạch Geolocation:** Loại `261,831` dòng trùng hoàn toàn, khử trùng `18,178` cặp `(zip, lat, lng)` lặp và lọc `31` bản ghi ngoài khung Brazil trước khi tính `median`.
- **Dữ liệu gốc (`data/raw_data/`):** Không bị chỉnh sửa (`Raw_Data_Modified = False` ở mọi dòng trong `cleaning_log.csv`).
