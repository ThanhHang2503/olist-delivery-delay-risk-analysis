# 04 — BÁO CÁO XỬ LÝ GEOLOCATION (TASK 02.4 & W01)

Minh chứng chi tiết tại [geolocation_cleaning_summary.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/geolocation_cleaning_summary.csv), [geolocation_excluded_coordinates.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/geolocation_excluded_coordinates.csv) và [geolocation_unmatched_keys.csv](file:///D:/olist-delivery-delay-risk-analysis/artifacts/tables/data_integration/geolocation_unmatched_keys.csv).

## 1. Khử trùng lặp và lọc tọa độ ngoài khung Brazil (W01)
- Tổng số dòng gốc: **`1,000,163`**.
- Số dòng trùng hoàn toàn được loại khỏi bảng làm việc: **`261,831`** (còn `738,332` dòng).
- Số cặp `(zip, lat, lng)` lặp bổ sung được khử trùng trước khi tính `median`: **`18,178`** → còn **`720,154` cặp tọa độ duy nhất** (ngăn một tọa độ lặp lại làm lệch trọng số median).
- Tọa độ nằm ngoài khung địa lý Brazil (`lat in [-34.0, 6.0]`, `lng in [-74.5, -28.0]`): **`31` bản ghi thô** (`27` cặp tọa độ duy nhất) được ghi nhận riêng tại `geolocation_excluded_coordinates.csv` và loại khỏi phép tính tọa độ đại diện.

## 2. Kết quả bảng `geolocation_by_zip.parquet`
- Tổng số ZIP prefix duy nhất: **`19,015`** (100% duy nhất, 0 null).
- ZIP có tọa độ hợp lệ: **`19,011`**; ZIP chỉ có tọa độ ngoài khung Brazil (nên đặt `median = NaN`, cờ `NO_VALID_COORDINATES`): **`4`**.
- ZIP có độ phân tán tọa độ cao (`std > 0.5` độ sau khi khử trùng & lọc ngoại lệ): **`215` ZIP** (gắn cờ `high_dispersion_flag = True`).
- Có `8` ZIP trải trên >1 bang và `8,555` ZIP có >1 biến thể cách viết tên thành phố; giá trị đại diện dùng `mode` có tie-breaker theo thứ tự chữ cái.

## 3. Đối chiếu tỷ lệ không khớp sau xử lý
- **Customers:** `278` dòng `UNMATCHED_ZIP` (khớp baseline TASK 01) + `1` dòng (`ZIP 83252`) thuộc nhóm `NO_VALID_COORDINATES` → tổng **`279` đơn hàng** không có tọa độ khách hàng hợp lệ (giữ `NaN`, không điền tọa độ giả).
- **Sellers:** **`7` người bán** `UNMATCHED_ZIP` (khớp baseline TASK 01).
- Không xảy ra bất kỳ nhân bản dòng nào khi JOIN vào `customers` (`99,441`) và `sellers` (`3,095`).
