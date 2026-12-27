# Business Rules

This document defines the rules governing data eligibility, calculations, validation, and reporting for the Ukrainian Refugee Data Platform.

Each business rule (RULE-XX) references one or more business requirements (BR-XX) defined in the [Business Requirements Document](business_requirements.md#4-business-requirements).

## 1. Population and Geographical Eligibility

| ID | Business Rule | Related Requirements |
|---|---|---|
| RULE-01 | Reporting must include EU member states only. | BR-01, BR-03 |
| RULE-02 | Reporting must include only Ukrainian citizens receiving temporary protection. | BR-01 |
| RULE-03 | Initial reporting must use total age and total sex categories to prevent double-counting beneficiaries. | BR-01, BR-06 |
| RULE-04 | Published EU aggregates must be excluded from country-level aggregation and used for reconciliation when comparable. | BR-03, BR-06 |
| RULE-05 | Original source responses must be preserved to support future analysis and data verification. | BR-04, BR-06 |
| RULE-06 | The final reporting dataset must contain no more than one record per country and reporting month. | BR-01, BR-06 |

## 2. Calculation Rules

| ID | Business Rule | Related Requirements |
|---|---|---|
| RULE-07 | Absolute monthly change is calculated as the current month's beneficiary count minus the previous month's count. | BR-02 |
| RULE-08 | Percentage monthly change is calculated as ((current count - previous count) / previous count) × 100. | BR-02 |
| RULE-09 | A country's percentage share is calculated as (country count / total EU count) × 100 for the same reporting month. | BR-03 |
| RULE-10 | If the previous month's count is zero, absolute change must still be calculated when the current count is available, while percentage change must be displayed as N/A. | BR-02 |
| RULE-11 | If either month's count is missing, both monthly change metrics must be displayed as N/A. Available counts must remain visible. | BR-02, BR-06 |
| RULE-12 | EU percentage shares must be displayed as N/A if any member state's count is missing or invalid, or if the EU total is zero. | BR-03, BR-06 |
| RULE-13 | Percentages must be displayed to two decimal places. Calculations must retain full available precision until presentation. | BR-02, BR-03, BR-07 |

## 3. Data Quality Rules

| ID | Business Rule | Related Requirements |
|---|---|---|
| RULE-14 | Identical duplicate records must be flagged, with only one copy retained for reporting. | BR-06 |
| RULE-15 | Records with identical identifying dimensions but conflicting beneficiary counts must be flagged and excluded from reporting until resolved. | BR-06 |
| RULE-16 | Negative, non-numeric, or fractional beneficiary counts must be flagged and excluded from reporting. | BR-06 |
| RULE-17 | Missing beneficiary counts must be flagged and displayed as N/A. Explicitly reported zero values must be accepted. | BR-06 |
| RULE-18 | Records with invalid reporting months must be flagged and excluded. Invalid extraction month parameters must prevent execution. | BR-06 |
| RULE-19 | Monthly changes exceeding both 50% in magnitude and 1,000 beneficiaries in absolute magnitude must be flagged for review without automatic exclusion. | BR-02, BR-06 |
| RULE-20 | Calculated EU totals must be compared with published Eurostat aggregates for the same reporting month, member states, citizenship, age, sex, and unit of measurement, when available. Discrepancies must be flagged and investigated before affected EU metrics are published. | BR-03, BR-06 |
| RULE-21 | An empty source dataset must stop processing and generate an error log. | BR-05, BR-06 |

The anomaly detection thresholds in RULE-19 are provisional and subject to review based on historical data.

## 4. Reporting and Publication Rules

| ID | Business Rule | Related Requirements |
|---|---|---|
| RULE-22 | Validated statistics must be published as soon as processing is complete and within 24 hours of Eurostat's publication. If data quality issues prevent publication, affected records must be flagged and users must be informed of delays, both within 24 hours of Eurostat's publication. | BR-05, BR-06, BR-07 |
| RULE-23 | When data is incomplete, validated country-level results must remain available. Missing information must be clearly indicated and updated once available and validated. | BR-05, BR-06, BR-07 |
| RULE-24 | If a pipeline run fails, the dashboard must retain the last successfully published report and display a warning indicating that the latest update failed. | BR-05, BR-06, BR-07 |
| RULE-25 | The dashboard must display the reporting month, last successful update timestamp, and applicable data quality warnings. | BR-06, BR-07 |
| RULE-26 | Revised Eurostat figures must replace previous values in the reporting dataset after validation. Original source responses must be preserved, and affected metrics must be recalculated. | BR-02, BR-03, BR-06 |
| RULE-27 | Monthly changes must only be calculated between consecutive reporting months. If the immediately preceding month is unavailable, the current count must remain visible and monthly changes must be displayed as N/A. | BR-02, BR-06 |
| RULE-28 | Monthly data collection and consolidation must run automatically without routine manual intervention. Failures must be logged for investigation. | BR-05, BR-08 |
| RULE-29 | Initial extraction must retrieve the latest available reporting month and the immediately preceding calendar month when available. Missing reporting months must be flagged, and previously collected historical data must be retained. | BR-01, BR-02, BR-05, BR-06 |
