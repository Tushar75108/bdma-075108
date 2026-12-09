# Reconciliation report

Query 23 screenshot confirms actual MongoDB results: order and line revenue both INR 2,009,700.25; order and line contribution both INR 432,731.44; both differences zero at two decimal places. Independent Python recomputation from exports agrees. The allocation weight sums to one within each order because line gross sums equal order gross. Shared discount, delivery and packaging costs are therefore allocated once. Category-level displayed values may differ by a few paise when individually rounded; use unrounded values for portfolio totals.

1,500 placed = 1,380 delivered + 120 cancelled. 1,380 deliveries = 822 on time + 558 late. All store counts reconcile to the portfolio. Financial analysis excludes cancelled orders. Full recalculated output: `query_results/independent_results.json`. This is independent Python output, not a MongoDB transcript. Screenshot 22 is the actual Q23 execution evidence.
