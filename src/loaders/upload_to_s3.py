
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import logging

import boto3
from botocore.exceptions import ClientError


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw"

BUCKET_NAME = "cdebite-raw-data-adedoyin"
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
# 3. FILE CHECKSUM
# --------------------------------------------------

def calculate_checksum(file_path):

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# --------------------------------------------------
# 4. CHECK EXISTING S3 FILE
# --------------------------------------------------

def file_exists_and_unchanged(s3_client, s3_key, checksum):

    try:
        response = s3_client.head_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
        )

        existing_checksum = response.get(
            "Metadata", {}
        ).get("sha256")

        return existing_checksum == checksum

    except ClientError as error:

        error_code = error.response["Error"]["Code"]

        if error_code in ["404", "NoSuchKey", "NotFound"]:
            return False

        raise


# --------------------------------------------------
# 5. UPLOAD PARQUET FILES
# --------------------------------------------------

def upload_files():

    s3_client = boto3.client(
        "s3",
        region_name=REGION,
    )

    uploaded = 0
    skipped = 0

    files = list(RAW_DIR.rglob("*.parquet"))

    if not files:
        raise RuntimeError("No Parquet files found to upload")

    for file_path in files:

        relative_path = file_path.relative_to(RAW_DIR)
        s3_key = relative_path.as_posix()

        checksum = calculate_checksum(file_path)

        if file_exists_and_unchanged(
            s3_client,
            s3_key,
            checksum,
        ):

            skipped += 1

            logger.info(
                "SKIPPED | Unchanged file | %s",
                s3_key,
            )

            continue

        loaded_at = datetime.now(
            timezone.utc
        ).isoformat()

        s3_client.upload_file(
            str(file_path),
            BUCKET_NAME,
            s3_key,
            ExtraArgs={
                "Metadata": {
                    "loaded_at": loaded_at,
                    "sha256": checksum,
                }
            },
        )

        uploaded += 1

        logger.info(
            "UPLOADED | %s | %s bytes | loaded_at=%s",
            s3_key,
            file_path.stat().st_size,
            loaded_at,
        )

    logger.info(
        "UPLOAD COMPLETED | Uploaded: %s | Skipped: %s | Total: %s",
        uploaded,
        skipped,
        len(files),
    )


# --------------------------------------------------
# 6. MAIN
# --------------------------------------------------

if __name__ == "__main__":
    upload_files()
