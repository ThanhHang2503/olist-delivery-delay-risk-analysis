# DATA CARD — BRAZILIAN E-COMMERCE PUBLIC DATASET BY OLIST

## A. Thông tin chung
- **Tên dataset:** Brazilian E-Commerce Public Dataset by Olist
- **Nguồn dữ liệu chính thức:** https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (`olistbr/brazilian-ecommerce`)
- **Đơn vị công bố:** Francisco Magioli
- **Giấy phép sử dụng:** CC BY-NC-SA 4.0
- **Mục đích ban đầu:** Bộ dữ liệu thương mại điện tử thực tế ẩn danh do Olist công bố phục vụ nghiên cứu hành vi mua sắm, vận chuyển, thanh toán và đánh giá khách hàng tại Brazil.
- **Phạm vi nghiên cứu đồ án:** Phân tích ảnh hưởng của độ trễ giao hàng và các yếu tố vận chuyển, sản phẩm, người bán, khu vực, thời gian đến tín hiệu trải nghiệm tiêu cực của khách hàng (`review_score <= 2`).
- **Khoảng thời gian thực tế (`order_purchase_timestamp`):** Từ `2016-09-04 21:15:19` đến `2018-10-17 17:30:18` (trải dài **25 tháng**).
- **Phạm vi địa lý:** Brazil (khách hàng và người bán phân bố theo các bang/thành phố và mã bưu chính ZIP prefix của Brazil).
- **Quy mô dataset thực tế:** **9 bảng CSV**, tổng **1,550,922 bản ghi**, tổng dung lượng **120.34 MB** (trong đó bảng trung tâm `olist_orders_dataset.csv` có **99,441 đơn hàng**).

| Bảng dữ liệu | Số dòng | Số cột | Dung lượng | Vai trò trong đề tài |
|---|---:|---:|---:|---|
| `olist_customers_dataset.csv` | 99,441 | 5 | 8.62 MB | Thông tin khách hàng theo đơn (customer_id) và khách hàng duy nhất (customer_unique_id), mã ZIP/bang/thành phố. |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | 58.44 MB | Bảng tham chiếu tọa độ địa lý (lat/lng) theo ZIP prefix (1-N), phục vụ ước lượng khoảng cách. |
| `olist_order_items_dataset.csv` | 112,650 | 7 | 14.72 MB | Chi tiết mặt hàng trong đơn (1-N): giá sản phẩm, phí vận chuyển, seller_id, product_id. |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | 5.51 MB | Giao dịch thanh toán theo đơn (1-N): phương thức, số kỳ trả góp, giá trị thanh toán. |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | 13.78 MB | Đánh giá của khách hàng (1-N theo order_id): nguồn xây dựng target đại diện review_score <= 2. |
| `olist_orders_dataset.csv` | 99,441 | 8 | 16.84 MB | Bảng trung tâm cấp đơn hàng (order_id): trạng thái và 5 mốc thời gian đặt/duyệt/giao. |
| `olist_products_dataset.csv` | 32,951 | 9 | 2.27 MB | Thuộc tính sản phẩm (product_id): danh mục tiếng Bồ Đào Nha, kích thước, khối lượng. |
| `olist_sellers_dataset.csv` | 3,095 | 4 | 0.17 MB | Thông tin người bán (seller_id), mã ZIP/bang/thành phố phục vụ phân tích tuyến vận chuyển. |
| `product_category_name_translation.csv` | 71 | 2 | 0.00 MB | Bảng ánh xạ tên danh mục sản phẩm từ tiếng Bồ Đào Nha sang tiếng Anh. |

## B. Đơn vị quan sát
Mỗi bảng trong hệ sinh thái Olist có mức độ chi tiết (granularity) khác nhau:
- **Cấp đơn hàng (`order_id`):** `olist_orders_dataset.csv` — mỗi dòng là 1 đơn hàng duy nhất (**đây là đơn vị phân tích cuối cùng của đồ án**).
- **Cấp mặt hàng (`order_id + order_item_id`):** `olist_order_items_dataset.csv` — 1 đơn có thể gồm nhiều mặt hàng/sản phẩm/người bán.
- **Cấp giao dịch thanh toán (`order_id + payment_sequential`):** `olist_order_payments_dataset.csv` — 1 đơn có thể tách nhiều phương thức/lần thanh toán.
- **Cấp đánh giá (`review_id` / `order_id`):** `olist_order_reviews_dataset.csv` — 1 đơn có thể có >1 bản ghi đánh giá (`547` đơn), và một số `review_id` trùng lặp giữa các đơn.
- **Cấp khách hàng (`customer_id` vs `customer_unique_id`):** `olist_customers_dataset.csv` — `customer_id` gắn 1-1 theo từng đơn hàng; `customer_unique_id` đại diện cho khách hàng thực tế mua lặp lại.
- **Cấp người bán (`seller_id`):** `olist_sellers_dataset.csv`.
- **Cấp sản phẩm (`product_id`):** `olist_products_dataset.csv`.
- **Cấp tọa độ địa lý (`geolocation_zip_code_prefix + lat + lng`):** `olist_geolocation_dataset.csv` — quan hệ N:M với ZIP prefix, tuyệt đối không JOIN thô.
- **Cấp danh mục sản phẩm (`product_category_name`):** `product_category_name_translation.csv`.

## C. Chất lượng dữ liệu (Tóm tắt kiểm toán thực tế)
- **Missing values:** Phần lớn cột khóa chính và thời gian đặt hàng không thiếu. Dữ liệu thiếu tập trung có ý nghĩa nghiệp vụ ở `order_delivered_carrier_date`, `order_delivered_customer_date` (đơn chưa giao/hủy), `review_comment_title` / `review_comment_message` (khách chỉ chấm sao) và thông tin sản phẩm thiếu danh mục (`610` sản phẩm).
- **Duplicate & Khóa trùng:** Không có dòng trùng hoàn toàn ở 8 bảng chính; riêng `olist_geolocation_dataset.csv` có lượng lớn dòng trùng hoàn toàn và nhiều tọa độ/ZIP prefix. `olist_order_reviews_dataset.csv` có trường hợp nhiều review trên cùng `order_id` và trùng `review_id`.
- **Giá trị bất thường & Ngoại lai:** Có giá trị kích thước/khối lượng sản phẩm bằng `0` hoặc thiếu, phí vận chuyển bằng `0`, một số tọa độ địa lý nằm ngoài khung lãnh thổ Brazil, và một lượng nhỏ đơn có thứ tự timestamp bất thường (ví dụ ngày giao thực tế trước ngày bàn giao vận chuyển hoặc ngày duyệt đơn trước/sau bất hợp lý). Chi tiết định lượng xem tại `artifacts/tables/data_audit/`.
- **Quan hệ bảng & Độ bao phủ:** Tất cả `order_id` trong items/payments/reviews và `customer_id` trong orders khớp 100%; có một số ZIP prefix khách hàng/người bán không tìm thấy trong `geolocation` và một số danh mục sản phẩm không có trong bảng dịch tiếng Anh.

## D. Tính đại diện
- **Thị trường & thời gian:** Phản ánh giao dịch TMĐT trên sàn Olist tại Brazil giai đoạn **09/2016 – 10/2018** (lưu ý các tháng rìa đầu/cuối có sản lượng thấp/chưa đầy đủ).
- **Trường hợp không ghi nhận:** Đơn hàng không có đánh giá (`768` đơn) không quan sát được điểm hài lòng; các đơn bị hủy hoặc chưa giao không phản ánh đầy đủ trải nghiệm sau giao.
- **Thiên lệch & Giới hạn khái quát hóa:** Mô hình huấn luyện trên Olist Brazil 2016–2018 có thể khác biệt về hạ tầng logistics, thói quen thanh toán (`boleto`) và hành vi đánh giá so với các thị trường/giai đoạn khác; do đó cần chia dữ liệu theo thời gian (`temporal split`) để kiểm chứng suy giảm theo thời gian.

## E. Quyền riêng tư và đạo đức
- **PII trực tiếp:** Bộ dữ liệu đã được Olist ẩn danh hóa (dùng mã hash cho `order_id`, `customer_id`, `customer_unique_id`, `seller_id`; mã bưu chính chỉ giữ 5 chữ số đầu `zip_code_prefix`, không có tên người, email, số điện thoại hay địa chỉ chi tiết).
- **Trường văn bản tự do:** `review_comment_title` và `review_comment_message` có khả năng chứa thông tin nhạy cảm do người dùng tự nhập; đồ án **không** sao chép nội dung bình luận thô vào báo cáo và **không** tìm cách tái định danh khách hàng.
- **Đạo đức ứng dụng:** Chỉ sử dụng dữ liệu trong phạm vi học thuật; khi dùng điểm rủi ro để ưu tiên CSKH, cần tránh phân biệt đối xử theo vùng địa lý mà phải tập trung vào cải thiện SLA vận chuyển và minh bạch kỳ vọng giao hàng.

## F. Giới hạn của nhãn dự đoán (BẮT BUỘC LƯU Ý)
- **Dataset Olist KHÔNG có trường xác nhận trực tiếp hoàn trả hàng hoặc hoàn tiền do giao hàng trễ.**
- **Target đại diện đã duyệt:**
  - Lớp dương (`1`): `review_score <= 2`.
  - Lớp âm (`0`): `review_score > 2`.
  - Đơn không có đánh giá (`768` đơn): **xử lý riêng**, không tự ý điền nhãn.
  - Đơn bị hủy (`625` đơn): **phân tích riêng**.
- Đây là **tín hiệu trải nghiệm tiêu cực / không hài lòng**, **không phải nhãn hoàn trả thực tế**. Nghiêm cấm mô tả dataset này là bộ dữ liệu hoàn trả đơn hàng có nhãn xác thực.
