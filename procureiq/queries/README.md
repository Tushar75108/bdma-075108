# MongoDB analytical query catalog

| File | Purpose |
|---|---|
| [PS01_overview.json](PS01_overview.json) | Global demand, annual trends and market rankings |
| [PS02_PS03_suppliers.json](PS02_PS03_suppliers.json) | Supplier concentration and Indian participation |
| [PS03_presentation_pipeline.json](PS03_presentation_pipeline.json) | Presentation aggregation; [observed result](../evidence/PS03_presentation_result.json) |
| [PS04_commercial.json](PS04_commercial.json) | Contract size and procurement method analysis |
| [PS05_strategy.json](PS05_strategy.json) | Target market metrics and strategic screening |
| [quality.json](quality.json) | Data quality audit |
| [atlas_chart_config.json](atlas_chart_config.json) | Manual native Atlas Charts configuration |
| [atlas_dashboard_validation.mongosh.js](atlas_dashboard_validation.mongosh.js) | Read-only snapshot reconciliation |

The JSON catalogs document MQL pipelines. Equivalent Python MQL builders and local calculations are in [services/](../services/): analytics, supplier_intelligence, commercial, strategy and quality. The strategy module calculates eligibility, tied percentiles, weighted scores and sensitivity after aggregation. Use the appropriate pipeline array with db.contract_awards.aggregate(...) in mongosh or Atlas. Run validation against the intended database; adapt its database name for reproduction. Do not modify the live collections.

The [chart snapshot](../data/dashboard_analytics.json) is a materialized dataset. See the [Atlas guide](../documentation/ATLAS_CHARTS.md) for chart fields and setup, and [benchmark evidence](../evidence/README.md) for index testing.
