# Big Data Management and Analytics (BDMA)

**Tushar Raj Sharma | Roll No. 075108 | Section L**

Academic portfolio — MongoDB data management, analytical aggregation and managerial decision support. Includes two individual assignments and the ProcureIQ final project.

## Project portfolio

| Project | Business domain | Deliverables |
|---|---|---|
| [01 — Aarogya Health Insurance](assignment1/README.md) | Health insurance claims management | Four collections, 553 raw / 550 cleaned documents, 18 controlled anomalies, ten business analyses |
| [02 — QuickMart](assignment2/README.md) | Quick-commerce operations and profitability | Five collections, 3,292 documents, two business problems, financial reconciliation |
| [Final project — ProcureIQ](procureiq/README.md) | Global procurement market intelligence | Four collections, 25,048 documents, five business questions, 20 native Atlas visualizations and index benchmark evidence |

Assignments 1 and 2 use fictional, reproducible synthetic data; they do not describe actual company performance. ProcureIQ uses transformed public World Bank procurement records.

## Featured final project — ProcureIQ

**Global Procurement Market Intelligence and Strategic Opportunity Assessment for Indian Suppliers Using MongoDB**

ProcureIQ helps a hypothetical mid-sized Indian infrastructure contractor prioritize markets for further research using historical World Bank Works awards in FY2024–FY2026. The selected contracts are valued at least USD 100,000; the commercial target segment is USD 1–20 million inclusive.

| Verified metric | Result |
|---|---:|
| Historical procurement award value | USD 38.16B |
| Contracts / supplier allocations | 13,160 / 14,331 |
| Suppliers / referenced projects | 10,625 / 906 |
| Indian supplier award value / share | USD 2.34B / 6.12% |
| Target-segment contracts / value | 4,178 / USD 17.31B |
| Eligible strategic country markets | 30 |
| Native Atlas Charts | 8 KPI cards + 12 analytical charts |

### Business questions and findings

| ID | Analysis | Key finding |
|---|---|---|
| PS01 | Global market intelligence | Türkiye leads borrower labels by award value (USD 3.59B). |
| PS02 | Competitive intelligence | Nigeria and Türkiye have relatively low historical supplier concentration (HHI 60.18 and 109.21). |
| PS03 | Indian supplier intelligence | USD 888.37M in awards to Indian suppliers across non-India borrower labels. |
| PS04 | Commercial intelligence | Request for Bids represents 91.36% of target-segment contracts. |
| PS05 | Strategic opportunity ranking | Ethiopia (84.31), Tanzania (83.28), Mozambique (70.17). |

The three shortlisted countries account for USD 2.435B across 497 historical target-segment contracts. Ethiopia and Tanzania appear in the top three in all eight alternative weighting scenarios; Mozambique appears in six. The proposed 90-day, USD 30,000 market research pilot is a planning assumption, not a forecast of wins or revenue.

### Architecture and technical evidence

World Bank records → Python ETL → MongoDB Atlas (contract awards, suppliers, projects) → MQL aggregations and strategic scoring → materialized `dashboard_analytics` snapshot (357 records) → **native MongoDB Atlas Charts**.

The ESR compound index reduced documents examined from 13,160 to 20 (99.85%) on the benchmark query. Five executions per phase were recorded; median reported time was 11 ms before and 0 ms after (timer resolution, not zero actual latency). The earlier Streamlit implementation is retained only as a supplementary prototype.

### Project resources

- [Detailed project README](procureiq/README.md)
- [Native Atlas dashboard](https://charts.mongodb.com/charts-project-0-xxvnliv/dashboards/fbfb6a72-8ea2-4968-9603-af6c1240d556) — viewer permissions required; external access not yet verified.
- [Data sources](procureiq/documentation/DATA_SOURCES.md) · [Data model](procureiq/documentation/MODEL.md)
- [Atlas Charts guide](procureiq/documentation/ATLAS_CHARTS.md) · [Chart configurations](procureiq/queries/atlas_chart_config.json)
- [Query catalog](procureiq/queries/README.md) · [Read-only validation](procureiq/queries/atlas_dashboard_validation.mongosh.js)
- [Analytical snapshot](procureiq/data/dashboard_analytics.json) · [Performance evidence](procureiq/evidence/README.md)

Historical award values are not future tender availability, revenue or win probabilities. Regional borrower labels are not necessarily countries. The dashboard uses a dated analytical snapshot, not a continuously recalculated feed. Final academic submission and demo checks remain pending.

## Individual assignment key findings

| Aarogya Health Insurance | QuickMart |
|---|---|
| 60% of 300 claims settled | 92% order fulfilment |
| INR 22.85 lakh pending submitted claims | 40.43% late delivery rate |
| 11.46 days average settlement duration | INR 20.10 lakh net revenue; 21.53% contribution margin |

## Repository navigation

```text
bdma-075108/
├── README.md
├── .gitignore
├── assignment1/
│   ├── README.md
│   ├── raw_data/ and cleaned_data/
│   ├── queries/ and query_results/
│   └── screenshots/ and supporting documentation
├── assignment2/
│   ├── README.md
│   ├── raw_data/ and cleaned_data/
│   ├── queries/ and query_results/
│   └── screenshots/ and supporting documentation
└── procureiq/
    ├── README.md
    ├── data/ and schemas/
    ├── etl/ and queries/
    ├── documentation/ and evidence/
    └── services/ and tests/
```

Each assignment README provides the business context, data architecture, reproduction instructions, results, limitations and evidence links.

**Technology:** MongoDB Atlas, MongoDB Charts, MongoDB Compass, mongosh, Python, Extended JSON and GitHub.

**Academic transparency:** ChatGPT assisted with synthetic data generation, query drafting, verification and documentation. Database execution and exports were performed by the student. Independent Python results are distinguished from MongoDB console evidence. No real customer or patient data is intended to be included in the synthetic assignments. ProcureIQ uses public procurement records; AI-assisted analysis and documentation are subject to student review. Credentials must not be committed.
