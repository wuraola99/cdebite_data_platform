
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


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

SCHEMA = os.getenv(
    "SUPABASE_DB_SCHEMA",
    "cde_capstone_project",
)


# --------------------------------------------------
# 2. TIMESTAMP COLUMN QUERY
# --------------------------------------------------


QUERY = """
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = %s
AND table_name IN (
    'couriers',
    'order_items',
    'orders',
    'payments',
    'restaurants',
    'users'
)
AND (
    column_name ILIKE '%%created%%'
    OR column_name ILIKE '%%updated%%'
    OR column_name ILIKE '%%timestamp%%'
    OR column_name ILIKE '%%signup%%'
)
ORDER BY table_name, ordinal_position;
"""



# --------------------------------------------------
# 3. INSPECT DATABASE SCHEMA
# --------------------------------------------------

def inspect_schema():

    print(f"\nInspecting schema: {SCHEMA}")

    with psycopg.connect(**DB_CONFIG) as conn:

        with conn.cursor() as cursor:

            cursor.execute(QUERY, (SCHEMA,))

            rows = cursor.fetchall()

            print(f"\nTimestamp columns found: {len(rows)}\n")

            if not rows:
                print("No matching timestamp columns found.")
                return

            for row in rows:
                print(
                    f"Table: {row[0]:<15} "
                    f"Column: {row[1]:<20} "
                    f"Type: {row[2]}"
                )


# --------------------------------------------------
# 4. MAIN
# --------------------------------------------------

if __name__ == "__main__":
    inspect_schema()
