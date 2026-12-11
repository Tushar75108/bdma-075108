# ProcureIQ | Phase 1 raw data quality audit

**Status:** Profiling complete; cleaning and database import not performed.

## Provenance and reproducibility

- `contract_awards_in_investment_project_financing_since_fy_2020_12-10-2026 (1).csv` — 117180774 bytes; SHA-256 `b579acbcf44c9e5a586e4f944c93e6a96a16fbe5d3358cac6bc6e66a43a1aedb`

- `contract_awards_in_investment_project_financing_with_indian_suppliers_12-10-2026.csv` — 13758984 bytes; SHA-256 `52b9702d03532b352a169c1e00e4d3f6c031956d0fa3567d4751241cf3865209`

- `all.xlsx` — 18444444 bytes; SHA-256 `916d710e1014db594cc6c9be409d2a381e5ef31d6f74e4c6709be057b41f3250`

Blank means empty or whitespace-only; textual sentinel values are not automatically null. Exact duplicates compare raw cell text. Workbook title/header rows excluded; project master has an extra machine-header row. Monetary totals use Decimal, with no rounding before summation. IDs kept as strings.

## Dataset dimensions

| Dataset | Rows | Columns | Exact duplicate rows (extra) |
| --- | --- | --- | --- |
| global_awards | 301238 | 21 | 0 |
| indian_awards | 36051 | 20 | 0 |
| World Bank Projects | 28289 | 25 | 0 |
| Themes | 222697 | 7 | 2730 |
| Sectors | 57995 | 4 | 0 |
| GEO Locations | 84495 | 9 | 135 |
| Financers | 32369 | 7 | 1 |

## Award coverage and amounts

### global_awards

Allocated USD total: **140,560,379,072.53**. Signing date range: 2019-07-01 00:00:00 to 2026-12-07 00:00:00.

| Fiscal year | Rows |
| --- | --- |
| 2020 | 35077 |
| 2021 | 44974 |
| 2022 | 40944 |
| 2023 | 43855 |
| 2024 | 46214 |
| 2025 | 46297 |
| 2026 | 35983 |
| 2027 | 7894 |

Numeric amount quantiles (USD; approximate floating-point quantiles, not totals): {0.5: 34036.69, 0.95: 1349882.660999996, 0.99: 7562304.166200021, 1.0: 553067459.92}

### indian_awards

Allocated USD total: **11,474,043,825.78**. Signing date range: 2019-07-01 00:00:00 to 2026-11-30 00:00:00.

| Fiscal year | Rows |
| --- | --- |
| 2020 | 5085 |
| 2021 | 6970 |
| 2022 | 5544 |
| 2023 | 5514 |
| 2024 | 5076 |
| 2025 | 4720 |
| 2026 | 2980 |
| 2027 | 162 |

Numeric amount quantiles (USD; approximate floating-point quantiles, not totals): {0.5: 5539.63, 0.95: 805646.835, 0.99: 5007097.63, 1.0: 210130625.23}

## Missing values (nonzero only)

| dataset | column | rows | blank_count | blank_pct | distinct_nonblank |
| --- | --- | --- | --- | --- | --- |
| global_awards | borrower_country_code | 301238 | 10337 | 3.431506 | 146 |
| global_awards | project_global_practice | 301238 | 32613 | 10.826323 | 243 |
| global_awards | contract_description | 301238 | 350 | 0.116187 | 262405 |
| global_awards | supplier_country | 301238 | 29 | 0.009627 | 230 |
| global_awards | supplier_country_code | 301238 | 29 | 0.009627 | 230 |
| global_awards | review_type | 301238 | 179 | 0.059421 | 2 |
| indian_awards | borrower_country_code | 36051 | 31 | 0.085989 | 96 |
| indian_awards | contract_description | 36051 | 138 | 0.382791 | 33366 |
| indian_awards | project_global_practice | 36051 | 1161 | 3.220438 | 94 |
| indian_awards | review_type | 36051 | 5 | 0.013869 | 2 |
| World Bank Projects | last_stage_reached_name | 28289 | 10592 | 37.442115 | 14 |
| World Bank Projects | project_development_objective | 28289 | 11989 | 42.380431 | 14130 |
| World Bank Projects | implementing_agency | 28289 | 19827 | 70.087313 | 5220 |
| World Bank Projects | public_disclosure_date | 28289 | 10693 | 37.799145 | 6982 |
| World Bank Projects | board_approval_date | 28289 | 642 | 2.269433 | 7344 |
| World Bank Projects | loan_effective_date | 28289 | 10677 | 37.742585 | 10062 |
| World Bank Projects | project_closing_date | 28289 | 12415 | 43.886316 | 1904 |
| World Bank Projects | current_project_cost | 28289 | 661 | 2.336597 | 5998 |
| World Bank Projects | ibrd_commitment | 28289 | 14483 | 51.196578 | 1396 |
| World Bank Projects | ida_commitment | 28289 | 14492 | 51.228393 | 1520 |
| World Bank Projects | grant_amount | 28289 | 10095 | 35.685249 | 2972 |
| World Bank Projects | total_ibrd_ida_and_grant_commitment | 28289 | 10095 | 35.685249 | 4827 |
| World Bank Projects | borrower | 28289 | 20077 | 70.971049 | 2393 |
| World Bank Projects | lending_instrument | 28289 | 744 | 2.629998 | 18 |
| World Bank Projects | environmental_assessment_category | 28289 | 1835 | 6.48662 | 9 |
| World Bank Projects | environmental_and_social_risk | 28289 | 2414 | 8.533352 | 6 |
| World Bank Projects | associated_project | 28289 | 10954 | 38.721765 | 2 |
| World Bank Projects | consultant_services_required | 28289 | 22224 | 78.560571 | 3 |
| World Bank Projects | last_update_date | 28289 | 10549 | 37.290113 | 1415 |
| World Bank Projects | financing_type | 28289 | 10060 | 35.561526 | 4 |
| Themes | percentage_1 | 222697 | 8312 | 3.732426 | 170 |
| Themes | level_2 | 222697 | 51271 | 23.022762 | 238 |
| Themes | percentage_2 | 222697 | 55764 | 25.040301 | 118 |
| Themes | level_3 | 222697 | 126228 | 56.6815 | 350 |
| Themes | percentage_3 | 222697 | 128968 | 57.911871 | 100 |
| GEO Locations | place_id | 84495 | 4758 | 5.631102 | 79549 |
| GEO Locations | wbg_country_key | 84495 | 3258 | 3.855849 | 265 |
| GEO Locations | geo_loc_name | 84495 | 2415 | 2.858157 | 33988 |
| GEO Locations | geo_latitude_number | 84495 | 10 | 0.011835 | 31949 |
| GEO Locations | geo_longitude_number | 84495 | 10 | 0.011835 | 34600 |
| GEO Locations | admin_unit1_name | 84495 | 63265 | 74.874253 | 2679 |
| GEO Locations | admin_unit2_name | 84495 | 81003 | 95.867211 | 2287 |
| Financers | current_amount | 32369 | 6 | 0.018536 | 6780 |
| Financers | amount_usd | 32369 | 2 | 0.006179 | 6876 |
| Financers | currency | 32369 | 9586 | 29.614755 | 106 |

## Relationship and integrity tests

| dataset | metric | value | denominator | percentage |
| --- | --- | --- | --- | --- |
| World Bank Projects | duplicate nonblank project IDs | 0 |  |  |
| World Bank Projects | blank project IDs | 0 | 28289.0 | 0.0 |
| global_awards | rows matching project master | 301238 | 301238.0 | 100.0 |
| global_awards | nonblank orphan project rows | 0 | 301238.0 | 0.0 |
| global_awards | blank project ID rows | 0 | 301238.0 | 0.0 |
| indian_awards | rows matching project master | 36051 | 36051.0 | 100.0 |
| indian_awards | nonblank orphan project rows | 0 | 36051.0 | 0.0 |
| indian_awards | blank project ID rows | 0 | 36051.0 | 0.0 |
| Themes | rows matching project master | 222697 | 222697.0 | 100.0 |
| Themes | nonblank orphan project rows | 0 | 222697.0 | 0.0 |
| Themes | blank project ID rows | 0 | 222697.0 | 0.0 |
| Sectors | rows matching project master | 57995 | 57995.0 | 100.0 |
| Sectors | nonblank orphan project rows | 0 | 57995.0 | 0.0 |
| Sectors | blank project ID rows | 0 | 57995.0 | 0.0 |
| GEO Locations | rows matching project master | 84495 | 84495.0 | 100.0 |
| GEO Locations | nonblank orphan project rows | 0 | 84495.0 | 0.0 |
| GEO Locations | blank project ID rows | 0 | 84495.0 | 0.0 |
| Financers | rows matching project master | 32369 | 32369.0 | 100.0 |
| Financers | nonblank orphan project rows | 0 | 32369.0 | 0.0 |
| Financers | blank project ID rows | 0 | 32369.0 | 0.0 |
| global_awards | distinct nonblank wb_contract_number | 288703 |  |  |
| global_awards | blank wb_contract_number | 0 | 301238.0 | 0.0 |
| global_awards | distinct nonblank supplier_id | 192829 |  |  |
| global_awards | blank supplier_id | 0 | 301238.0 | 0.0 |
| global_awards | distinct nonblank project_id | 3188 |  |  |
| global_awards | blank project_id | 0 | 301238.0 | 0.0 |
| global_awards | duplicate contract-supplier keys (extra rows) | 0 | 301238.0 | 0.0 |
| global_awards | contracts with multiple distinct suppliers | 9156 |  |  |
| global_awards | supplier IDs with multiple nonblank names | 582 |  |  |
| global_awards | supplier IDs with multiple nonblank country codes | 194 |  |  |
| global_awards | contracts spanning multiple projects | 0 |  |  |
| global_awards | invalid or missing monetary amounts | 0 | 301238.0 | 0.0 |
| global_awards | negative monetary amounts | 0 | 301238.0 | 0.0 |
| global_awards | zero monetary amounts | 9 | 301238.0 | 0.002988 |
| global_awards | invalid or missing signing dates | 0 | 301238.0 | 0.0 |
| global_awards | fiscal year mismatches among valid dates and years | 0 | 301238.0 | 0.0 |
| global_awards | invalid fiscal years | 0 | 301238.0 | 0.0 |
| global_awards | rows in FY2020–FY2026 | 293344 | 301238.0 | 97.379481 |
| global_awards | calendar year mismatches | 0 | 301238.0 | 0.0 |
| indian_awards | distinct nonblank wb_contract_number | 35579 |  |  |
| indian_awards | blank wb_contract_number | 0 | 36051.0 | 0.0 |
| indian_awards | distinct nonblank supplier_id | 11608 |  |  |
| indian_awards | blank supplier_id | 0 | 36051.0 | 0.0 |
| indian_awards | distinct nonblank project_id | 572 |  |  |
| indian_awards | blank project_id | 0 | 36051.0 | 0.0 |
| indian_awards | duplicate contract-supplier keys (extra rows) | 0 | 36051.0 | 0.0 |
| indian_awards | contracts with multiple distinct suppliers | 310 |  |  |
| indian_awards | supplier IDs with multiple nonblank names | 89 |  |  |
| indian_awards | supplier IDs with multiple nonblank country codes | 0 |  |  |
| indian_awards | contracts spanning multiple projects | 0 |  |  |
| indian_awards | invalid or missing monetary amounts | 0 | 36051.0 | 0.0 |
| indian_awards | negative monetary amounts | 0 | 36051.0 | 0.0 |
| indian_awards | zero monetary amounts | 0 | 36051.0 | 0.0 |
| indian_awards | invalid or missing signing dates | 0 | 36051.0 | 0.0 |
| indian_awards | fiscal year mismatches among valid dates and years | 0 | 36051.0 | 0.0 |
| indian_awards | invalid fiscal years | 0 | 36051.0 | 0.0 |
| indian_awards | rows in FY2020–FY2026 | 35889 | 36051.0 | 99.550637 |
| indian_awards | non-IN supplier rows | 0 | 36051.0 | 0.0 |
| reconciliation | matching keys | 36051 | 36051.0 | 100.0 |
| reconciliation | global-only keys | 0 |  |  |
| reconciliation | India-only keys | 0 |  |  |
| reconciliation | field mismatches: as_of_date | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: borrower_contract_reference_number | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: borrower_country | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: borrower_country_code | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: contract_description | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: contract_signing_date | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: fiscal_year | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: procurement_category | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: procurement_method | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: project_global_practice | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: project_id | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: project_name | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: region | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: review_type | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: supplier | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: supplier_contract_amount_usd | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: supplier_country | 0 | 36051.0 | 0.0 |
| reconciliation | field mismatches: supplier_country_code | 0 | 36051.0 | 0.0 |

## Financial reconciliation

| metric | global_value | indian_value | difference |
| --- | --- | --- | --- |
| all fiscal years allocation rows | 36051 | 36051 | 0 |
| all fiscal years allocated USD | 11474043825.78 | 11474043825.780000 | 0.000000 |
| FY2020–FY2026 allocation rows | 35889 | 35889 | 0 |
| FY2020–FY2026 allocated USD | 11143094164.81 | 11143094164.810000 | 0.000000 |
| global_awards total allocated USD | 140560379072.53 |  |  |
| indian_awards total allocated USD | 11474043825.780000 |  |  |

## Decisions for Hour 2 (not executed)

- Keep Indian awards as reconciliation evidence; never append to global awards.
- Restrict full-year comparison to FY2020–FY2026; preserve FY2027 in raw data.
- Investigate blank practice labels, country codes, zero values, ID/name conflicts and fiscal-date exceptions before cleaning.
- Do not treat project funding as award value or sum project-level amounts across joined award rows.
- Auxiliary sheets may have multiple rows per project; aggregate or embed separately before joining to prevent multiplication.
- Exact row counts are snapshot-specific. No Atlas operations or source edits occurred.
- This audit tests data integrity, not legal supplier identity, true bid success, or completeness of World Bank reporting.
