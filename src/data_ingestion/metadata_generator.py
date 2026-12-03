"""Metadata generator for Data Dictionary, Data Card, Business Feasibility, and Integration Plan."""

from __future__ import annotations

import json
import logging
from typing import Any

import pandas as pd

from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)

# Metadata mapping: (table, col) -> (description, unit, key_role, business_relevance, availability, leakage_risk, notes)
COLUMN_METADATA: dict[tuple[str, str], tuple[str, str, str, str, str, str, str]] = {
    # Orders
    ("olist_orders_dataset.csv", "order_id"): ("Mã định danh duy nhất của đơn hàng", "ID", "PK", "Khóa phân tích trung tâm", "AVAILABLE_AT_PURCHASE", "NONE", "Đơn vị quan sát chính của toàn đồ án"),
    ("olist_orders_dataset.csv", "customer_id"): ("Mã khách hàng gắn theo từng đơn hàng", "ID", "FK -> customers.customer_id", "Liên kết thông tin địa lý khách hàng", "AVAILABLE_AT_PURCHASE", "NONE", "Mỗi đơn tạo 1 customer_id riêng"),
    ("olist_orders_dataset.csv", "order_status"): ("Trạng thái cuối cùng ghi nhận của đơn hàng", "Category", "Attribute", "Phân tách đơn đã giao, đơn hủy, chưa hoàn tất", "AVAILABLE_AFTER_DELIVERY", "HIGH_FOR_EARLY_PREDICTION", "Phản ánh trạng thái sau khi xử lý/giao hoặc hủy"),
    ("olist_orders_dataset.csv", "order_purchase_timestamp"): ("Thời điểm khách hàng đặt đơn", "Timestamp", "Time Index", "Mốc chia tập Temporal Split 70/15/15 và phân tích thời gian", "AVAILABLE_AT_PURCHASE", "NONE", "Cột thời gian gốc hợp lệ cho dự báo sớm"),
    ("olist_orders_dataset.csv", "order_approved_at"): ("Thời điểm thanh toán được phê duyệt", "Timestamp", "Event Time", "Đo thời gian duyệt đơn", "AVAILABLE_AFTER_APPROVAL", "CONDITIONAL_ON_CUTOFF", "Chỉ dùng nếu cutoff >= approval"),
    ("olist_orders_dataset.csv", "order_delivered_carrier_date"): ("Thời điểm bàn giao cho đơn vị vận chuyển", "Timestamp", "Event Time", "Đo thời gian xử lý nội bộ trước giao", "AVAILABLE_AFTER_HANDOFF", "CONDITIONAL_ON_CUTOFF", "Chỉ dùng nếu cutoff >= handoff; cấm ở cutoff đặt hàng"),
    ("olist_orders_dataset.csv", "order_delivered_customer_date"): ("Thời điểm khách hàng thực nhận hàng", "Timestamp", "Event Time", "Tính độ trễ giao hàng thực tế và thời gian vận chuyển", "AVAILABLE_AFTER_DELIVERY", "CRITICAL_FOR_EARLY_PREDICTION", "Biến tương lai: cấm đưa vào mô hình dự báo sớm trước giao"),
    ("olist_orders_dataset.csv", "order_estimated_delivery_date"): ("Ngày giao hàng dự kiến hiển thị khi mua", "Timestamp", "Event Time", "Tính thời gian cam kết dự kiến và đối chiếu độ trễ", "AVAILABLE_AT_PURCHASE", "NONE", "Có sẵn tại lúc đặt hàng (promised lead time)"),

    # Order items
    ("olist_order_items_dataset.csv", "order_id"): ("Mã đơn hàng chứa mặt hàng", "ID", "PK_Part + FK -> orders.order_id", "Liên kết tổng hợp mặt hàng về cấp đơn", "AVAILABLE_AT_PURCHASE", "NONE", "Quan hệ 1-N"),
    ("olist_order_items_dataset.csv", "order_item_id"): ("Số thứ tự mặt hàng trong đơn", "Count", "PK_Part", "Đếm số lượng item trong đơn", "AVAILABLE_AT_PURCHASE", "NONE", "Kết hợp order_id tạo PK duy nhất"),
    ("olist_order_items_dataset.csv", "product_id"): ("Mã sản phẩm", "ID", "FK -> products.product_id", "Liên kết thuộc tính vật lý & danh mục", "AVAILABLE_AT_PURCHASE", "NONE", "Một đơn có thể chứa nhiều product_id"),
    ("olist_order_items_dataset.csv", "seller_id"): ("Mã người bán", "ID", "FK -> sellers.seller_id", "Đánh giá hiệu suất giao hàng theo người bán", "AVAILABLE_AT_PURCHASE", "NONE", "Thống kê lịch sử seller cần rolling/past-only ở TASK 04"),
    ("olist_order_items_dataset.csv", "shipping_limit_date"): ("Hạn chót người bán phải bàn giao cho hãng vận chuyển", "Timestamp", "Deadline", "Tính khoảng thời gian cam kết bàn giao", "AVAILABLE_AT_PURCHASE", "NONE", "Thiết lập sau khi đặt hàng/duyệt đơn"),
    ("olist_order_items_dataset.csv", "price"): ("Giá bán của từng mặt hàng", "BRL", "Numeric", "Tổng giá trị đơn hàng", "AVAILABLE_AT_PURCHASE", "NONE", "Cộng gộp theo order_id"),
    ("olist_order_items_dataset.csv", "freight_value"): ("Phí vận chuyển phân bổ cho mặt hàng", "BRL", "Numeric", "Phân tích chi phí vận chuyển và tỷ lệ phí/giá", "AVAILABLE_AT_PURCHASE", "NONE", "Cộng gộp theo order_id"),

    # Payments
    ("olist_order_payments_dataset.csv", "order_id"): ("Mã đơn hàng được thanh toán", "ID", "PK_Part + FK -> orders.order_id", "Liên kết tổng hợp thanh toán", "AVAILABLE_AT_PURCHASE", "NONE", "Quan hệ 1-N"),
    ("olist_order_payments_dataset.csv", "payment_sequential"): ("Số thứ tự giao dịch thanh toán trong đơn", "Count", "PK_Part", "Đếm số lần/phương thức thanh toán", "AVAILABLE_AT_PURCHASE", "NONE", "Kết hợp order_id tạo PK"),
    ("olist_order_payments_dataset.csv", "payment_type"): ("Phương thức thanh toán (credit_card, boleto, voucher...)", "Category", "Attribute", "Phân tích hành vi thanh toán", "AVAILABLE_AT_PURCHASE", "NONE", "Boleto có thể ảnh hưởng thời gian duyệt"),
    ("olist_order_payments_dataset.csv", "payment_installments"): ("Số kỳ trả góp", "Installments", "Numeric", "Phân tích giá trị và hình thức trả góp", "AVAILABLE_AT_PURCHASE", "NONE", "Có giá trị 0 cần kiểm tra ở TASK 02"),
    ("olist_order_payments_dataset.csv", "payment_value"): ("Số tiền của giao dịch thanh toán", "BRL", "Numeric", "Tổng giá trị thanh toán đơn hàng", "AVAILABLE_AT_PURCHASE", "NONE", "Cộng gộp theo order_id"),

    # Reviews
    ("olist_order_reviews_dataset.csv", "review_id"): ("Mã đánh giá", "ID", "Candidate PK", "Định danh bản ghi đánh giá", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_SIDE", "Có trường hợp 1 review_id gắn với nhiều order_id"),
    ("olist_order_reviews_dataset.csv", "order_id"): ("Mã đơn hàng được đánh giá", "ID", "FK -> orders.order_id", "Liên kết nhãn về đơn hàng", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_SIDE", "Có đơn hàng có >1 bản ghi đánh giá"),
    ("olist_order_reviews_dataset.csv", "review_score"): ("Điểm đánh giá 1-5 sao", "Score (1-5)", "Target Source", "Nguồn tạo target đại diện (review_score <= 2)", "AVAILABLE_AFTER_REVIEW", "TARGET_VARIABLE", "Không được dùng làm feature đầu vào"),
    ("olist_order_reviews_dataset.csv", "review_comment_title"): ("Tiêu đề bình luận của khách", "Text", "Attribute", "Không dùng làm feature dự báo sớm", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_LEAKAGE", "Sinh ra đồng thời với review_score"),
    ("olist_order_reviews_dataset.csv", "review_comment_message"): ("Nội dung bình luận của khách", "Text", "Attribute", "Chỉ phục vụ tham khảo định tính (tránh PII)", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_LEAKAGE", "Cấm dùng dự báo review_score"),
    ("olist_order_reviews_dataset.csv", "review_creation_date"): ("Ngày gửi khảo sát đánh giá", "Timestamp", "Event Time", "Xử lý chọn bản ghi khi có nhiều review", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_LEAKAGE", "Cấm dùng làm feature"),
    ("olist_order_reviews_dataset.csv", "review_answer_timestamp"): ("Thời điểm khách hàng trả lời đánh giá", "Timestamp", "Event Time", "Xác định thứ tự phản hồi đánh giá", "AVAILABLE_AFTER_REVIEW", "CRITICAL_TARGET_LEAKAGE", "Cấm dùng làm feature"),

    # Customers
    ("olist_customers_dataset.csv", "customer_id"): ("Mã khách hàng cấp đơn hàng", "ID", "PK", "Khóa nối 1-1 với bảng orders", "AVAILABLE_AT_PURCHASE", "NONE", "Duy nhất theo từng đơn"),
    ("olist_customers_dataset.csv", "customer_unique_id"): ("Mã định danh khách hàng thực tế qua nhiều đơn", "ID", "Business Key", "Nhận diện khách hàng mua lặp lại", "AVAILABLE_AT_PURCHASE", "NONE", "Thống kê lịch sử chỉ dùng dữ liệu quá khứ"),
    ("olist_customers_dataset.csv", "customer_zip_code_prefix"): ("5 chữ số đầu mã bưu chính khách hàng", "ZIP Prefix", "FK -> geolocation", "Ghép tọa độ ước tính khoảng cách", "AVAILABLE_AT_PURCHASE", "NONE", "Nối qua bảng geolocation đã tổng hợp"),
    ("olist_customers_dataset.csv", "customer_city"): ("Thành phố khách hàng", "Category", "Attribute", "Phân tích theo khu vực", "AVAILABLE_AT_PURCHASE", "NONE", "Có thể có biến thể dấu/chính tả"),
    ("olist_customers_dataset.csv", "customer_state"): ("Bang khách hàng (2 ký tự)", "Category", "Attribute", "Phân tích khu vực & tuyến bang-bang", "AVAILABLE_AT_PURCHASE", "NONE", "Biến phân tầng quan trọng"),

    # Sellers
    ("olist_sellers_dataset.csv", "seller_id"): ("Mã người bán duy nhất", "ID", "PK", "Nhóm phân tích hiệu suất người bán", "STATIC_REFERENCE", "NONE", "Duy nhất trong bảng sellers"),
    ("olist_sellers_dataset.csv", "seller_zip_code_prefix"): ("5 chữ số đầu mã bưu chính người bán", "ZIP Prefix", "FK -> geolocation", "Ghép tọa độ người bán", "STATIC_REFERENCE", "NONE", "Dùng ước tính khoảng cách đến khách"),
    ("olist_sellers_dataset.csv", "seller_city"): ("Thành phố người bán", "Category", "Attribute", "Phân tích phân bố địa lý người bán", "STATIC_REFERENCE", "NONE", "Thông tin tham chiếu"),
    ("olist_sellers_dataset.csv", "seller_state"): ("Bang người bán", "Category", "Attribute", "Xác định tuyến vận chuyển seller_state -> customer_state", "STATIC_REFERENCE", "NONE", "Thông tin tham chiếu"),

    # Products
    ("olist_products_dataset.csv", "product_id"): ("Mã sản phẩm duy nhất", "ID", "PK", "Liên kết từ order_items", "STATIC_REFERENCE", "NONE", "Duy nhất trong bảng products"),
    ("olist_products_dataset.csv", "product_category_name"): ("Tên danh mục sản phẩm (tiếng Bồ Đào Nha)", "Category", "FK -> translation", "Phân tích nhóm ngành hàng", "STATIC_REFERENCE", "NONE", "Có 610 sản phẩm thiếu danh mục"),
    ("olist_products_dataset.csv", "product_name_lenght"): ("Độ dài tên sản phẩm (giữ nguyên tên cột gốc 'lenght')", "Characters", "Numeric", "Đặc trưng mô tả sản phẩm", "STATIC_REFERENCE", "NONE", "Có thiếu tương ứng sản phẩm thiếu danh mục"),
    ("olist_products_dataset.csv", "product_description_lenght"): ("Độ dài mô tả sản phẩm", "Characters", "Numeric", "Đặc trưng mô tả sản phẩm", "STATIC_REFERENCE", "NONE", "Giữ nguyên chính tả gốc"),
    ("olist_products_dataset.csv", "product_photos_qty"): ("Số ảnh minh họa sản phẩm", "Count", "Numeric", "Đặc trưng hiển thị sản phẩm", "STATIC_REFERENCE", "NONE", "Thông tin tĩnh"),
    ("olist_products_dataset.csv", "product_weight_g"): ("Khối lượng sản phẩm", "Gram (g)", "Numeric", "Đánh giá liên hệ khối lượng với vận chuyển/giao trễ", "STATIC_REFERENCE", "NONE", "Có giá trị 0 hoặc thiếu nhẹ"),
    ("olist_products_dataset.csv", "product_length_cm"): ("Chiều dài kiện sản phẩm", "cm", "Numeric", "Tính thể tích sản phẩm", "STATIC_REFERENCE", "NONE", "Kích thước vật lý"),
    ("olist_products_dataset.csv", "product_height_cm"): ("Chiều cao kiện sản phẩm", "cm", "Numeric", "Tính thể tích sản phẩm", "STATIC_REFERENCE", "NONE", "Kích thước vật lý"),
    ("olist_products_dataset.csv", "product_width_cm"): ("Chiều rộng kiện sản phẩm", "cm", "Numeric", "Tính thể tích sản phẩm", "STATIC_REFERENCE", "NONE", "Kích thước vật lý"),

    # Geolocation
    ("olist_geolocation_dataset.csv", "geolocation_zip_code_prefix"): ("5 chữ số đầu mã bưu chính", "ZIP Prefix", "Non-unique Lookup Key", "Khóa tổng hợp tọa độ đại diện", "STATIC_REFERENCE", "NONE", "Tuyệt đối không JOIN thô"),
    ("olist_geolocation_dataset.csv", "geolocation_lat"): ("Vĩ độ", "Degrees", "Numeric", "Ước tính khoảng cách Haversine giữa người bán và khách", "STATIC_REFERENCE", "NONE", "Có điểm ngoài Brazil cần lọc trước khi lấy median"),
    ("olist_geolocation_dataset.csv", "geolocation_lng"): ("Kinh độ", "Degrees", "Numeric", "Ước tính khoảng cách Haversine giữa người bán và khách", "STATIC_REFERENCE", "NONE", "Chỉ là khoảng cách chim bay ước tính"),
    ("olist_geolocation_dataset.csv", "geolocation_city"): ("Tên thành phố theo ZIP", "Category", "Attribute", "Tham khảo địa lý", "STATIC_REFERENCE", "NONE", "Có biến thể ký tự có dấu/không dấu"),
    ("olist_geolocation_dataset.csv", "geolocation_state"): ("Tên bang theo ZIP", "Category", "Attribute", "Tham khảo địa lý", "STATIC_REFERENCE", "NONE", "Thống nhất bảng 2 ký tự"),

    # Translation
    ("product_category_name_translation.csv", "product_category_name"): ("Tên danh mục tiếng Bồ Đào Nha", "Category", "PK", "Khóa dịch danh mục", "STATIC_REFERENCE", "NONE", "71 danh mục được dịch"),
    ("product_category_name_translation.csv", "product_category_name_english"): ("Tên danh mục tiếng Anh", "Category", "Attribute", "Chuẩn hóa tên ngành hàng dễ đọc", "STATIC_REFERENCE", "NONE", "Dùng hiển thị và phân tích nhóm sản phẩm"),
}


def generate_data_dictionary(schema_df: pd.DataFrame, missing_df: pd.DataFrame) -> dict[str, Any]:
    """Generate data_dictionary.csv and data_dictionary.md covering all columns of all 9 tables."""
    configs = load_all_configs()
    metadata_dir = resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    metadata_dir.mkdir(parents=True, exist_ok=True)

    merged = schema_df.merge(
        missing_df[["Table_Name", "Column_Name", "Missing_Count", "Missing_Rate"]],
        on=["Table_Name", "Column_Name"],
        how="left",
    )

    rows = []
    for _, rec in merged.iterrows():
        t_name = rec["Table_Name"]
        c_name = rec["Column_Name"]
        meta = COLUMN_METADATA.get(
            (t_name, c_name),
            (
                "Trường dữ liệu trong bảng Olist",
                "Unknown",
                "Attribute",
                "Cần xác minh bổ sung",
                "UNKNOWN",
                "UNKNOWN",
                "Chưa có mô tả chi tiết",
            ),
        )
        desc, unit, key_role, biz_rel, avail, leak, notes = meta
        rows.append(
            {
                "Table_Name": t_name,
                "Column_Name": c_name,
                "Observed_Data_Type": rec["Observed_Data_Type"],
                "Expected_Data_Type": rec["Expected_Data_Type"],
                "Description": desc,
                "Unit": unit,
                "Nullable": bool(rec["Missing_Count"] > 0),
                "Unique_Count": int(rec["Unique_Count"]),
                "Missing_Count": int(rec["Missing_Count"]),
                "Missing_Rate": float(rec["Missing_Rate"]),
                "Key_Role": key_role,
                "Business_Relevance": biz_rel,
                "Prediction_Availability": avail,
                "Leakage_Risk": leak,
                "Notes": notes,
            }
        )

    dd_df = pd.DataFrame(rows)
    csv_path = metadata_dir / "data_dictionary.csv"
    dd_df.to_csv(csv_path, index=False, encoding="utf-8")

    # Build Markdown version
    md_lines = [
        "# DATA DICTIONARY — BRAZILIAN E-COMMERCE PUBLIC DATASET BY OLIST",
        "",
        f"- Tổng số bảng: **{dd_df['Table_Name'].nunique()}**",
        f"- Tổng số cột được kiểm kê: **{len(dd_df)}**",
        "- Lưu ý: Phân loại `Prediction_Availability` là phân loại sơ bộ phục vụ kiểm soát Data Leakage tại `TASK 04`; chưa chốt tập đặc trưng cuối cùng tại `TASK 01`.",
        "",
        "## Quy ước thời điểm xuất hiện dữ liệu",
        "1. `AVAILABLE_AT_PURCHASE`: Có tại thời điểm đặt hàng.",
        "2. `AVAILABLE_AFTER_APPROVAL`: Xuất hiện sau khi xác nhận thanh toán.",
        "3. `AVAILABLE_AFTER_HANDOFF`: Xuất hiện sau khi bàn giao vận chuyển.",
        "4. `AVAILABLE_AFTER_DELIVERY`: Chỉ xuất hiện sau khi giao hàng.",
        "5. `AVAILABLE_AFTER_REVIEW`: Chỉ xuất hiện sau khi khách hàng đánh giá.",
        "6. `STATIC_REFERENCE`: Thông tin tham chiếu tương đối ổn định.",
        "7. `UNKNOWN`: Chưa đủ căn cứ xác định.",
        "",
    ]

    for table_name, grp in dd_df.groupby("Table_Name", sort=False):
        md_lines.append(f"## Bảng `{table_name}` ({len(grp)} cột)")
        md_lines.append("")
        md_lines.append("| Column | Observed | Expected | Missing (%) | Unique | Key Role | Availability | Leakage Risk | Description |")
        md_lines.append("|---|---|---|---:|---:|---|---|---|---|")
        for _, r in grp.iterrows():
            md_lines.append(
                f"| `{r['Column_Name']}` | `{r['Observed_Data_Type']}` | `{r['Expected_Data_Type']}` | "
                f"{r['Missing_Count']:,} ({r['Missing_Rate']*100:.2f}%) | {r['Unique_Count']:,} | "
                f"{r['Key_Role']} | `{r['Prediction_Availability']}` | `{r['Leakage_Risk']}` | {r['Description']} |"
            )
        md_lines.append("")

    md_path = metadata_dir / "data_dictionary.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return {"csv_path": str(csv_path), "md_path": str(md_path), "total_columns": len(dd_df)}


def generate_data_card(
    inventory_records: list[dict[str, Any]],
    source_record: dict[str, Any],
    target_summary: dict[str, Any],
    quality_summary: dict[str, Any],
) -> str:
    """Generate comprehensive Data Card at data/metadata/data_card.md."""
    configs = load_all_configs()
    metadata_dir = resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    total_mb = sum(r["Size_MB"] for r in inventory_records)
    total_rows = sum(r["Row_Count"] for r in inventory_records)

    table_rows_md = "\n".join(
        f"| `{r['File_Name']}` | {r['Row_Count']:,} | {r['Column_Count']} | {r['Size_MB']:.2f} MB | {r['Project_Role']} |"
        for r in inventory_records
    )

    content = f"""# DATA CARD — BRAZILIAN E-COMMERCE PUBLIC DATASET BY OLIST

## A. Thông tin chung
- **Tên dataset:** {source_record.get('dataset_name')}
- **Nguồn dữ liệu chính thức:** {source_record.get('source_url')} (`{source_record.get('dataset_identifier')}`)
- **Đơn vị công bố:** {source_record.get('publisher') or 'Olist (qua Kaggle)'}
- **Giấy phép sử dụng:** {source_record.get('license') or 'Cần xác minh trực tiếp trên trang Kaggle (chưa tự suy đoán)'}
- **Mục đích ban đầu:** Bộ dữ liệu thương mại điện tử thực tế ẩn danh do Olist công bố phục vụ nghiên cứu hành vi mua sắm, vận chuyển, thanh toán và đánh giá khách hàng tại Brazil.
- **Phạm vi nghiên cứu đồ án:** Phân tích ảnh hưởng của độ trễ giao hàng và các yếu tố vận chuyển, sản phẩm, người bán, khu vực, thời gian đến tín hiệu trải nghiệm tiêu cực của khách hàng (`review_score <= 2`).
- **Khoảng thời gian thực tế (`order_purchase_timestamp`):** Từ `{target_summary['min_purchase_ts']}` đến `{target_summary['max_purchase_ts']}` (trải dài **{target_summary['monthly_coverage_months']} tháng**).
- **Phạm vi địa lý:** Brazil (khách hàng và người bán phân bố theo các bang/thành phố và mã bưu chính ZIP prefix của Brazil).
- **Quy mô dataset thực tế:** **9 bảng CSV**, tổng **{total_rows:,} bản ghi**, tổng dung lượng **{total_mb:.2f} MB** (trong đó bảng trung tâm `olist_orders_dataset.csv` có **{target_summary['total_orders']:,} đơn hàng**).

| Bảng dữ liệu | Số dòng | Số cột | Dung lượng | Vai trò trong đề tài |
|---|---:|---:|---:|---|
{table_rows_md}

## B. Đơn vị quan sát
Mỗi bảng trong hệ sinh thái Olist có mức độ chi tiết (granularity) khác nhau:
- **Cấp đơn hàng (`order_id`):** `olist_orders_dataset.csv` — mỗi dòng là 1 đơn hàng duy nhất (**đây là đơn vị phân tích cuối cùng của đồ án**).
- **Cấp mặt hàng (`order_id + order_item_id`):** `olist_order_items_dataset.csv` — 1 đơn có thể gồm nhiều mặt hàng/sản phẩm/người bán.
- **Cấp giao dịch thanh toán (`order_id + payment_sequential`):** `olist_order_payments_dataset.csv` — 1 đơn có thể tách nhiều phương thức/lần thanh toán.
- **Cấp đánh giá (`review_id` / `order_id`):** `olist_order_reviews_dataset.csv` — 1 đơn có thể có >1 bản ghi đánh giá (`{target_summary['multi_review_orders']:,}` đơn), và một số `review_id` trùng lặp giữa các đơn.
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
- **Trường hợp không ghi nhận:** Đơn hàng không có đánh giá (`{target_summary['orders_without_review']:,}` đơn) không quan sát được điểm hài lòng; các đơn bị hủy hoặc chưa giao không phản ánh đầy đủ trải nghiệm sau giao.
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
  - Đơn không có đánh giá (`{target_summary['orders_without_review']:,}` đơn): **xử lý riêng**, không tự ý điền nhãn.
  - Đơn bị hủy (`{target_summary['canceled_total']:,}` đơn): **phân tích riêng**.
- Đây là **tín hiệu trải nghiệm tiêu cực / không hài lòng**, **không phải nhãn hoàn trả thực tế**. Nghiêm cấm mô tả dataset này là bộ dữ liệu hoàn trả đơn hàng có nhãn xác thực.
"""
    card_path = metadata_dir / "data_card.md"
    card_path.write_text(content, encoding="utf-8")
    return str(card_path)


def generate_business_question_feasibility() -> str:
    """Generate business_question_feasibility.csv for TASK 01.9."""
    configs = load_all_configs()
    metadata_dir = resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    metadata_dir.mkdir(parents=True, exist_ok=True)

    rows = [
        # Time group
        ("BQ-T1", "Tháng nào có tỷ lệ giao trễ cao nhất hoặc thấp nhất?", "orders", "order_purchase_timestamp, order_delivered_customer_date, order_estimated_delivery_date, order_status", "HIGH", "Các tháng rìa (2016/09-12, 2018/09-10) có ít mẫu hoặc thiếu đơn giao hoàn tất", "Thống kê tỷ lệ giao trễ theo tháng với bộ lọc cỡ mẫu tối thiểu", "Tính is_late theo ngày lịch và nhóm theo tháng", "FEASIBLE", "Chỉ tính được trên đơn đã giao có đủ ngày giao thực tế & dự kiến", "TASK_03; TASK_10"),
        ("BQ-T2", "Tại sao tỷ lệ giao trễ giữa hai tháng thay đổi?", "orders, order_items, customers, sellers, products", "timestamps, states, product_category_name, seller_id", "HIGH", "Không có biến nguyên nhân ngoại sinh (đình công, thời tiết, hãng vận chuyển)", "Period-over-Period + Contribution Analysis theo khu vực, ngành hàng, thời gian xử lý/vận chuyển", "Phân rã đóng góp mức thay đổi (mix effect vs rate effect)", "CONDITIONALLY_FEASIBLE", "Chỉ xác định được yếu tố liên quan/đóng góp trên dữ liệu, không chứng minh được quan hệ nhân quả tuyệt đối", "TASK_03; TASK_10"),
        ("BQ-T3", "Sản lượng đơn hàng thay đổi như thế nào theo thời gian?", "orders", "order_purchase_timestamp, order_status", "FULL", "100% có order_purchase_timestamp", "Chuỗi thời gian số đơn theo tháng/tuần/ngày", "Tổng hợp theo chu kỳ thời gian", "FEASIBLE", "Các tháng rìa cần chú thích cỡ mẫu", "TASK_03; TASK_10"),
        ("BQ-T4", "Thời gian xử lý và vận chuyển thay đổi ra sao theo thời gian?", "orders", "order_purchase_timestamp, order_delivered_carrier_date, order_delivered_customer_date", "HIGH", "Thiếu ở đơn chưa giao/hủy; có một tỷ lệ nhỏ timestamp âm bất thường", "Tính phân vị (median/IQR/P90) thời gian xử lý và vận chuyển theo tháng", "Làm sạch/cô lập timestamp âm trước khi tổng hợp", "CONDITIONALLY_FEASIBLE", "Có thể bị ảnh hưởng bởi các đơn bất thường nếu không tách riêng", "TASK_02; TASK_03"),
        ("BQ-T5", "Có biến động bất thường theo thời gian hay không?", "orders", "order_purchase_timestamp, order_delivered_customer_date, order_estimated_delivery_date", "HIGH", "Một số tháng đầu/cuối mẫu nhỏ", "Kiểm soát ngưỡng thống kê / so sánh chu kỳ", "Tính chỉ số tháng và độ lệch chuẩn", "FEASIBLE", "Không phân biệt được nguyên nhân sự kiện ngoài sàn nếu thiếu dữ liệu ngoài", "TASK_03; TASK_10"),

        # Geography group
        ("BQ-G1", "Khu vực (bang/thành phố) nào có tỷ lệ giao trễ cao?", "orders, customers, sellers", "customer_state, customer_city, seller_state, timestamps", "HIGH", "100% orders khớp customers; city có thể lệch dấu chính tả", "Segment Analysis theo customer_state / seller_state", "Chuẩn hóa tên thành phố ở TASK 02", "FEASIBLE", "Bang ít đơn hàng có khoảng tin cậy rộng", "TASK_03; TASK_10"),
        ("BQ-G2", "Tuyến vận chuyển (seller_state -> customer_state) nào thường giao trễ?", "orders, order_items, sellers, customers", "seller_state, customer_state, timestamps", "HIGH", "Một số đơn đa người bán (cần quy tắc chọn/tổng hợp tuyến)", "Phân tích theo cặp tuyến seller_state -> customer_state", "Xử lý đơn nhiều seller tại TASK 02", "CONDITIONALLY_FEASIBLE", "Đơn nhiều seller có thể có >1 tuyến", "TASK_02; TASK_03; TASK_10"),
        ("BQ-G3", "Khoảng cách có liên hệ với độ trễ giao hàng không?", "orders, order_items, customers, sellers, geolocation", "lat, lng, zip_code_prefix, timestamps", "MEDIUM-HIGH", "Geolocation có N:M, điểm ngoài Brazil và một số ZIP không khớp", "Ước tính khoảng cách Haversine từ tọa độ median mỗi ZIP và kiểm định tương quan", "Lọc tọa độ ngoài Brazil và tổng hợp median lat/lng theo ZIP", "CONDITIONALLY_FEASIBLE", "Chỉ là khoảng cách đường chim bay ước lượng, không phải quãng đường vận chuyển thực tế", "TASK_02; TASK_03; TASK_10"),
        ("BQ-G4", "Cơ cấu đơn hàng theo khu vực ảnh hưởng thế nào đến biến động độ trễ?", "orders, customers", "customer_state, order_purchase_timestamp, is_late", "HIGH", "Đầy đủ ở cấp bang", "Phân tích cơ cấu tỷ trọng và đóng góp khu vực qua thời gian", "Tính tỷ trọng đơn và đóng góp tỷ lệ trễ theo bang x tháng", "FEASIBLE", "Phản ánh đóng góp thống kê, không suy diễn nhân quả", "TASK_03; TASK_10"),

        # Product & Seller group
        ("BQ-P1", "Danh mục sản phẩm nào thường giao trễ?", "orders, order_items, products, translation", "product_category_name, product_category_name_english, timestamps", "HIGH", "610 sản phẩm thiếu danh mục; đơn đa mặt hàng có thể thuộc nhiều danh mục", "Phân tích tỷ lệ trễ theo danh mục chính / danh mục đơn sản phẩm", "Quy tắc tổng hợp danh mục ở TASK 02", "CONDITIONALLY_FEASIBLE", "Đơn nhiều danh mục cần tách hoặc gắn nhóm hỗn hợp", "TASK_02; TASK_03; TASK_10"),
        ("BQ-P2", "Khối lượng và kích thước sản phẩm có liên hệ với độ trễ không?", "orders, order_items, products", "product_weight_g, product_length_cm, product_height_cm, product_width_cm, timestamps", "HIGH", "Có giá trị 0/thiếu ở một số sản phẩm; đơn nhiều item cần tổng hợp", "Phân nhóm khối lượng/thể tích và kiểm định tương quan với giao trễ", "Tổng hợp khối lượng/thể tích theo đơn và kiểm tra giá trị 0", "CONDITIONALLY_FEASIBLE", "Không biết cách đóng gói gộp thực tế của người bán", "TASK_02; TASK_03; TASK_10"),
        ("BQ-P3", "Phí vận chuyển liên quan thế nào đến hiệu suất giao hàng?", "orders, order_items", "freight_value, price, timestamps", "HIGH", "Có giao dịch freight_value=0", "So sánh tỷ lệ trễ theo phân vị phí vận chuyển và tỷ lệ phí/giá", "Cộng gộp freight_value và price theo order_id", "FEASIBLE", "Không tách được loại dịch vụ vận chuyển (nhanh/tiêu chuẩn)", "TASK_03; TASK_10"),
        ("BQ-P4", "Người bán nào thường có tỷ lệ giao trễ cao?", "orders, order_items, sellers", "seller_id, timestamps", "HIGH", "Nhiều seller có rất ít đơn hàng (nhiễu tỷ lệ)", "Phân tích hiệu suất seller kèm ngưỡng số đơn tối thiểu (n >= k)", "Lọc ngưỡng mẫu tối thiểu khi xếp hạng seller", "CONDITIONALLY_FEASIBLE", "Seller ít đơn dễ cho tỷ lệ trễ cực đoan; đặc trưng seller trong ML phải chống leakage thời gian", "TASK_03; TASK_04; TASK_10"),

        # Customer Experience group
        ("BQ-C1", "Đơn giao trễ có tỷ lệ đánh giá thấp (review_score <= 2) cao hơn không?", "orders, order_reviews", "review_score, order_delivered_customer_date, order_estimated_delivery_date", "HIGH", "Có đơn thiếu review và đơn có >1 review", "So sánh tỷ lệ review_score <= 2 giữa nhóm giao trễ và giao đúng hạn/sớm kèm kiểm định", "Chuẩn hóa multi-review về cấp order_id ở TASK 02", "FEASIBLE", "Chỉ đánh giá được trên tập đơn có review và có ngày giao; dùng target đại diện thay hoàn trả", "TASK_03; TASK_10"),
        ("BQ-C2", "Mức độ giao trễ (số ngày trễ) có liên hệ với trải nghiệm tiêu cực không?", "orders, order_reviews", "delivery_delay_days, review_score", "HIGH", "Như trên", "Phân tích tỷ lệ review_score <= 2 theo các bậc số ngày trễ/sớm", "Tạo bậc độ trễ sau khi làm sạch timestamp", "FEASIBLE", "Phản ánh tương quan hậu nghiệm; không khẳng định hoàn trả vật lý", "TASK_03; TASK_10"),
        ("BQ-C3", "Những nhóm đơn hàng nào có tín hiệu rủi ro cao và nên được CSKH ưu tiên?", "Tất cả bảng đã tích hợp", "features + predicted probability + SHAP + business rules", "HIGH", "Phụ thuộc chất lượng dữ liệu đầu vào và ngưỡng chọn trên Validation", "Segment Analysis + Risk Tiering theo xác suất dự đoán và giải thích SHAP", "Huấn luyện và hiệu chuẩn mô hình ở TASK 07–10", "CONDITIONALLY_FEASIBLE", "Ưu tiên CSKH dựa trên dự báo rủi ro trải nghiệm tiêu cực, cần giám sát sai số FN/FP", "TASK_10; TASK_11"),

        # Model group
        ("BQ-M1", "Đặc trưng nào có thể dùng dự đoán sớm và đặc trưng nào gây Data Leakage?", "Tất cả 9 bảng", "Tất cả các cột thời gian và thuộc tính", "FULL", "Đã phân loại sơ bộ 7 mốc xuất hiện trong Data Dictionary", "Kiểm soát leakage theo điểm cắt (cutoff) tại TASK 04", "Loại bỏ toàn bộ trường AVAILABLE_AFTER_DELIVERY / AVAILABLE_AFTER_REVIEW khỏi dự báo sớm", "FEASIBLE", "Độ chính xác dự báo sớm bị giới hạn nếu thiếu tín hiệu vận chuyển thực tế", "TASK_04"),
        ("BQ-M2", "Có thể phân tích lỗi mô hình theo tháng, khu vực hoặc nhóm sản phẩm không?", "orders, customers, products + predictions", "purchase_month, customer_state, product_category, y_true, y_pred", "HIGH", "Phụ thuộc tập dữ liệu có nhãn review_score", "Error Analysis theo phân khúc (FN/FP rates)", "Gắn metadata phân khúc vào tập Validation/Test", "FEASIBLE", "Không kiểm tra được lỗi trên nhóm đơn thiếu review", "TASK_09"),
        ("BQ-M3", "Có thể xây dựng chức năng dự đoán thực tế (đơn lẻ & hàng loạt CSV) từ các trường đầu vào hợp lệ không?", "Dữ liệu đầu vào tại cutoff đã chọn", "Tập đặc trưng hợp lệ chốt ở TASK 04", "HIGH", "Phải đồng bộ schema đầu vào với preprocessing pipeline", "Xây dựng Trang 04 Streamlit sử dụng 1 mô hình chính + pipeline đã fit", "Kiểm tra schema đầu vào và xuất CSV", "CONDITIONALLY_FEASIBLE", "Người dùng nhập file CSV phải cung cấp đủ các cột đặc trưng tại thời điểm cutoff", "TASK_04; TASK_11"),
    ]

    df = pd.DataFrame(
        rows,
        columns=[
            "Question_ID",
            "Business_Question",
            "Required_Tables",
            "Required_Columns",
            "Data_Availability",
            "Data_Quality",
            "Proposed_Method",
            "Required_Transformation",
            "Feasibility_Status",
            "Limitation",
            "Assigned_Task",
        ],
    )
    out_path = metadata_dir / "business_question_feasibility.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    return str(out_path)


def generate_integration_plan(target_summary: dict[str, Any], fk_rows: list[dict[str, Any]]) -> str:
    """Generate integration_plan.csv outlining the exact TASK 02 join sequence to order_id."""
    configs = load_all_configs()
    metadata_dir = resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    metadata_dir.mkdir(parents=True, exist_ok=True)
    n_orders = target_summary["total_orders"]

    plan_rows = [
        ("STEP_01", "olist_orders_dataset.csv (Base)", "olist_customers_dataset.csv", "customer_id", "left", "1:1", "validate='one_to_one'", "Không cần tổng hợp (mỗi đơn có 1 customer_id duy nhất)", "Kiểm tra không có unmatched (100% khớp)", n_orders, "LOW", "Số dòng đúng bằng tổng orders; không trùng order_id"),
        ("STEP_02", "olist_order_items_dataset.csv", "olist_products_dataset.csv + translation", "product_id -> product_category_name", "left", "N:1", "validate='many_to_one'", "Gán 'unknown' cho sản phẩm thiếu danh mục; giữ tên gốc nếu thiếu bản dịch", "Giữ bản ghi item; gắn cờ thiếu danh mục", "112,650 items", "LOW", "Số dòng items bảo toàn trước khi groupby order_id"),
        ("STEP_03", "order_items_enriched", "olist_sellers_dataset.csv", "seller_id", "left", "N:1", "validate='many_to_one'", "Gắn seller_zip_code_prefix, seller_city, seller_state cho từng item", "Kiểm tra unmatched (100% khớp)", "112,650 items", "LOW", "Số dòng items bảo toàn trước khi groupby order_id"),
        ("STEP_04", "olist_geolocation_dataset.csv (Pre-agg)", "Self-aggregation by ZIP prefix", "geolocation_zip_code_prefix", "groupby", "N:1", "Assert unique zip_prefix", "Lọc tọa độ ngoài khung Brazil; lấy median(lat), median(lng) và mode city/state theo ZIP", "Các ZIP không có trong geo giữ NaN khoảng cách + cờ missing_geo", "~19,015 unique ZIPs", "CRITICAL nếu bỏ qua bước này", "Mỗi zip_prefix tối đa 1 dòng duy nhất"),
        ("STEP_05", "orders + customers", "geolocation_agg (customer) & items_agg (với seller geo)", "order_id (và zip_prefix -> geo_agg)", "left", "1:1 sau tổng hợp", "validate='one_to_one' trên order_id", "Tổng hợp items theo order_id: n_items, n_products, n_sellers, sum(price), sum(freight_value), sum(weight/volume), quy tắc đa seller/đa danh mục được duyệt", "Đơn không có item (ví dụ đơn hủy sớm) giữ NaN/0 hợp lý kèm cờ has_items=0", n_orders, "HIGH nếu chưa groupby items", "Số dòng giữ nguyên bằng tổng orders; 0 nhân bản"),
        ("STEP_06", "orders_enriched", "payments_agg (từ olist_order_payments_dataset.csv)", "order_id", "left", "1:1 sau tổng hợp", "validate='one_to_one'", "Tổng hợp theo order_id: sum(payment_value), count(payment_sequential), max(payment_installments), danh sách/phương thức thanh toán chính", "Đơn thiếu payment giữ NaN kèm cờ has_payment=0", n_orders, "HIGH nếu chưa groupby payments", "Số dòng giữ nguyên bằng tổng orders; không mất tổng payment_value"),
        ("STEP_07", "orders_enriched", "reviews_dedup (từ olist_order_reviews_dataset.csv)", "order_id", "left", "1:1 sau xử lý multi-review", "validate='one_to_one'", "Áp dụng quy tắc duyệt của user cho đơn >1 review (giữ mới nhất / giữ đầu tiên / tách riêng đơn mâu thuẫn)", "Đơn không có review (has_review=0) tách phân tích riêng, không điền nhãn", n_orders, "MEDIUM-HIGH nếu chưa dedup reviews", "Số dòng cuối cùng đúng bằng tổng orders (tối đa 1 dòng/order_id)"),
    ]

    df = pd.DataFrame(
        plan_rows,
        columns=[
            "Step",
            "Left_Table",
            "Right_Table",
            "Join_Key",
            "Join_Type",
            "Cardinality",
            "Validate_Check",
            "Aggregation_Rule",
            "Unmatched_Key_Handling",
            "Expected_Row_Count",
            "Row_Multiplication_Risk",
            "Acceptance_Criteria",
        ],
    )
    out_path = metadata_dir / "integration_plan.csv"
    df.to_csv(out_path, index=False, encoding="utf-8")
    return str(out_path)
