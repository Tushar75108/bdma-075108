# Validation and index benchmark

## Index experiment

Database: procureiq_lite. Query: top 20 Ethiopia FY2026 contracts valued USD 1–20M inclusive, ordered by contract value descending. Five unhinted runs before and five after creation of idx_market_year_value_esr.

| Metric | Before | After |
|---|---:|---:|
| Winning scan | COLLSCAN | IXSCAN |
| Blocking sort | Yes | No |
| Documents examined | 13,160 | 20 |
| Keys examined | 0 | 20 |
| Results returned | 20 | 20 |
| Median reported time | 11 ms | 0 ms |
| Mean reported time | 11.2 ms | 0.4 ms |
| Database index size | 806,912 bytes | 1,097,728 bytes |

Documents examined fell 99.85% (658:1 examination ratio). Extra index storage was 284 KiB. Equality fields borrower_country_code and fiscal_year precede contract_value_usd, which supports sorting and the range predicate.

## Evidence files

- [Measured runs](benchmark_runs.csv) and [summary](benchmark_summary.json).
- [Before](explain_before_extract.json) and [after](explain_after_extract.json) explain extracts: selected transcribed fields, not full raw server responses.
- [Reproduction query](reproduce_benchmark.js): read-only; the natural hint simulates a scan after index creation. Do not drop the live index.
- [PS03 observed result](PS03_presentation_result.json) and [aggregation](../queries/PS03_presentation_pipeline.json).
- [Local reconciliation](../data/lite_validation_report.json) and [analytical validation](../validation_report.json).

## Interpretation

Reported zero milliseconds reflects timer resolution, not zero latency. Cache and concurrent load were not controlled; returned counts, not exact IDs/order, were compared. Server timing excludes client round-trip. The improvement applies only to the tested query shape.
