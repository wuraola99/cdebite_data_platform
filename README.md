# CDEBite – Marketing & Delivery Data Platform

## 1. Project Overview

CDEBite is an end-to-end data engineering project designed to build a centralised marketing and delivery analytics platform for a food delivery business.

The platform extracts data from multiple sources, stores raw data in Amazon S3 in Parquet format, orchestrates data pipelines using Apache Airflow, and transforms the data using dbt and Databricks.

The resulting analytical models support business reporting and decision-making across order profitability, delivery performance, marketing effectiveness, and data reliability.

## 2. Business Objectives

The platform addresses four major business questions:

1. **Order Profitability:** How much contribution does each order generate after accounting for discounts, restaurant commissions, courier costs and approved refunds?
2. **Delivery Performance:** What factors contribute to delivery delays, including restaurant preparation, courier waiting time and transit time?
3. **Marketing Effectiveness:** Which promotions are being used, how do users interact with the application, and how can campaign performance be evaluated?
4. **Data Reliability:** How can duplicate records, unmatched transactions, missing relationships and inconsistencies be identified and monitored?

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction and validation |
| PostgreSQL | Relational source database |
| Google Sheets API | Additional business datasets |
| Amazon S3 | Raw data storage |
| Apache Airflow | Workflow orchestration |
| Apache Parquet | Columnar data storage format |
| Databricks | Data processing and analytics |
| dbt Core | Data transformation and testing |
| Docker | Containerisation |
| Terraform | Infrastructure as Code |
| GitHub | Version control and CI/CD |

## 4. Data Sources

The project integrates data from three sources.

### PostgreSQL

Six source tables:

- couriers
- order_items
- orders
- payments
- restaurants
- users

### Google Sheets

Four datasets:

- Courier shifts and incentives
- Marketing campaigns and promotions
- Restaurant commission contracts
- Support refunds and disputes

### Amazon S3

Two datasets:

- app_events
- driver_gps_pings

The S3 event datasets contain October 2026 partitioned data.

### Source Data Summary

| Source | Number of datasets | Rows |
|---|---:|---:|
| PostgreSQL | 6 | 73,851 |
| Google Sheets | 4 | 4,379 |
| S3 | 2 | 157,563 |
| **Total** | **12** | **235,793** |

## 5. Architecture

The platform follows a layered data engineering architecture.

```text
 PostgreSQL       Google Sheets       Source S3
      |                 |                 |
      +-----------------+-----------------+
                       |
                       v
                Apache Airflow
                 Orchestration
                       |
                       v
                Python Extractors
                       |
                       v
               Parquet Validation
                       |
                       v
                Amazon S3
                 Raw Layer
                       |
                       | Compatible Parquet copies
                       v
             Databricks Unity Catalog
                       |
                       v
                    dbt Core
                       |
            +----------+----------+
            |          |          |
         Staging  Intermediate   Marts
                                  |
                                  v
                          Business Analytics
```

**Architecture note:** The current Airflow pipeline extracts source data, validates the resulting Parquet files and uploads raw data to Amazon S3. The Databricks dbt models currently read compatible Parquet copies stored in Unity Catalog volumes.

Automated synchronization of newly uploaded S3 files into these Unity Catalog volumes has not yet been implemented. Consequently, the Databricks transformation layer currently operates on the compatible copies already uploaded to the volumes.

## 6. Data Transformation

The dbt project uses three transformation layers.

### Staging

The staging layer standardises source data through:

- Column selection and renaming
- Data type conversion
- Trimming and standardisation
- Timestamp and date conversion
- Basic data cleaning

Twelve staging models represent the twelve source datasets.

### Intermediate

The intermediate layer combines and aggregates data for analytical use.

Models include:

- `int_order_items_aggregated`
- `int_payments_by_order`
- `int_support_by_order`
- `int_orders_enriched`
- `int_courier_daily_costs`

### Marts

The marts layer contains dimensional and fact models.

**Dimension models include:**

- `dim_customers`
- `dim_restaurants`
- `dim_couriers`
- `dim_promotions`
- `dim_date`

**Fact models include:**

- `fact_orders`
- `fact_order_items`
- `fact_order_profitability`
- `fact_delivery_performance`
- `fact_app_events`
- `fact_support_tickets`

The models use dimensional modelling principles, with defined grains and relationships between facts and dimensions.

## 7. Data Quality and Validation

Data validation is performed before raw data is uploaded to Amazon S3.

Additional dbt tests validate important analytical model constraints, including:

- Unique primary keys
- Non-null identifiers
- Fact and dimension record integrity

### Validation Results

| Validation | Result |
|---|---:|
| Total source records | 235,793 |
| Raw datasets | 12 |
| dbt models successfully built | 28 |
| dbt data-quality tests passed | 18 |
| dbt test failures | 0 |

Additional investigations identified unmatched support tickets and orders without assigned couriers. These records are retained and appropriately flagged rather than silently discarded.

## 8. Selected Business Findings

### Order Profitability

The profitability model produced the following results:

| Metric | Result |
|---|---:|
| Total orders | 15,500 |
| Total subtotal | 1,161,076.37 |
| Delivery fees | 54,089.66 |
| Discounts | 26,292.46 |
| Restaurant commission revenue | 231,993.15 |
| Approved refunds included in profitability model | 9,006.11 |
| Allocated courier costs | 298,629.40 |
| Average contribution margin per order | -3.09 |
| Negative-margin orders | 7,997 |

The results indicate that a substantial proportion of orders have negative estimated contribution margins. This highlights the importance of monitoring commission rates, courier costs, discounts and refunds.

Courier costs are estimated allocations based on available shift information and should not be interpreted as audited actual expenditure.

Contribution margin is an estimated analytical measure based on available order revenue, discounts, restaurant commissions, approved matched refunds and allocated courier costs. It should not be interpreted as statutory profit or audited financial performance.

### Delivery Performance

| Metric | Result |
|---|---:|
| Total orders | 15,500 |
| Delivered orders | 12,402 |
| Cancelled orders | 1,098 |
| Average preparation time | 4.99 minutes |
| Average courier waiting time | 17.90 minutes |
| Average transit time | 24.98 minutes |
| Average total delivery time | 47.86 minutes |

Courier waiting time represents an important area for further operational investigation.

### Marketing and Application Events

| Metric | Result |
|---|---:|
| Total application events | 77,490 |
| Unique events | 77,490 |
| Unique sessions | 15,500 |
| Unique users | 1,999 |
| Events linked to orders | 15,500 |
| Promotion codes used | 5 |

These models provide a foundation for analysing application engagement, promotion usage and customer conversion behaviour.

The current implementation establishes the application-event and promotion datasets needed for further funnel and campaign analysis. Full campaign attribution and conversion-rate analysis remain future improvements.

### Support and Refunds

| Metric | Result |
|---|---:|
| Total support tickets | 662 |
| Unique tickets | 662 |
| Tickets matched to orders | 442 |
| Unmatched tickets | 220 |
| Total refund amount | 27,133.09 |
| Approved refund amount | 13,592.46 |

Unmatched support tickets are preserved for further investigation.

**Refund reconciliation note:** The approved refund amount in the support dataset is higher than the amount included in the profitability model because some support tickets could not be matched to orders. The profitability model includes only matched refund records, while the support dataset reports all approved refunds.

## 9. Airflow Orchestration

The project uses Apache Airflow to coordinate the extraction, validation, loading and transformation workflow.

The DAG is named:

`cdebite_elt_pipeline`

Its seven tasks execute in the following order:

1. `extract_postgres`
2. `extract_s3`
3. `extract_google_sheets`
4. `validate_parquet`
5. `upload_to_s3`
6. `dbt_run`
7. `dbt_test`

The extraction tasks run before validation and upload. dbt transformations and data-quality tests execute after the upload task.

The complete seven-task DAG has been executed successfully.

## 10. CI/CD Pipeline

GitHub Actions is configured to automate code quality checks and Docker image publishing.

The workflow includes:

1. Triggering on pushes and pull requests targeting the `main` branch.
2. Checking out the repository.
3. Setting up Python.
4. Installing Ruff for Python linting.
5. Running Python code quality checks.
6. Building the Docker image after successful CI checks.
7. Publishing the image to Docker Hub using GitHub Actions secrets.

**Docker Hub image:**

`deewura/cdebite-data-platform:latest`

The workflow is configured for automated publishing. Successful execution of the GitHub Actions workflow is required to confirm that the automated CI/CD process is operational.

## 11. Project Structure

```text
cdebite-data-platform/
│
├── .github/
│   └── workflows/
│       └── ci_cd.yml
│
├── dags/
│   └── cdebite_elt_pipeline.py
│
├── src/
│   ├── extractors/
│   ├── loaders/
│   └── utils/
│
├── dbt_cdebite/
│   ├── models/
│   │   ├── staging/
│   │   ├── intermediate/
│   │   └── marts/
│   ├── macros/
│   └── dbt_project.yml
│
├── terraform/
│   ├── main.tf
│   ├── variables.tf
│   ├── versions.tf
│   └── .terraform.lock.hcl
│
├── data/                 # Local raw and generated data (not committed)
├── secrets/              # Local credentials (not committed)
├── Dockerfile
├── docker-compose.yaml
├── airflow-requirements.txt
├── requirements.txt
├── README.md
└── .gitignore
```

## 12. Running the Project

### Prerequisites

- Python
- Docker Desktop
- Terraform
- AWS credentials with appropriate permissions
- Databricks workspace and SQL Warehouse
- Google Sheets API credentials

### Start Airflow

```bash
docker compose up -d
```

### Check running containers

```bash
docker compose ps
```

### Access Airflow

Open:

`http://localhost:8081`

Locate and trigger:

`cdebite_elt_pipeline`

### Run dbt locally

Activate the Python virtual environment and ensure the Databricks profile is configured in the appropriate dbt profiles directory.

Check the connection:

```bash
dbt debug --project-dir ./dbt_cdebite --profiles-dir <profiles_directory>
```

Run transformations:

```bash
dbt run --project-dir ./dbt_cdebite --profiles-dir <profiles_directory>
```

Run data-quality tests:

```bash
dbt test --project-dir ./dbt_cdebite --profiles-dir <profiles_directory>
```

Replace `<profiles_directory>` with the location of your configured dbt profiles file.

## 13. Infrastructure and Security

Terraform is used to manage project infrastructure, including the AWS S3 storage resources and remote state configuration.

Sensitive credentials are maintained outside source code.

Do not commit:

- AWS access keys
- Databricks access tokens
- Google service-account credentials
- `.env` files
- Local dbt profiles containing secrets
- Terraform state files and backups

Use environment variables and secure credential management for deployment.

## 14. Limitations and Future Improvements

Potential improvements include:

- Automating S3-to-Databricks Unity Catalog volume synchronisation.
- Implementing incremental extraction and transformation.
- Adding more comprehensive relationship and business-rule tests.
- Building dashboards for profitability, delivery and marketing KPIs.
- Improving late-arriving event handling.
- Adding automated failure notifications.
- Expanding documentation and CI/CD deployment workflows.

## 15. Conclusion

The CDEBite data platform demonstrates the integration of multiple data sources into a centralised analytical environment.

By combining Python, AWS S3, Apache Airflow, Databricks and dbt, the project establishes a foundation for data ingestion, transformation, validation and business analytics.

The resulting analytical models provide insights into order profitability, delivery operations, marketing engagement and customer support, supporting more informed business decisions.