# Final MongoDB model

Database: `procureiq_lite`. One document per contract (`contract_awards`, 13,160), source supplier ID (`suppliers`, 10,625), and referenced project (`projects`, 906). Each award embeds its bounded supplier allocation array, so financial amounts reconcile without joins. Project and supplier IDs are references to independent records; `$lookup` retrieves related project sector metadata and supplier identity profiles as needed. Project sectors are embedded. IDs are strings; monetary amounts and sector weights use Decimal128; signing dates use BSON Date; fiscal year and allocation count use integer types. Strict JSON schema rules were applied through Compass as confirmed by the user; independent server validator inspection was not available. Foreign keys and exact sum invariants were independently checked with Atlas aggregations.

Final index: `{borrower_country_code: 1, fiscal_year: 1, contract_value_usd: -1}` (`idx_market_year_value_esr`). Country and year equality predicates precede the value sort/range. Five identical unhinted executions before and after creation: 13,160 → 20 examined documents, 11 → 0 ms median reported time, 284 KiB additional index storage. See evidence. 0 ms reflects timer resolution.

The earlier `phase3_historical_design.md` describes the superseded full dataset and candidate index, not the final database.

## Derived chart collection
`dashboard_analytics` contains 357 materialized records across 14 dataset categories. It is not an authoritative financial collection and does not replace the three strict source schemas. The snapshot supports 20 native Atlas visuals. See [Atlas guide](ATLAS_CHARTS.md) for field definitions and refresh limitations.
