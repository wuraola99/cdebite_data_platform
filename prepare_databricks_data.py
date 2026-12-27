
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parent
SOURCE_DIR = PROJECT_ROOT / "data" / "raw" / "postgres"
OUTPUT_DIR = PROJECT_ROOT / "data" / "databricks_compatible" / "postgres"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

converted_files = 0

for source_file in SOURCE_DIR.glob("*.parquet"):
    table = pq.read_table(source_file)

    for index, field in enumerate(table.schema):
        if "uuid" in str(field.type).lower():
            values = table.column(index).to_pylist()

            string_values = [
                str(value) if value is not None else None
                for value in values
            ]

            table = table.set_column(
                index,
                field.name,
                pa.array(string_values, type=pa.string())
            )

            print(f"Converted UUID column: {source_file.name} -> {field.name}")

    output_file = OUTPUT_DIR / source_file.name
    pq.write_table(table, output_file)

    converted_files += 1
    print(f"Prepared: {output_file.name}")

print(f"\nCompleted: {converted_files} PostgreSQL files prepared.")
print(f"Output folder: {OUTPUT_DIR}")
