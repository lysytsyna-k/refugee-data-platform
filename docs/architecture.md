# System Architecture

The Ukrainian Refugee Data Platform is designed to collect, store, transform, and report monthly statistics on Ukrainian temporary protection beneficiaries across EU member states.

## Architecture Overview

![System Architecture](diagrams/system_architecture.png)

[Editable diagram](diagrams/system_architecture.drawio)

## System Components

| Component | Responsibility |
|---|---|
| Eurostat API | Provides monthly temporary protection statistics. |
| Python | Extracts data, validates API responses, and handles request failures. |
| Amazon S3 | Stores raw JSON files and preserves historical source data. |
| Snowflake | Stores raw and transformed data for analysis. |
| dbt | Applies business rules, transforms data, and performs data quality checks. |
| Power BI | Presents population statistics and monthly trends through interactive reports. |
| Apache Airflow | Schedules and coordinates pipeline execution. |

## Data Flow

Python retrieves monthly statistics from the Eurostat API and validates the response structure. Raw JSON files are stored in Amazon S3 and loaded into Snowflake raw tables using COPY INTO. dbt transforms the data into analytics tables and applies the business rules defined in the [Business Rules Document](business_rules.md). Power BI retrieves the transformed data for reporting.

Apache Airflow will coordinate monthly execution, ensuring that each stage runs only after its dependencies have completed successfully.

## Data Validation and Error Handling

| Stage | Validation | Failure Handling |
|---|---|---|
| Extraction | Verify API responses, required fields, and reporting periods. | Retry temporary failures, log errors, and stop extraction if all attempts fail. |
| Storage and loading | Verify file availability and successful loading into Snowflake. | Log failures and prevent downstream processing of affected files. |
| Transformation | Check for duplicates, missing values, invalid counts, and inconsistent aggregates. | Flag affected records for review and exclude invalid values from reporting. |
| Reporting | Verify reporting periods, data completeness, and calculated metrics. | Display applicable warnings, withhold unreliable metrics, and retain the last successfully published report if an update fails. |

These controls describe the intended behavior of the target architecture. Implementation status is documented below.

## Implementation Status

Python extraction and automated extraction tests are complete. Cloud storage, warehouse integration, data transformation, and reporting are planned for the initial release. Airflow orchestration is planned for a subsequent release.
