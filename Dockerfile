
FROM apache/airflow:3.4.1

USER airflow

# Install project dependencies
COPY --chown=airflow:root airflow-requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt

# Copy the Airflow DAG
COPY --chown=airflow:root dags/ /opt/airflow/dags/

# Copy Python project code
COPY --chown=airflow:root src/ /opt/airflow/src/


# Copy dbt project
COPY --chown=airflow:root dbt_cdebite/ /opt/airflow/dbt_cdebite/

# Copy supporting Python scripts
COPY --chown=airflow:root prepare_databricks_data.py /opt/airflow/
COPY --chown=airflow:root upload_to_databricks.py /opt/airflow/

USER airflow
