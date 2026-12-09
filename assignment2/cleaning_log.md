# Data preparation and validation log

The data was generated clean by design; no artificial defects or corrective updates were required. Independent Python comparison of every exported business record against the raw files passed after ignoring MongoDB `_id` and normalizing equivalent UTC date strings. Original exports are preserved unchanged in `cleaned_data/`.

| Collection | Raw | Exported | Differences |
|---|---:|---:|---:|
| customers | 300 | 300 | 0 |
| products | 100 | 100 | 0 |
| dark_stores | 12 | 12 | 0 |
| orders | 1500 | 1500 | 0 |
| deliveries | 1380 | 1380 | 0 |
| Total | 3292 | 3292 | 0 |

Independent checks passed for unique business IDs, one delivery per delivered order and none for cancelled orders, customer/store city matching, valid product references, cancellation reason consistency, order and line arithmetic (half-paise tolerance), and nonnegative discount within gross value. `verify_exports.py` reproduces these checks. `queries/validation.js` covers additional missing/type/range checks in MongoDB; retain actual console evidence. Six unique indexes were confirmed in screenshot 10. Not every MongoDB validation output was supplied; no fabricated execution logs are included.
