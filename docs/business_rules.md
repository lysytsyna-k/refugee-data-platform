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
