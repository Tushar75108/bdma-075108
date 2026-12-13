# ProcureIQ

**Global Procurement Market Intelligence and Strategic Opportunity Assessment for Indian Suppliers Using MongoDB Atlas**

BDMA end-term project | Tushar Raj Sharma | Roll No. 075108 | Section L | FORE School of Management

## Business objective

Help the Head of Business Development of a hypothetical Indian infrastructure contractor prioritize international markets for further commercial research. The analysis uses World Bank Works contracts from FY2024–FY2026 with whole-contract allocated value of at least USD 100,000. All allocations for selected contracts are retained. The commercial target is USD 1–20 million inclusive.

| Metric | Result |
|---|---:|
| Historical award value | USD 38.160B |
| Contracts / supplier allocations | 13,160 / 14,331 |
| Supplier IDs / referenced projects | 10,625 / 906 |
| Indian supplier awards / share | USD 2.336B / 6.12% |
| Commercial target segment | 4,178 contracts / USD 17.306B |
| Eligible strategic markets | 30 |

## Data and methodology

Public [World Bank source records](documentation/DATA_SOURCES.md) are profiled, cleaned, typed and grouped at contract level. The Indian supplier source is a reconciliation dataset, not appended to global awards. Monetary source fields use Decimal128; supplier and project references and allocation totals are validated. Missing classifications are retained, not silently imputed.

World Bank records → Python ETL → MongoDB Atlas → MQL aggregations and percentile scoring → materialized analytical snapshot → native Atlas Charts.

See [source dictionary](documentation/source_data_dictionary.md), [data model](documentation/MODEL.md) and [ETL instructions](etl/README.md).

## Analytical findings

| ID | Business question | Key result |
|---|---|---|
| PS01 | Where is demand? | Two African regions account for 46.41% of historical awards; Türkiye leads individual borrower countries. |
| PS02 | How concentrated are supplier awards? | Nigeria HHI 60.18; Türkiye 109.21; Tajikistan 4,880.36; Egypt CR5 93.16%. |
| PS03 | Where do Indian suppliers participate? | USD 888.37M outside India across 33 distinct contracts. |
| PS04 | Which contract sizes and methods fit? | Request for Bids accounts for 91.36% of target contracts. |
| PS05 | Which markets merit further research? | Ethiopia 84.31, Tanzania 83.28, Mozambique 70.17. |

HHI is the sum of squared percentage shares of identified supplier award value; CR5 is the combined share of the five largest identified suppliers. Indian share uses total allocated award value, retaining unknown-country amounts in the denominator.

PS05 screens recognized non-India country codes with at least 30 target contracts, positive demand and at least 95% identified supplier and recognized supplier-country value coverage. The Market Opportunity Score combines tied percentile ranks: demand 35%, foreign participation 25%, Indian participation 20%, reverse HHI rank 20%.

The three leading markets represent USD 2.435B in historical target awards across 497 contracts. Ethiopia and Tanzania appear in the top three under all eight alternative weight scenarios; Mozambique appears in six.

**Recommendation:** a proposed 90-day research pilot of USD 30,000, targeting five qualified procurement notices per market. This budget and target are planning assumptions, not forecasts.

## MongoDB architecture and dashboard

| Collection | Documents | Purpose |
|---|---:|---|
| contract_awards | 13,160 | Contract facts and embedded supplier allocations |
| suppliers | 10,625 | Supplier identity observations |
| projects | 906 | Referenced project and sector metadata |
| dashboard_analytics | 357 | Derived historical chart snapshot across 14 categories |

The source collections use a hybrid embedded/reference model. The primary visualization is the [native Atlas dashboard](https://charts.mongodb.com/charts-project-0-xxvnliv/dashboards/fbfb6a72-8ea2-4968-9603-af6c1240d556) with eight KPI cards and twelve analytical charts. External viewer access has not been independently verified. See [chart guide](documentation/ATLAS_CHARTS.md).

The tested ESR compound index reduced documents examined from 13,160 to 20 (99.85%) on a top-20 Ethiopia FY2026 target-contract query. See [benchmark evidence](evidence/README.md) for timings, storage costs and limitations.

## Repository structure

| Path | Purpose |
|---|---|
| [data/](data/) | Four Extended JSON exports and reconciliation report |
| [etl/](etl/) | Source profiling, transformation and guarded reproduction loader |
| [schemas/](schemas/) | Source collection validators |
| [queries/](queries/) | MQL catalog, chart configuration and validation |
| [services/](services/) | Analytical calculations and query adapters |
| [tests/](tests/) | Automated analytical tests |
| [evidence/](evidence/) | Observed aggregation and index benchmark results |
| [documentation/](documentation/) | Source attribution, model and Atlas chart documentation |
| [submission/](submission/) | Academic deliverable index |

## Reproduce the analysis

From the repository root:

```bash
cd procureiq
python -m pip install -r requirements.txt
python etl/load_atlas.py
python -m pytest tests
```

The loader defaults to local BSON preflight. For an optional fresh import, configure MONGODB_URI privately and run `python etl/load_atlas.py --apply`. It targets only the empty `procureiq_reproduction` database; never overwrite the live dataset. The fresh write path has not been independently tested. Follow the [query catalog](queries/README.md) and [Atlas guide](documentation/ATLAS_CHARTS.md) to inspect results. Raw downloads and the intermediate archive required for full ETL reconstruction are maintained separately.

## Limitations

Historical awards are not revenue, disbursement, future tenders or win probabilities. Regional borrower labels are not countries. Low HHI is not proof of easy market entry. Scoring weights and thresholds are analyst assumptions, and sensitivity testing does not establish certainty. The chart dataset is a materialized snapshot, not an automatically recalculated feed. The benchmark applies only to its tested query.

## Attribution

Independent academic analysis of transformed World Bank public data; see [sources and licensing](documentation/DATA_SOURCES.md). AI-assisted query drafting, analysis and documentation are subject to student review. No credentials are included.
