
from datetime import datetime

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag


@dag(
    dag_id="cdebite_elt_pipeline",
    description="Extract, validate, load raw data and run dbt transformations",
    start_date=datetime(2026, 12, 14),
    schedule=None,
    catchup=False,
    tags=["cdebite", "postgres", "s3", "google_sheets", "elt", "dbt"],
)
def cdebite_elt_pipeline():

    # 1. Extract PostgreSQL data
    extract_postgres = BashOperator(
        task_id="extract_postgres",
        bash_command="python /opt/airflow/src/extractors/extract_postgres.py",
    )

    # 2. Extract S3 source data
    extract_s3 = BashOperator(
        task_id="extract_s3",
        bash_command="python /opt/airflow/src/extractors/extract_s3.py",
    )

    # 3. Extract Google Sheets data
    extract_google_sheets = BashOperator(
        task_id="extract_google_sheets",
        bash_command="python /opt/airflow/src/extractors/extract_google_sheets.py",
    )

    # 4. Validate extracted Parquet files
    validate_parquet = BashOperator(
        task_id="validate_parquet",
        bash_command="python /opt/airflow/src/utils/validate_parquet.py",
    )

    # 5. Upload validated raw data to S3
    upload_to_s3 = BashOperator(
        task_id="upload_to_s3",
        bash_command="python /opt/airflow/src/loaders/upload_to_s3.py",
    )

    # 6. Run dbt transformations
    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            "dbt run "
            "--project-dir /opt/airflow/dbt_cdebite "
            "--profiles-dir /home/airflow/.dbt"
        ),
    )

    # 7. Run dbt data quality tests
    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command=(
            "dbt test "
            "--project-dir /opt/airflow/dbt_cdebite "
            "--profiles-dir /home/airflow/.dbt"
        ),
    )

    # Pipeline dependencies
    [
        extract_postgres,
        extract_s3,
        extract_google_sheets,
    ] >> validate_parquet >> upload_to_s3 >> dbt_run >> dbt_test


cdebite_elt_pipeline()
