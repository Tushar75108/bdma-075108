# ProcureIQ | Source data dictionary

Raw headings normalized to snake case; types are observed candidates, not approved schema. Empty/whitespace values counted as missing. Workbook auxiliary field descriptions are literal label interpretations.

## global_awards

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| as_of_date | date candidate | Source snapshot date | 0 | 1 |
| fiscal_year | numeric candidate | World Bank July–June fiscal year | 0 | 8 |
| region | text | Borrower region | 0 | 8 |
| borrower_country | text | Borrower market or regional classification | 0 | 159 |
| borrower_country_code | text / identifier | Borrower country/economy code | 10337 | 146 |
| project_id | text / identifier | World Bank project identifier | 0 | 3188 |
| project_name | text | Project name | 0 | 3184 |
| project_global_practice | text | Global practice label(s); may contain multiple categories | 32613 | 243 |
| procurement_category | text | Procurement category | 0 | 4 |
| procurement_method | text | Selection method | 0 | 19 |
| wb_contract_number | text / identifier | World Bank contract identifier; can repeat across suppliers | 0 | 288703 |
| contract_description | text | Description of awarded procurement | 350 | 262405 |
| borrower_contract_reference_number | text / identifier | Borrower-side contract reference | 0 | 246487 |
| contract_signing_date | date candidate | Contract signing date | 0 | 2713 |
| supplier_id | text / identifier | Supplier identifier, retained as text | 0 | 192829 |
| supplier | text | Supplier name | 0 | 127567 |
| supplier_country | text | Supplier registration country/economy | 29 | 230 |
| supplier_country_code | text / identifier | Supplier country/economy code | 29 | 230 |
| supplier_contract_amount_usd | numeric candidate | Allocated award amount in USD, not disbursement or profit | 0 | 244685 |
| review_type | text | Procurement review classification | 179 | 2 |
| contract_signed_calendar_year | numeric candidate | Source signing calendar year | 0 | 8 |

## indian_awards

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| as_of_date | date candidate | Source snapshot date | 0 | 1 |
| borrower_contract_reference_number | text / identifier | Borrower-side contract reference | 0 | 24984 |
| borrower_country | text | Borrower market or regional classification | 0 | 101 |
| borrower_country_code | text / identifier | Borrower country/economy code | 31 | 96 |
| contract_description | text | Description of awarded procurement | 138 | 33366 |
| contract_signing_date | date candidate | Contract signing date | 0 | 2279 |
| fiscal_year | numeric candidate | World Bank July–June fiscal year | 0 | 8 |
| procurement_category | text | Procurement category | 0 | 4 |
| procurement_method | text | Selection method | 0 | 12 |
| project_global_practice | text | Global practice label(s); may contain multiple categories | 1161 | 94 |
| project_id | text / identifier | World Bank project identifier | 0 | 572 |
| project_name | text | Project name | 0 | 571 |
| region | text | Borrower region | 0 | 8 |
| review_type | text | Procurement review classification | 5 | 2 |
| supplier | text | Supplier name | 0 | 10103 |
| supplier_contract_amount_usd | numeric candidate | Allocated award amount in USD, not disbursement or profit | 0 | 33114 |
| supplier_country | text | Supplier registration country/economy | 0 | 1 |
| supplier_country_code | text / identifier | Supplier country/economy code | 0 | 1 |
| supplier_id | text / identifier | Supplier identifier, retained as text | 0 | 11608 |
| wb_contract_number | text / identifier | World Bank contract identifier; can repeat across suppliers | 0 | 35579 |

## World Bank Projects

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| project_id | text / identifier | World Bank project identifier | 0 | 28289 |
| region | text | Borrower region | 0 | 9 |
| country | text | Country | 0 | 220 |
| project_status | text | Project status | 0 | 4 |
| last_stage_reached_name | text | Last stage reached name | 10592 | 14 |
| project_name | text | Project name | 0 | 24335 |
| project_development_objective | text | Project development objective | 11989 | 14130 |
| implementing_agency | text | Implementing agency | 19827 | 5220 |
| public_disclosure_date | date candidate | Public disclosure date | 10693 | 6982 |
| board_approval_date | date candidate | Board approval date | 642 | 7344 |
| loan_effective_date | date candidate | Loan effective date | 10677 | 10062 |
| project_closing_date | date candidate | Project closing date | 12415 | 1904 |
| current_project_cost | numeric candidate | Current project cost | 661 | 5998 |
| ibrd_commitment | numeric candidate | Ibrd commitment | 14483 | 1396 |
| ida_commitment | numeric candidate | Ida commitment | 14492 | 1520 |
| grant_amount | numeric candidate | Grant amount | 10095 | 2972 |
| total_ibrd_ida_and_grant_commitment | numeric candidate | Total ibrd ida and grant commitment | 10095 | 4827 |
| borrower | text | Borrower | 20077 | 2393 |
| lending_instrument | text | Lending instrument | 744 | 18 |
| environmental_assessment_category | text | Environmental assessment category | 1835 | 9 |
| environmental_and_social_risk | text | Environmental and social risk | 2414 | 6 |
| associated_project | text | Associated project | 10954 | 2 |
| consultant_services_required | text | Consultant services required | 22224 | 3 |
| last_update_date | date candidate | Last update date | 10549 | 1415 |
| financing_type | text | Financing type | 10060 | 4 |

## Themes

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| project_id | text / identifier | World Bank project identifier | 0 | 17110 |
| level_1 | text | Level 1 | 0 | 50 |
| percentage_1 | numeric candidate | Percentage 1 | 8312 | 170 |
| level_2 | text | Level 2 | 51271 | 238 |
| percentage_2 | numeric candidate | Percentage 2 | 55764 | 118 |
| level_3 | text | Level 3 | 126228 | 350 |
| percentage_3 | numeric candidate | Percentage 3 | 128968 | 100 |

## Sectors

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| project_id | text / identifier | World Bank project identifier | 0 | 23380 |
| major_sector | text | Major sector | 0 | 37 |
| sector | text | Sector | 0 | 257 |
| sector_percent | numeric candidate | Sector percent | 0 | 101 |

## GEO Locations

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| project_id | text / identifier | World Bank project identifier | 0 | 7395 |
| geo_loc_id | text / identifier | Geo loc id | 0 | 35340 |
| place_id | text / identifier | Place id | 4758 | 79549 |
| wbg_country_key | text | Wbg country key | 3258 | 265 |
| geo_loc_name | text | Geo loc name | 2415 | 33988 |
| geo_latitude_number | text / identifier | Geo latitude number | 10 | 31949 |
| geo_longitude_number | text / identifier | Geo longitude number | 10 | 34600 |
| admin_unit1_name | text | Admin unit1 name | 63265 | 2679 |
| admin_unit2_name | text | Admin unit2 name | 81003 | 2287 |

## Financers

| normalized_field | observed_type_candidate | business_description | blank_count | distinct_nonblank |
| --- | --- | --- | --- | --- |
| project | text / identifier | Project | 0 | 18258 |
| name | text | Name | 0 | 574 |
| current_amount | numeric candidate | Current amount | 6 | 6780 |
| amount_usd | numeric candidate | Amount usd | 2 | 6876 |
| financer_id | text / identifier | Financer id | 0 | 574 |
| currency | text | Currency | 9586 | 106 |
| project_financial_type | text | Project financial type | 0 | 8 |
