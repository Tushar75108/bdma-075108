# Final submission evidence and delivery checklist

## Academic deliverables

- Final Hybrid PowerPoint: ProcureIQ_Final_Hybrid.pptx (12 slides, speaker notes).
- Presentation backup: ProcureIQ_Final_Hybrid.pdf.
- Final End Term Report: ProcureIQ_Final_End_Term_Report.docx (17 pages).
- Beginner team guide: ProcureIQ_Simple_Team_Guide.docx (8 pages).

These documents were prepared separately. Binary files are not yet stored in this repository; upload the reviewed copies to this folder after confirming team details. Do not treat the filenames above as existing repository links.

## Technical evidence in this repository

- [Project README](../README.md)
- [Guarded data loader](../etl/load_atlas.py) and [reproduction instructions](../etl/README.md)
- [Data model](../documentation/MODEL.md)
- [Strict validators](../schemas/schema_validators.json)
- [Analytical query catalog](../queries/README.md)
- [Executable presentation aggregation](../queries/PS03_presentation_pipeline.json) and [observed results](../evidence/PS03_presentation_result.json)
- [Index benchmark evidence](../evidence/README.md)
- [Native Atlas dashboard](https://charts.mongodb.com/charts-project-0-xxvnliv/dashboards/fbfb6a72-8ea2-4968-9603-af6c1240d556)
- [Chart configuration](../queries/atlas_chart_config.json)
- [Materialized analytical snapshot](../data/dashboard_analytics.json)
- [Read-only reconciliation](../queries/atlas_dashboard_validation.mongosh.js)

## Verified live baseline

Read-only Atlas count checks on 13 December 2026: projects 906, suppliers 10,625, contract_awards 13,160, dashboard_analytics 357; total 25,048. No live data mutation needed. The guarded loader has been inspected but its fresh database write path has not been exercised in this closure milestone. Use a separate empty reproduction database, never the existing live dataset.

## Remaining student checks

- Confirm every member's name, roll number and speaking allocation.
- Confirm external reviewer access, dashboard layout, and PS03 denominator context.
- Record a two-minute demo and rehearse hotspot and backup switching.
- Confirm exact group repository, submission platform, and additional instructions not available from the damaged requirements PDF.
- Rehearse 12-minute presentation and five-minute Q&A; submit approved final files.

All historical award values are descriptive, not forecasts. The proposed USD 30,000 pilot is hypothetical. No credentials should be committed.
