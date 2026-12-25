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
