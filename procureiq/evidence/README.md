# ProcureIQ Lite | Hour 8 performance evidence

## Measured result
Cluster0 / procureiq_lite / contract_awards. Same unhinted find query, five runs before and five after creation of `idx_market_year_value_esr`. The query retrieves the top 20 FY2026 Ethiopia contracts in the inclusive USD 1M–20M range. The dataset is already scoped to Works.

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

Document examination fell 99.8480% (658x fewer examined); mean reported time fell 96.43%. Added database index size: 290,816 bytes (284 KiB). All 24,691 documents and 10,848,136 BSON bytes remained unchanged in database stats.

## ESR design
Equality fields borrower_country_code and fiscal_year precede contract_value_usd, which serves both sort and range. MongoDB selected the index without a hint. The winning plan became LIMIT → FETCH → IXSCAN, with no separate SORT.

## Files
- benchmark_runs.csv: all ten measured runs
- explain_before_extract.json / explain_after_extract.json: selected fields transcribed from actual explain output, not full raw server responses
- benchmark_summary.json: derived KPIs and storage comparison
- reproduce_benchmark.js: optional read-only reproduction script; natural hint simulates a collection scan now that index exists

## Limitations
Reported 0 ms indicates timer resolution, not instantaneous execution. Five sequential runs per phase, no controlled cache or load conditions. Server timing excludes client round-trip. Returned counts match but baseline document IDs were not saved, so exact identity/order equality was not independently established. Results apply to this query shape only. No records or validators were intentionally modified. The index remains installed.
