# Native Atlas Charts — final implementation

Primary dashboard: [ProcureIQ | Global Procurement Intelligence](https://charts.mongodb.com/charts-project-0-xxvnliv/dashboards/fbfb6a72-8ea2-4968-9603-af6c1240d556). Cluster0 / procureiq_lite / dashboard_analytics. External access not verified; grant only intended reviewers appropriate viewer permissions through Atlas. No credentials are needed in this repository.

The derived collection is a materialized historical snapshot dated 2026-12-11, not an automatically refreshed calculation. The three authoritative collections are unchanged. Monetary source values remain Decimal128; chart values are numeric approximations for display. Never sum across dataset categories because the same awards appear in multiple analytical views.

## Snapshot inventory

| Dataset | Documents |
|---|---:|
| annual | 3 |
| competition | 133 |
| eligibility | 4 |
| indiaAnnual | 3 |
| indiaMarkets | 14 |
| indiaSplit | 2 |
| kpi | 8 |
| markets | 133 |
| methods | 4 |
| regions | 8 |
| segment | 2 |
| sensitivity | 5 |
| sizes | 8 |
| strategy | 30 |

Total: 357. All four collections: 25,048 documents. The actual dashboard uses 20 visualizations (8 KPI cards, 12 analytical charts); indiaSplit, segment and eligibility are retained supplementary analytical datasets. See [configuration](../queries/atlas_chart_config.json).

## Field definitions
`dataset` selects one analytic grain; `label` is the category; `sort_order` is rank or natural size/year order depending on dataset; `metric_value` and `unit` define a KPI; `award_usd`, `award_billion`, `award_million` are currency scales; `contracts` is distinct contract count at the corresponding grain; `allocations` counts supplier allocation rows. `hhi` = 10,000 × sum of squared identified supplier value shares; `cr5_pct` = top five identified supplier award value / identified award value × 100. `india_share_pct` and `foreign_share_pct` are actual percentages of total award value, not percentile ranks. Unknown-country value remains in the denominator. `foreign_share_pct` counts recognized supplier registrations different from borrower code. `score` is weighted percentile score; `top3_frequency` counts appearances out of `scenario_count` = 8. `scope` and `snapshot_date` describe the materialization. Fields vary by dataset; apply the query before selecting fields.

## Reproduce and validate
The existing PS01–PS05 pipelines and Python scoring modules reproduce the underlying calculations from contract_awards. The exact live snapshot is exported in `data/dashboard_analytics.json`; import only into an empty dedicated dashboard_analytics collection if reconstructing a fresh database. Do not reimport into the live collection or overwrite source data. Run the read-only validation script in queries. Chart configuration JSON is a manual setup recipe, not a native Atlas dashboard import format. Select the data source, apply each query, configure encodings, customize units, save and arrange. See existing query catalog for raw aggregation. Sensitivity varies one weight by ±10 percentage points and renormalizes all weights, eight scenarios; scores use 35/25/20/20 demand/foreign/Indian/inverse HHI tied percentiles. Eligibility: recognized non-India borrower ISO code, ≥30 target contracts, positive demand, ≥95% known supplier identity and country value coverage. Target segment $1M–$20M inclusive.

## Layout and caveats
Eight KPI cards first, then PS01 (3), PS02 (3), PS03 (2), PS04 (2), PS05 (2). Use cyan, amber, green, indigo, burgundy as section colors; text tiles unavailable in user's tier. Table totals disabled. Historical PDF export clipped the strategic table; use the interactive dashboard or a complete backup for presentation. Chart-level screenshots were reviewed, but external permissions and consolidated dashboard layout remain unverified. Historical awards are not future tenders, revenue or win probabilities.
