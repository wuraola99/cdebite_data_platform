
import os
import logging
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "google_sheets"
CREDENTIALS_FILE = PROJECT_ROOT / "secrets" / "google-sheets-service-account.json"

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")

# Google Sheets read-only permission
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

# Source spreadsheets
SPREADSHEETS = {
    "courier_shifts_incentives": os.getenv("COURIER_SHIFTS_SHEET_ID"),
    "marketing_campaigns_promos": os.getenv("MARKETING_CAMPAIGNS_SHEET_ID"),
    "restaurant_commission_contracts": os.getenv("RESTAURANT_CONTRACTS_SHEET_ID"),
    "support_refunds_disputes": os.getenv("SUPPORT_REFUNDS_SHEET_ID"),
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(PROJECT_ROOT / "logs" / "google_sheets_extraction.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


def get_sheets_service():
    """Authenticate using the Google service account."""
    credentials = service_account.Credentials.from_service_account_file(
        str(CREDENTIALS_FILE),
        scopes=SCOPES,
    )

    return build("sheets", "v4", credentials=credentials)


def extract_sheet(service, table_name, spreadsheet_id):
    """Extract one Google Sheet and save it as Parquet."""
    if not spreadsheet_id:
        raise ValueError(f"Missing spreadsheet ID for {table_name}")

    result = (
        service.spreadsheets()
        .values()
        .get(
            spreadsheetId=spreadsheet_id,
            range="'Sheet1'!A:ZZ",
        )
        .execute()
    )

    rows = result.get("values", [])

    if not rows:
        raise ValueError(f"No data found in {table_name}")

    headers = rows[0]
    data = rows[1:]

    # Normalise rows in case some have fewer cells than others
    normalised_data = [
        row + [""] * (len(headers) - len(row))
        for row in data
    ]

    df = pd.DataFrame(normalised_data, columns=headers)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"{table_name}.parquet"
    df.to_parquet(output_file, index=False)

    logger.info(
        "Extracted %s: %s rows, %s columns",
        table_name,
        len(df),
        len(df.columns),
    )

    return df


def main():
    # Check credentials
    if not CREDENTIALS_FILE.exists():
        raise FileNotFoundError(
            f"Google credentials not found: {CREDENTIALS_FILE}"
        )

    # Check spreadsheet IDs
    missing_ids = [
        name for name, sheet_id in SPREADSHEETS.items()
        if not sheet_id
    ]

    if missing_ids:
        raise ValueError(
            f"Missing spreadsheet IDs in .env: {missing_ids}"
        )

    # Create output and logs directories
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECT_ROOT / "logs").mkdir(parents=True, exist_ok=True)

    service = get_sheets_service()

    for table_name, spreadsheet_id in SPREADSHEETS.items():
        extract_sheet(service, table_name, spreadsheet_id)

    logger.info("Google Sheets extraction completed successfully.")


if __name__ == "__main__":
    main()
