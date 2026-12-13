# Aarogya Health Insurance | BDMA Assignment 1

**Student:** Tushar Raj Sharma | **Roll No.:** 075108 | **Section:** L

[Back to individual assignments](../README.md) · [Data dictionary](data_dictionary.md) · [Cleaning log](cleaning_log.md) · [Queries](queries/) · [Results](query_results/) · [Execution evidence](screenshots/)

## Executive summary

| Metric | Result |
|---|---:|
| Cleaned documents | 550 |
| Intentional anomalies resolved | 18 |
| Claims settled | 180 / 300 (60%) |
| Pending submitted claim value | INR 2,285,000 |
| Mean settlement duration | 11.46 days |

## Business context
A fictional Indian health insurer manages policyholders, policies, hospitals and claims. The project demonstrates MongoDB document modeling, source-based cleaning, validation and operational analysis. All data are synthetic; amounts are INR; reporting date 31 December 2025.

## Database design
Database: `aarogya_health_insurance`. Customers → policies, policies → claims and hospitals → claims are one-to-many logical references. Treatment details are embedded in claims to retrieve them together. MongoDB `_id` identifies documents; unique business-ID indexes prevent duplicate identifiers but do not enforce cross-collection references.

### Database Relationship Diagram


![Collection relationships](relationship_diagram.png)

| Collection | Raw | Cleaned |
|---|---:|---:|
| Customers | 101 | 100 |
| Policies | 120 | 120 |
| Hospitals | 30 | 30 |
| Claims | 302 | 300 |
| Total | 553 | 550 |

## Generation and cleaning
Python standard-library generator uses seed 42. Eighteen deliberate anomalies: three duplicates, two missing values, two numeric strings, three category inconsistencies, three negative values, three broken references, one invalid date and one excessive approved amount. The cleaning script keeps the first copy of exact duplicates and restores recorded source values with guarded updates. This is appropriate for synthetic data with known originals; real data would require independently verified sources. Pending approval and nonapplicable settlement/rejection fields remain null. See [data dictionary](data_dictionary.md), [cleaning log](cleaning_log.md) and [manifest](anomaly_manifest.json).

## Reproduce

From the cloned repository root, enter `assignment1/` before running the commands below.
1. Run `python generate_dataset.py` if regeneration is needed. The included raw JSON arrays are already generated.
2. Connect Compass to Atlas or a local MongoDB deployment. Create a **fresh** database `aarogya_health_insurance` with four empty collections; import corresponding raw JSON files once. Do not import cleaned data on top of raw data.
3. Run `queries/data_import_validation.js`, `queries/cleaning_queries.js`, `queries/validation_queries.js` and `queries/business_queries.js` in order using mongosh (e.g. `mongosh --file queries/cleaning_queries.js` on a local deployment; for Atlas connect securely with your own credentials). Alternatively paste scripts into Compass shell; use separate shell sessions or wrap each script in a block to avoid redeclaring constants.
4. Compare results with `query_results/`. The included cleaned exports preserve Extended JSON and generated IDs. Do not publish credentials. The cleaning script modifies the selected database: use only the fresh assignment database.

## Results and recommendations
- **Q26 — Claim status distribution:** 180 settled, 60 approved, 30 pending, 30 rejected; prioritize 60 approved but unsettled claims. [Recalculated result](query_results/Q26.json).
- **Q27 — High-value claims:** Maximum submitted amount INR 150,000; review high-value claims without presuming fraud. [Recalculated result](query_results/Q27.json).
- **Q28 — Pending exposure:** 30 pending claims total INR 2,285,000; average INR 76,166.67; plan liquidity using expected approval rates. [Recalculated result](query_results/Q28.json).
- **Q29 — Settlement ratio:** 60% of all submitted claims settled; this is a dataset workflow metric, not a regulatory ratio. [Recalculated result](query_results/Q29.json).
- **Q30 — Settlement duration:** Mean 11.46 days (2–20 days); examine delayed cases. [Recalculated result](query_results/Q30.json).
- **Q31 — Rejection reasons:** Policy exclusion 12, non-covered treatment 10, incomplete documentation 8; improve policy communication and documentation. [Recalculated result](query_results/Q31.json).
- **Q32 — Top hospitals:** Bengaluru Silver Oak Hospital 13 leads with INR 809,900 in 13 settled claims; review network and tariffs, controlling for case mix. [Recalculated result](query_results/Q32.json).
- **Q33 — Customer city expenditure:** Mumbai leads at INR 2,752,000 across 44 settled claims; normalize by customer population before comparing risk. [Recalculated result](query_results/Q33.json).
- **Q34 — Policy utilization:** POL032 reaches 100% utilization; monitor coverage limits. [Recalculated result](query_results/Q34.json).
- **Q35 — Monthly trends:** August has 45 claims and INR 3,756,000 submitted; plan staffing for peaks; one year cannot establish seasonality. [Recalculated result](query_results/Q35.json).

## Verification and evidence
All 18 manifest entries restored or deduplicated; all 550 business records match the intended original dataset after excluding generated IDs and normalizing equivalent date strings. The repository contains 22 student-supplied execution screenshots, including raw counts, cleaning, final validation, indexes and analytical outputs. See [execution evidence](screenshots/). The JSON query results are independently recalculated from the exports, not raw mongosh transcripts. Query scripts are consolidated equivalents with deterministic tie-breakers for rankings; they have not been run against Atlas by the assistant.

## Limitations and AI disclosure
This is synthetic data with fixed distributions, simplified coverage and a single reporting year. Findings are illustrative. ChatGPT assisted with dataset generation, schema, query drafting, documentation and independent export checks. The student executed database imports, cleaning, indexing and business queries in Compass/Atlas. Review and explain all code and assumptions before submission. No actual patient records or credentials are included.
