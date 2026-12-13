# QuickMart — Dark Store Performance & Order Profitability Optimization

**BDMA Assignment 2 | Tushar Raj Sharma | Roll No. 075108 | Section L**

[Back to individual assignments](../README.md) · [Problem statements](problem_statements.md) · [Business inferences](business_inferences.md) · [Queries](queries/) · [Results](query_results/independent_results.json) · [Execution evidence](screenshots/)

## Executive summary

QuickMart is a fictional Indian quick-commerce business modeled across Delhi, Gurugram, Noida and Bengaluru. The study covers January–June 2026 (UTC), with INR as the reporting currency. All data are synthetic, generated with Python seed 75 for academic use.

| Operational KPI | Result | Financial KPI | Result |
|---|---:|---|---:|
| Orders placed | 1,500 | Net revenue | INR 2,009,700.25 |
| Orders delivered | 1,380 | Contribution | INR 432,731.44 |
| Cancellation rate | 8% | Contribution margin | 21.53% |
| Late delivery rate | 40.43% | Negative-contribution orders | 150 |

## Two business problems

**PS01 — Operational efficiency (Head of Operations):** Identify stores and zones with the highest late-delivery and cancellation rates. Rank stores with at least 30 eligible orders. Lateness uses delivered orders; cancellation uses all placed orders. Four stores account for 285 of 558 late deliveries (51.08%). Prioritize capacity pilots and realistic delivery promises by distance.

**PS02 — Revenue and contribution optimization (Head of Finance and Category Management):** Identify high-revenue, weak-margin product categories and customer segments. Analyze delivered orders only, with high revenue above the dimension median and weak margin below the portfolio's weighted margin. Grocery & Staples has a 4.28% margin, Budget customers 19.09%; Dairy & Eggs is a low-margin watchlist at 1.08%. Test discount guardrails and procurement improvements.

See [detailed findings and limitations](business_inferences.md) for quantified recommendations.

## Data architecture

Database: `quickmart_analytics`.

```mermaid
flowchart LR
 C["customers"] -->|customer_id · 1:N| O["orders"]
 S["dark_stores"] -->|store_id · 1:N| O
 O -->|embedded 1:N| I["items array"]
 P["products"] -->|product_id reference| I
 O -->|order_id · 1:0..1| D["deliveries"]
```

[Graphviz diagram source](relationship_diagram.dot) · [Data dictionary](data_dictionary.md) · [Generation assumptions](generation_assumptions.md)

| Collection | Raw | Exported |
|---|---:|---:|
| customers | 300 | 300 |
| products | 100 | 100 |
| dark_stores | 12 | 12 |
| orders | 1,500 | 1,500 |
| deliveries | 1,380 | 1,380 |
| **Total** | **3,292** | **3,292** |

Orders contain 4,523 embedded line items. Delivered orders have exactly one delivery; cancelled orders have none. Business IDs are indexed uniquely, including deliveries.order_id. Cross-collection references are checked separately.

## Data quality and financial methodology

The data was generated clean by design. Raw and exported business records match after excluding generated IDs and normalizing equivalent UTC dates; no corrective changes were needed. See [cleaning log](cleaning_log.md).

- Net revenue = gross sales − discounts.
- Contribution = net revenue − product cost − delivery cost − packaging cost.
- Contribution margin = contribution / net revenue × 100.
- Category-level shared costs and discounts are allocated by line gross sales / order gross sales; no intermediate rounding.

| Reconciliation (Q23) | Order level | Line level | Difference |
|---|---:|---:|---:|
| Revenue | 2,009,700.25 | 2,009,700.25 | 0.00 |
| Contribution | 432,731.44 | 432,731.44 | 0.00 |

[Reconciliation report](reconciliation_report.md) · [MongoDB screenshot](screenshots/Final_financial_reconciliation.png)

## Query guide

| Query | Analysis |
|---|---|
| Q1–12 | Counts, types, ranges, references, order arithmetic and unique indexes |
| Q13–17 | Operational KPIs, store rankings, peak hours, distance, weather and cancellation reasons |
| Q18–22 | Portfolio, segment and category profitability, discount bands and negative contribution |
| Q23 | Order-to-line financial reconciliation |

## Reproduce the analysis

From the cloned repository root, enter `assignment2/` and follow these steps:

1. Optionally run `python generate_dataset.py` (Python 3.9+, standard library) to regenerate raw JSON.
2. Import the five matching files in [raw_data](raw_data/) into a fresh QuickMart database in Compass, once per collection. Alternatively use [cleaned_data](cleaned_data/), not both. Use Extended JSON for dates.
3. Connect mongosh securely and run `load('queries/validation.js')`; review checks before running `load('queries/indexes.js')`.
4. Run `load('queries/business_queries.js')` in a fresh shell session to reproduce the analytics.
5. Compare outputs with [independent results](query_results/independent_results.json); run `python verify_exports.py` for independent checks and recalculation.

The consolidated scripts select the QuickMart database explicitly and may differ in output formatting from the original interactive queries.

## Execution evidence

The student uploaded 22 screenshot files covering validation, operational analysis and financial analysis. Selected evidence:

- [Imported document counts](screenshots/Raw_Document_Count.png)
- [Referential integrity](screenshots/Referential_integrity.png)
- [Six unique indexes](screenshots/Unique%20Indexes.png)
- [Dark store performance](screenshots/Dark_Store_Performance.png)
- [Category profitability](screenshots/Category_profitability.png)
- [Final financial reconciliation](screenshots/Final_financial_reconciliation.png)

Independent results are Python recalculations, not raw MongoDB transcripts. The consolidated scripts were not independently rerun against Atlas.

## Limitations and AI disclosure

Store stress, cancellation quotas, discount distributions and product cost ratios are modeled assumptions, not empirical evidence. Contribution excludes fixed costs, taxes, fees, refunds and cancellation-related costs. Cost allocation is an accounting assumption. Proposed interventions require real operational data and controlled pilots.

ChatGPT assisted with dataset generation, query drafting, independent verification and documentation. The student executed database operations and provided exports and screenshots. Keep credentials out of version control.
