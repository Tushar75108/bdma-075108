# ProcureIQ Lite

**Global Procurement Market Intelligence and Strategic Opportunity Assessment for Indian Suppliers Using MongoDB**

BDMA final project | Tushar Raj Sharma | Roll 075108 | Section L

## Executive summary
ProcureIQ converts World Bank procurement history into a structured market-screening model for a hypothetical mid-sized Indian infrastructure contractor. Scope: FY2024–FY2026, Works, whole-contract allocated value ≥ USD 100,000. The $1M–$20M inclusive target segment is used for commercial screening.

| Metric | Verified baseline |
|---|---:|
| Contracts | 13,160 |
| Supplier allocations | 14,331 |
| Suppliers / projects | 10,625 / 906 |
| Historical awards | $38.160B |
| Indian supplier awards | $2.336B (6.12%) |
| Target-size contracts | 4,178 ($17.306B) |
| Eligible country markets | 30 |

## Business questions and results
| ID | Question | Finding |
|---|---|---|
| PS01 | Where is demand? | Türkiye $3.588B; 50.15% two-interval CAGR. |
| PS02 | How concentrated are awards? | Nigeria HHI 60.18; Türkiye 109.21. |
| PS03 | Where do Indian-registered suppliers participate? | $888.37M in non-India borrower labels. |
| PS04 | Which sizes and methods fit? | 91.36% of target-size contracts are Request for Bids. |
| PS05 | Which markets warrant screening? | Ethiopia 84.31, Tanzania 83.28, Mozambique 70.17. |

The proposed 90-day pilot allocates $10,000 per market and targets five qualified procurement notices per market. It is an assumption, not a forecast. Ethiopia and Tanzania remain in the top three across all eight alternative weight scenarios; Mozambique appears in six.

## Architecture
World Bank source files → profiling and ETL → three MongoDB collections → server-side MQL aggregation → Python scoring and Plotly → seven-page Streamlit dashboard. See [model](documentation/MODEL.md), [data sources](documentation/DATA_SOURCES.md), [query catalog](queries/README.md), and [benchmark evidence](evidence/README.md).

## Run and deploy
The application entrypoint is `app.py`; requirements are in `requirements.txt`. Optional local setup: install the dependencies and run `streamlit run app.py` from this folder. On Streamlit Community Cloud choose `procureiq/app.py` as the entrypoint when the project is in the parent repository. Offline mode uses `data/contract_awards.json`; no credentials required. For live mode, configure `MONGODB_URI` only in private hosting secrets or the environment using a database-scoped read-only account and permitted network access. Never commit credentials. A failed live connection is not silently replaced with offline results.

## Repository map
- `app.py`, `services/`, `.streamlit/`: seven-page dashboard and MQL/analytics modules.
- `data/`: final three Lite exports and local reconciliation report.
- `schemas/`: corrected strict schemas and guarded fresh-deployment script.
- `etl/`: profiling, cleaning, compact conversion and Lite selection code. Original raw files and intermediate full-scope archive remain separate.
- `queries/`: query catalog.
- `evidence/`: five pre- and five post-index runs, explain extracts, summary and reproduction commands.
- `tests/`, `validation_report.json`: cumulative test suite and validation evidence.
- `documentation/`: model, attribution and historical phase documents.

## Evidence and limitations
Atlas verified 24,691 documents, no orphan references, and zero allocation-sum mismatches. ESR compound index changed COLLSCAN + SORT to IXSCAN + FETCH + LIMIT, reducing documents examined 13,160 → 20 (99.85%) with 284 KiB extra index storage. Five runs per phase, no controlled load/cache test. Result counts (not IDs) compared. 19 automated analytical tests passed; actual browser rendering, direct PyMongo connection and cloud deployment remain pending. Historical allocated award value is not revenue, disbursement, win rate, or future tender availability. Regional borrower labels are not countries. Unknown registration is retained, and the model uses analyst-selected thresholds and weights. The data are transformed World Bank public records; see attribution.
