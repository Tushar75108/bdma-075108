# Final MongoDB model

Database: `procureiq_lite`. One document per contract (`contract_awards`, 13,160), source supplier ID (`suppliers`, 10,625), and referenced project (`projects`, 906). Each award embeds its bounded supplier allocation array, so financial amounts reconcile without joins. Project and supplier IDs are references to independent records; `$lookup` retrieves related project sector metadata and supplier identity profiles as needed. Project sectors are embedded. IDs are strings; monetary amounts and sector weights use Decimal128; signing dates use BSON Date; fiscal year and allocation count use integer types. Strict JSON schema rules were applied through Compass as confirmed by the user; independent server validator inspection was not available. Foreign keys and exact sum invariants were independently checked with Atlas aggregations.

Final index: `{borrower_country_code: 1, fiscal_year: 1, contract_value_usd: -1}` (`idx_market_year_value_esr`). Country and year equality predicates precede the value sort/range. Five identical unhinted executions before and after creation: 13,160 → 20 examined documents, 11 → 0 ms median reported time, 284 KiB additional index storage. See evidence. 0 ms reflects timer resolution.

The earlier `phase3_historical_design.md` describes the superseded full dataset and candidate index, not the final database.

## Derived chart collection
`dashboard_analytics` contains 357 materialized records across 14 dataset categories. It is not an authoritative financial collection and does not replace the three strict source schemas. The snapshot supports 20 native Atlas visuals. See [Atlas guide](ATLAS_CHARTS.md) for field definitions and refresh limitations.

## Design boundaries
Embedding allocation rows enables single-contract retrieval and atomic reconciliation. If allocations became unbounded or independently updated at high frequency, use a separate allocation collection to avoid document growth and contention; BSON documents have a 16 MiB limit. Referencing supplier and project metadata avoids repeated updates but joins cost additional work. A fully flat allocation model duplicates contract fields and risks double-counting whole-contract values; a fully referenced model adds joins for routine award totals. The derived dashboard is a dated snapshot: refresh only after source reconciliation and regenerate the complete materialization consistently, rather than assuming chart auto-refresh recalculates aggregates.
