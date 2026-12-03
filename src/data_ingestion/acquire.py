"""Dataset acquisition module for the Olist Brazilian E-Commerce dataset."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import kagglehub

from src.utils.config_loader import load_all_configs
from src.utils.paths import resolve_project_path

LOGGER = logging.getLogger(__name__)

DATASET_HANDLE = "olistbr/brazilian-ecommerce"
SOURCE_URL = "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"

EXPECTED_OLIST_FILES = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_products_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv",
]


def get_raw_data_dir() -> Path:
    """Resolve the raw data directory from central project configuration."""
    configs = load_all_configs()
    return resolve_project_path(configs["project"]["dataset"]["raw_data_path"])


def check_existing_raw_files(raw_dir: Path | None = None) -> dict[str, Any]:
    """Check which expected Olist CSV files currently exist in raw_data."""
    target_dir = raw_dir or get_raw_data_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    present = sorted(p.name for p in target_dir.glob("*.csv") if p.is_file())
    missing = [name for name in EXPECTED_OLIST_FILES if name not in present]
    extra = [name for name in present if name not in EXPECTED_OLIST_FILES]
    return {
        "raw_dir": str(target_dir),
        "present_csvs": present,
        "missing_expected_csvs": missing,
        "extra_csvs": extra,
        "all_expected_present": len(missing) == 0,
    }


def _fetch_official_metadata() -> dict[str, Any]:
    """Attempt to retrieve official dataset metadata from KaggleHub/Kaggle API."""
    meta: dict[str, Any] = {
        "dataset_version": None,
        "license": None,
        "creator_or_publisher": None,
        "metadata_verification_status": "UNVERIFIED",
        "metadata_notes": "",
    }
    try:
        from kagglesdk import KaggleClient
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest

        client = KaggleClient()
        owner_slug, dataset_slug = DATASET_HANDLE.split("/", 1)
        request = ApiGetDatasetRequest()
        request.owner_slug = owner_slug
        request.dataset_slug = dataset_slug
        resp = client.datasets.dataset_api_client.get_dataset(request)
        meta["dataset_version"] = getattr(resp, "current_version_number", None)
        meta["license"] = getattr(resp, "license_name", None)
        meta["creator_or_publisher"] = getattr(resp, "creator_name", None) or getattr(
            resp, "owner_name", None
        )
        meta["metadata_verification_status"] = "VERIFIED_VIA_KAGGLE_SDK"
        meta["metadata_notes"] = "Retrieved directly from official Kaggle dataset API."
    except Exception as exc:
        meta["metadata_notes"] = f"Could not verify extended metadata via Kaggle SDK: {exc}"
    return meta


def acquire_olist_dataset(force_download: bool = False) -> dict[str, Any]:
    """Acquire Olist CSV files into data/raw_data/ without overwriting valid data."""
    raw_dir = get_raw_data_dir()
    status_before = check_existing_raw_files(raw_dir)
    method = "already_present_verified"
    acquired_at = datetime.now(timezone.utc).astimezone().isoformat()

    if not status_before["all_expected_present"] or force_download:
        LOGGER.info("Downloading dataset %s into %s via kagglehub...", DATASET_HANDLE, raw_dir)
        downloaded_path = Path(
            kagglehub.dataset_download(
                DATASET_HANDLE,
                force_download=force_download,
                output_dir=str(raw_dir),
            )
        )
        method = "kagglehub.dataset_download (output_dir)"
        LOGGER.info("Download completed at %s", downloaded_path)
    else:
        LOGGER.info("All 9 expected Olist CSV files already present in %s; skipping download.", raw_dir)

    status_after = check_existing_raw_files(raw_dir)
    if not status_after["all_expected_present"]:
        raise FileNotFoundError(
            f"Missing expected Olist files after acquisition: {status_after['missing_expected_csvs']}"
        )

    official_meta = _fetch_official_metadata()
    source_record = {
        "dataset_name": "Brazilian E-Commerce Public Dataset by Olist",
        "dataset_identifier": DATASET_HANDLE,
        "source_url": SOURCE_URL,
        "dataset_version": official_meta["dataset_version"],
        "acquisition_timestamp": acquired_at,
        "download_method": method,
        "license": official_meta["license"],
        "publisher": official_meta["creator_or_publisher"],
        "metadata_verification_status": official_meta["metadata_verification_status"],
        "files": status_after["present_csvs"],
        "extra_files": status_after["extra_csvs"],
        "limitations_or_unverified": (
            official_meta["metadata_notes"]
            if official_meta["metadata_verification_status"] != "VERIFIED_VIA_KAGGLE_SDK"
            else "Không có nhãn hoàn trả trực tiếp; một số trường văn bản/tọa độ cần kiểm toán chất lượng."
        ),
    }

    metadata_dir = resolve_project_path(load_all_configs()["project"]["paths"]["metadata_dir"])
    metadata_dir.mkdir(parents=True, exist_ok=True)
    source_json_path = metadata_dir / "dataset_source.json"
    with source_json_path.open("w", encoding="utf-8") as handle:
        json.dump(source_record, handle, ensure_ascii=False, indent=2)

    return {
        "raw_dir": str(raw_dir),
        "source_json_path": str(source_json_path),
        "status_before": status_before,
        "status_after": status_after,
        "source_record": source_record,
    }


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    result = acquire_olist_dataset()
    print(json.dumps(result["source_record"], ensure_ascii=False, indent=2))
