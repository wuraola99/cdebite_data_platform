
from pathlib import Path
import logging
import sys

import pandas as pd


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = Path("/opt/airflow/raw")

DATASETS = {
    "PostgreSQL": {
        "couriers": [RAW_DIR / "postgres" / "couriers.parquet"],
        "order_items": [RAW_DIR / "postgres" / "order_items.parquet"],
        "orders": [RAW_DIR / "postgres" / "orders.parquet"],
        "payments": [RAW_DIR / "postgres" / "payments.parquet"],
        "restaurants": [RAW_DIR / "postgres" / "restaurants.parquet"],
        "users": [RAW_DIR / "postgres" / "users.parquet"],
    },

    "Google Sheets": {
        "courier_shifts_incentives": [
            RAW_DIR / "google_sheets" / "courier_shifts_incentives.parquet"
        ],
        "marketing_campaigns_promos": [
            RAW_DIR / "google_sheets" / "marketing_campaigns_promos.parquet"
        ],
        "restaurant_commission_contracts": [
            RAW_DIR / "google_sheets" / "restaurant_commission_contracts.parquet"
        ],
        "support_refunds_disputes": [
            RAW_DIR / "google_sheets" / "support_refunds_disputes.parquet"
        ],
    },

    "S3": {
        "app_events": list(
            (RAW_DIR / "s3" / "app_events").rglob("*.parquet")
        ),
        "driver_gps_pings": list(
            (RAW_DIR / "s3" / "driver_gps_pings").rglob("*.parquet")
        ),
    },
}


# --------------------------------------------------
# 2. LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. VALIDATE DATASETS
# --------------------------------------------------

def validate_dataset(dataset_name, files):

    if not files:
        logger.error("FAILED | %s | No Parquet files found", dataset_name)
        return False, 0, 0

    total_rows = 0
    total_size = 0
    expected_columns = None

    logger.info("Checking dataset: %s", dataset_name)

    for file_path in sorted(files):

        try:
            if not file_path.exists():
                raise FileNotFoundError(file_path)

            dataframe = pd.read_parquet(file_path)

            if len(dataframe.columns) == 0:
                raise ValueError("Parquet file contains no columns")

            current_columns = list(dataframe.columns)

            if expected_columns is None:
                expected_columns = current_columns
            elif current_columns != expected_columns:
                raise ValueError("Column schema differs between files")

            rows = len(dataframe)
            file_size = file_path.stat().st_size

            total_rows += rows
            total_size += file_size

            logger.info(
                "VALID | %s | Rows: %s | Columns: %s",
                file_path.name,
                rows,
                len(dataframe.columns),
            )

        except Exception:
            logger.exception("INVALID | %s", file_path)
            return False, total_rows, len(files)

    logger.info(
        "DATASET COMPLETE | %s | Files: %s | Rows: %s | Size: %s bytes",
        dataset_name,
        len(files),
        total_rows,
        total_size,
    )

    return True, total_rows, len(files)


# --------------------------------------------------
# 4. MAIN VALIDATION
# --------------------------------------------------

def main():

    logger.info("=" * 60)
    logger.info("STARTING RAW PARQUET VALIDATION")
    logger.info("=" * 60)

    successful_datasets = 0
    failed_datasets = 0
    total_rows = 0
    total_files = 0

    for source, datasets in DATASETS.items():

        logger.info("SOURCE: %s", source)

        for dataset_name, files in datasets.items():

            is_valid, rows, file_count = validate_dataset(
                dataset_name,
                files,
            )

            total_rows += rows
            total_files += file_count

            if is_valid:
                successful_datasets += 1
            else:
                failed_datasets += 1

    logger.info("=" * 60)
    logger.info("VALIDATION SUMMARY")
    logger.info("Successful datasets: %s", successful_datasets)
    logger.info("Failed datasets: %s", failed_datasets)
    logger.info("Total Parquet files: %s", total_files)
    logger.info("Total rows: %s", total_rows)
    logger.info("=" * 60)

    if failed_datasets > 0:
        logger.error("PARQUET VALIDATION FAILED")
        sys.exit(1)

    logger.info("ALL DATASETS PASSED VALIDATION")


if __name__ == "__main__":
    main()
