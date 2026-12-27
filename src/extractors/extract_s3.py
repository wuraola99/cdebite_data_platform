from pathlib import Path
import logging

import boto3


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "s3"

BUCKET_NAME = "cde-capstone-project"
S3_PREFIX = "cdebite/"

DATASETS = [
    "app_events",
    "driver_gps_pings",
]

REGION = "eu-central-1"


# --------------------------------------------------
# 2. LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. EXTRACT DATA FROM S3
# --------------------------------------------------

def extract_dataset(s3_client, dataset):

    prefix = f"{S3_PREFIX}{dataset}/"
    destination = RAW_DIR / dataset

    destination.mkdir(parents=True, exist_ok=True)

    paginator = s3_client.get_paginator("list_objects_v2")

    downloaded = 0

    for page in paginator.paginate(
        Bucket=BUCKET_NAME,
        Prefix=prefix,
    ):

        for obj in page.get("Contents", []):

            key = obj["Key"]

            if not key.endswith(".parquet"):
                continue

            relative_path = key[len(prefix):]
            local_path = destination / relative_path

            local_path.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            s3_client.download_file(
                BUCKET_NAME,
                key,
                str(local_path),
            )

            downloaded += 1

            logger.info(
                "DOWNLOADED | %s | %s bytes",
                key,
                obj["Size"],
            )

    if downloaded == 0:
        raise RuntimeError(
            f"No Parquet files found for {dataset}"
        )

    logger.info(
        "DATASET COMPLETE | %s | Files: %s",
        dataset,
        downloaded,
    )


# --------------------------------------------------
# 4. MAIN
# --------------------------------------------------

def main():

    logger.info("STARTING S3 EXTRACTION")

    s3_client = boto3.client(
        "s3",
        region_name=REGION,
    )

    for dataset in DATASETS:
        extract_dataset(s3_client, dataset)

    logger.info("S3 EXTRACTION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()