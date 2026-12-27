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

## Implementation Status

Python extraction and automated extraction tests are complete. Cloud storage, warehouse integration, data transformation, and reporting are planned for the initial release. Airflow orchestration is planned for a subsequent release.
