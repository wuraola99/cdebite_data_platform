
import os

import psycopg
from dotenv import load_dotenv

# Load credentials from the project's .env file
load_dotenv()

# Read database configuration
db_config = {
    "host": os.getenv("SUPABASE_DB_HOST"),
    "port": os.getenv("SUPABASE_DB_PORT", "5432"),
    "dbname": os.getenv("SUPABASE_DB_NAME", "postgres"),
    "user": os.getenv("SUPABASE_DB_USER"),
    "password": os.getenv("SUPABASE_DB_PASSWORD"),
    "sslmode": "require",
}

schema = os.getenv("SUPABASE_DB_SCHEMA", "cde_capstone_project")

# Check that required credentials are present
required_fields = ["host", "user", "password"]

missing_fields = [
    field for field in required_fields if not db_config[field]
]

if missing_fields:
    raise ValueError(
        f"Missing database settings in .env: {', '.join(missing_fields)}"
    )

try:
    print("Connecting to Supabase...")

    with psycopg.connect(**db_config) as conn:
        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = %s
                  AND table_type = 'BASE TABLE'
                ORDER BY table_name;
                """,
                (schema,),
            )

            tables = cur.fetchall()

            print("\nConnection successful!")
            print(f"Database: {db_config['dbname']}")
            print(f"Schema: {schema}")
            print("\nTables found:")

            for table in tables:
                print(f"- {table[0]}")

            print(f"\nTotal tables found: {len(tables)}")

except psycopg.OperationalError as error:
    print("\nDatabase connection failed.")
    print("Check your host, port, username, password and network.")
    print(f"Error: {error}")

except Exception as error:
    print(f"\nAn unexpected error occurred: {error}")
