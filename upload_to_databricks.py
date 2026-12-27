
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from databricks.sdk import WorkspaceClient

# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw" / "s3"

VOLUME_PATH = "/Volumes/cdebite/raw/raw_files/databricks_compatible/s3"

# Load credentials from the project's .env file
load_dotenv(PROJECT_ROOT / ".env")

HOST = os.getenv("DATABRICKS_HOST")
TOKEN = os.getenv("DATABRICKS_TOKEN")


def main():
    if not HOST or not TOKEN:
        raise ValueError(
            "DATABRICKS_HOST or DATABRICKS_TOKEN is missing from .env"
        )

    if not RAW_DATA_DIR.exists():
        raise FileNotFoundError(f"Raw data folder not found: {RAW_DATA_DIR}")

    files = sorted(RAW_DATA_DIR.rglob("*.parquet"))

    if not files:
        print("No Parquet files found.")
        return

    total_bytes = sum(file.stat().st_size for file in files)

    print(f"Found {len(files)} Parquet files.")
    print(f"Total size: {total_bytes / (1024 * 1024):.2f} MB")
    print(f"Destination: {VOLUME_PATH}")

    # Dry-run by default
    if "--upload" not in sys.argv:
        print("\nDRY RUN: No files uploaded.")
        print("Run with --upload when ready to transfer.")
        return

    workspace = WorkspaceClient(host=HOST, token=TOKEN)

    uploaded = 0

    for local_file in files:
        relative_path = local_file.relative_to(RAW_DATA_DIR)
        destination = f"{VOLUME_PATH}/{relative_path.as_posix()}"

        # Create the destination folder if necessary
        parent_folder = destination.rsplit("/", 1)[0]
        workspace.files.create_directory(parent_folder)

        workspace.files.upload_from(
            file_path=destination,
            source_path=str(local_file),
            overwrite=True,
        )

        uploaded += 1
        print(f"[{uploaded}/{len(files)}] Uploaded: {relative_path}")

    print("\nUpload completed!")
    print(f"Files uploaded: {uploaded}")
    print(f"Destination: {VOLUME_PATH}")


if __name__ == "__main__":
    main()
