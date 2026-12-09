# QuickMart — Dark Store Performance & Order Profitability Optimization

BDMA Assignment 2 | Synthetic dataset preparation package

## Business problems

**PS01 — Operations:** Identify stores and zones with high late-delivery and cancellation rates, to prioritize capacity and service improvements. All orders, Jan–Jun 2026; delivered-only denominator for lateness, all orders for cancellation. Minimum 30 eligible orders per ranked store. Stakeholder: Head of Operations.

**PS02 — Finance:** Identify categories and customer segments with high net revenue and weak contribution margin, to prioritize discount and product-mix review. Delivered orders and line items, Jan–Jun 2026. Stakeholder: Head of Finance and Category Management. Compare revenue with dimension median and margin with portfolio weighted margin. Allocate order discounts, delivery and packaging by line gross share.

## Reproduce and import

1. Run `python generate_dataset.py` (Python 3.9+, no dependencies) if regeneration is needed.
2. Connect Compass to Atlas and create `quickmart_analytics`.
3. Create collections `customers`, `products`, `dark_stores`, `orders`, `deliveries` and import each matching JSON array from `raw_data/` once. Extended JSON dates should become BSON dates.
4. Compare actual counts with `generation_summary.json`; validate unique business IDs, references, status, dates, and order arithmetic before analysis. Do not treat this summary as MongoDB execution evidence.

## Relationships

Customers 1:N orders; dark stores 1:N orders; orders 1:N embedded items (each references a product); orders 1:0..1 deliveries (one for delivered orders only).

See `data_dictionary.md` and `generation_assumptions.md`. Data is synthetic and generated with AI assistance; the student should verify the code and results. No real company inference is supported. No credentials included. MongoDB import, analysis and final submission are pending.
