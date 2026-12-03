"""Dataset inventory and file integrity auditing for TASK 01.2."""

from __future__ import annotations

import csv
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.data_ingestion.acquire import EXPECTED_OLIST_FILES, SOURCE_URL
from src.utils.config_loader import load_all_configs
from src.utils.paths import get_project_root, resolve_project_path

LOGGER = logging.getLogger(__name__)

TABLE_ROLES: dict[str, str] = {
    "olist_orders_dataset.csv": "Bảng trung tâm cấp đơn hàng (order_id): trạng thái và 5 mốc thời gian đặt/duyệt/giao.",
    "olist_order_items_dataset.csv": "Chi tiết mặt hàng trong đơn (1-N): giá sản phẩm, phí vận chuyển, seller_id, product_id.",
    "olist_order_payments_dataset.csv": "Giao dịch thanh toán theo đơn (1-N): phương thức, số kỳ trả góp, giá trị thanh toán.",
    "olist_order_reviews_dataset.csv": "Đánh giá của khách hàng (1-N theo order_id): nguồn xây dựng target đại diện review_score <= 2.",
    "olist_customers_dataset.csv": "Thông tin khách hàng theo đơn (customer_id) và khách hàng duy nhất (customer_unique_id), mã ZIP/bang/thành phố.",
    "olist_sellers_dataset.csv": "Thông tin người bán (seller_id), mã ZIP/bang/thành phố phục vụ phân tích tuyến vận chuyển.",
    "olist_products_dataset.csv": "Thuộc tính sản phẩm (product_id): danh mục tiếng Bồ Đào Nha, kích thước, khối lượng.",
    "olist_geolocation_dataset.csv": "Bảng tham chiếu tọa độ địa lý (lat/lng) theo ZIP prefix (1-N), phục vụ ước lượng khoảng cách.",
    "product_category_name_translation.csv": "Bảng ánh xạ tên danh mục sản phẩm từ tiếng Bồ Đào Nha sang tiếng Anh.",
}


def compute_sha256(file_path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute SHA-256 hex digest of a file using streaming chunks."""
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def detect_encoding_and_delimiter(file_path: Path) -> tuple[str, str]:
    """Detect file encoding and CSV delimiter conservatively."""
    raw_bytes = file_path.read_bytes()[:65536]
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    else:
        try:
            raw_bytes.decode("utf-8")
            encoding = "utf-8"
        except UnicodeDecodeError:
            encoding = "latin-1"

    sample_text = raw_bytes.decode(encoding, errors="replace")
    try:
        dialect = csv.Sniffer().sniff(sample_text, delimiters=",;\t|")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","
    return encoding, delimiter


def inspect_csv_structure(file_path: Path, encoding: str, delimiter: str) -> dict[str, Any]:
    """Stream CSV rows to count exact records and detect malformed rows or duplicate headers."""
    row_count = 0
    malformed_rows = 0
    with file_path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        header = next(reader, [])
        expected_cols = len(header)
        for row in reader:
            row_count += 1
            if len(row) != expected_cols:
                malformed_rows += 1

    duplicate_cols = sorted({col for col in header if header.count(col) > 1})
    return {
        "header": header,
        "column_count": expected_cols,
        "row_count": row_count,
        "malformed_rows": malformed_rows,
        "duplicate_column_names": duplicate_cols,
    }


def run_inventory_audit(
    audit_tables_dir: Path | None = None,
    metadata_dir: Path | None = None,
) -> dict[str, Any]:
    """Audit all raw CSV files and write manifest and dataset inventory tables."""
    configs = load_all_configs()
    project_root = get_project_root()
    raw_dir = resolve_project_path(configs["project"]["dataset"]["raw_data_path"])
    metadata_dir = metadata_dir or resolve_project_path(configs["project"]["paths"]["metadata_dir"])
    audit_tables_dir = audit_tables_dir or (resolve_project_path(configs["project"]["paths"]["tables_dir"]) / "data_audit")
    metadata_dir.mkdir(parents=True, exist_ok=True)
    audit_tables_dir.mkdir(parents=True, exist_ok=True)

    source_json_path = resolve_project_path(configs["project"]["paths"]["metadata_dir"]) / "dataset_source.json"
    acquisition_date = datetime.now(timezone.utc).astimezone().isoformat()
    if source_json_path.exists():
        with source_json_path.open("r", encoding="utf-8") as handle:
            src_meta = json.load(handle)
            acquisition_date = src_meta.get("acquisition_timestamp", acquisition_date)

    csv_files = sorted(raw_dir.glob("*.csv"))
    manifest_rows: list[dict[str, Any]] = []
    inventory_rows: list[dict[str, Any]] = []

    for csv_path in csv_files:
        size_bytes = csv_path.stat().st_size
        size_mb = round(size_bytes / (1024 * 1024), 4)
        sha256_hex = compute_sha256(csv_path)
        encoding, delimiter = detect_encoding_and_delimiter(csv_path)

        readable = True
        read_error = ""
        struct_info: dict[str, Any] = {
            "header": [],
            "column_count": 0,
            "row_count": 0,
            "malformed_rows": 0,
            "duplicate_column_names": [],
        }
        dtypes_str = ""
        pandas_rows = 0

        try:
            struct_info = inspect_csv_structure(csv_path, encoding, delimiter)
            df_sample = pd.read_csv(csv_path, encoding=encoding, sep=delimiter, low_memory=False)
            pandas_rows = len(df_sample)
            dtypes_str = "; ".join(f"{col}: {dtype}" for col, dtype in df_sample.dtypes.items())
            if pandas_rows != struct_info["row_count"]:
                read_error = (
                    f"Row count mismatch between csv.reader ({struct_info['row_count']}) "
                    f"and pandas ({pandas_rows})"
                )
            del df_sample
        except Exception as exc:
            readable = False
            read_error = str(exc)

        rel_path = csv_path.relative_to(project_root).as_posix()
        status = "VALID" if readable and struct_info["malformed_rows"] == 0 else "WARNING"
        if not readable:
            status = "READ_ERROR"

        manifest_rows.append(
            {
                "File_Name": csv_path.name,
                "Relative_Path": rel_path,
                "Size_Bytes": size_bytes,
                "Row_Count": struct_info["row_count"],
                "Column_Count": struct_info["column_count"],
                "Encoding": encoding,
                "Delimiter": delimiter,
                "SHA256": sha256_hex,
                "Source_URL": SOURCE_URL,
                "Acquisition_Date": acquisition_date,
                "Status": status,
            }
        )
        inventory_rows.append(
            {
                "File_Name": csv_path.name,
                "Relative_Path": rel_path,
                "In_Expected_9_Tables": csv_path.name in EXPECTED_OLIST_FILES,
                "Size_Bytes": size_bytes,
                "Size_MB": size_mb,
                "SHA256": sha256_hex,
                "Encoding": encoding,
                "Delimiter": delimiter,
                "Row_Count": struct_info["row_count"],
                "Pandas_Row_Count": pandas_rows,
                "Column_Count": struct_info["column_count"],
                "Columns_List": ", ".join(struct_info["header"]),
                "Observed_Dtypes": dtypes_str,
                "Readable": readable,
                "Malformed_Rows": struct_info["malformed_rows"],
                "Duplicate_Column_Names": ", ".join(struct_info["duplicate_column_names"]),
                "Project_Role": TABLE_ROLES.get(csv_path.name, "Tệp bổ sung ngoài 9 bảng dự kiến"),
                "Status": status,
                "Notes": read_error,
            }
        )

    manifest_df = pd.DataFrame(manifest_rows)
    inventory_df = pd.DataFrame(inventory_rows)

    manifest_path = metadata_dir / "raw_data_manifest.csv"
    inventory_path = audit_tables_dir / "dataset_inventory.csv"
    manifest_df.to_csv(manifest_path, index=False, encoding="utf-8")
    inventory_df.to_csv(inventory_path, index=False, encoding="utf-8")

    LOGGER.info("Saved manifest (%d files) to %s", len(manifest_df), manifest_path)
    return {
        "manifest_path": str(manifest_path),
        "inventory_path": str(inventory_path),
        "file_count": len(manifest_df),
        "total_size_bytes": int(manifest_df["Size_Bytes"].sum()) if not manifest_df.empty else 0,
        "manifest_records": manifest_rows,
        "inventory_records": inventory_rows,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    res = run_inventory_audit()
    print(f"Audited {res['file_count']} files, total bytes: {res['total_size_bytes']}")
