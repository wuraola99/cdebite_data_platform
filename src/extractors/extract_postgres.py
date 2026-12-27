
import os
import logging
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv
from psycopg import sql


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

DB_CONFIG = {
    "host": os.getenv("SUPABASE_DB_HOST"),
    "port": os.getenv("SUPABASE_DB_PORT", "5432"),
    "dbname": os.getenv("SUPABASE_DB_NAME", "postgres"),
    "user": os.getenv("SUPABASE_DB_USER"),
    "password": os.getenv("SUPABASE_DB_PASSWORD"),
    "sslmode": "require",
}

SCHEMA = os.getenv("SUPABASE_DB_SCHEMA", "cde_capstone_project")

TABLES = [
    "couriers",
    "order_items",
    "orders",
    "payments",
    "restaurants",
    "users",
]

OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "postgres"

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "postgres_extraction.log"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# 3. VALIDATE CONFIGURATION
# --------------------------------------------------

def validate_config():
    required_fields = ["host", "user", "password"]

    missing_fields = [
        field for field in required_fields
        if not DB_CONFIG[field]
    ]

    if missing_fields:
        raise ValueError(
            f"Missing database settings: {', '.join(missing_fields)}"
        )


# --------------------------------------------------
# 4. EXTRACT TABLES
# --------------------------------------------------

def extract_tables():
    validate_config()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    logger.info("Starting PostgreSQL extraction")
    logger.info("Source schema: %s", SCHEMA)

    try:
        with psycopg.connect(**DB_CONFIG) as conn:
            with conn.transaction():
                conn.execute("SET TRANSACTION READ ONLY")

                for table in TABLES:
                    logger.info("Extracting table: %s", table)

                    query = sql.SQL(
                        "SELECT * FROM {}.{}"
                    ).format(
                        sql.Identifier(SCHEMA),
                        sql.Identifier(table),
                    )

                    with conn.cursor() as cursor:
                        cursor.execute(query)
                        columns = [
                            column.name
                            for column in cursor.description
                        ]
                        records = cursor.fetchall()

                    dataframe = pd.DataFrame(
                        records,
                        columns=columns,
                    )

                    output_file = OUTPUT_DIR / f"{table}.parquet"

                    dataframe.to_parquet(
                        output_file,
                        engine="pyarrow",
                        index=False,
                    )

                    logger.info(
                        "Successfully extracted %s rows from %s",
                        len(dataframe),
                        table,
                    )

        logger.info("PostgreSQL extraction completed successfully")

    except Exception:
        logger.exception("PostgreSQL extraction failed")
        raise


if __name__ == "__main__":
    extract_tables()
