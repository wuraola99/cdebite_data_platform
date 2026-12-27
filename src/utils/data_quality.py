
import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv
from psycopg import sql


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "postgres"

DB_CONFIG = {
    "host": os.getenv("SUPABASE_DB_HOST"),
    "port": os.getenv("SUPABASE_DB_PORT", "5432"),
    "dbname": os.getenv("SUPABASE_DB_NAME", "postgres"),
    "user": os.getenv("SUPABASE_DB_USER"),
    "password": os.getenv("SUPABASE_DB_PASSWORD"),
    "sslmode": "require",
}

SCHEMA = os.getenv("SUPABASE_DB_SCHEMA", "cde_capstone_project")

# Table names and their primary keys
TABLES = {
    "couriers": "courier_id",
    "order_items": "order_item_id",
    "orders": "order_id",
    "payments": "payment_id",
    "restaurants": "restaurant_id",
    "users": "user_id",
}


def check_file_exists(table):
    file_path = DATA_DIR / f"{table}.parquet"
    return file_path.exists()


def check_primary_key(df, primary_key):
    null_count = int(df[primary_key].isna().sum())
    duplicate_count = int(df[primary_key].duplicated().sum())

    return null_count, duplicate_count


def check_source_count(conn, table):
    query = sql.SQL(
        "SELECT COUNT(*) FROM {}.{}"
    ).format(
        sql.Identifier(SCHEMA),
        sql.Identifier(table),
    )

    with conn.cursor() as cursor:
        cursor.execute(query)
        return cursor.fetchone()[0]


def run_quality_checks():
    print("\nCDEBITE DATA QUALITY REPORT")
    print("=" * 55)

    passed = 0
    failed = 0

    with psycopg.connect(**DB_CONFIG) as conn:
        with conn.transaction():
            conn.execute("SET TRANSACTION READ ONLY")

            for table, primary_key in TABLES.items():
                print(f"\nTABLE: {table}")
                print("-" * 40)

                file_path = DATA_DIR / f"{table}.parquet"

                if not check_file_exists(table):
                    print("FAIL: Parquet file is missing")
                    failed += 1
                    continue

                df = pd.read_parquet(file_path)

                null_count, duplicate_count = check_primary_key(
                    df, primary_key
                )

                source_count = check_source_count(conn, table)
                local_count = len(df)

                checks = {
                    "Primary key nulls": null_count == 0,
                    "Primary key duplicates": duplicate_count == 0,
                    "Source row count": local_count == source_count,
                }

                print(f"Local rows: {local_count}")
                print(f"Source rows: {source_count}")
                print(f"Null primary keys: {null_count}")
                print(f"Duplicate primary keys: {duplicate_count}")

                for check_name, result in checks.items():
                    if result:
                        print(f"PASS: {check_name}")
                        passed += 1
                    else:
                        print(f"FAIL: {check_name}")
                        failed += 1

    print("\n" + "=" * 55)
    print("QUALITY CHECK SUMMARY")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("=" * 55)


if __name__ == "__main__":
    run_quality_checks()
