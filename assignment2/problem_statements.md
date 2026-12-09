# Business problem statements

## PS01 — Dark store operational efficiency
Stakeholder: Head of Operations. Decision: prioritize stores, zones and capacity interventions. Population: all 1,500 placed orders for cancellation and 1,380 delivered orders for lateness, January–June 2026 (UTC). Late means actual > promised minutes. Cancellation rate = cancelled / placed; late rate = late / delivered. Rank stores with at least 30 placed and delivered orders (analyst threshold, not statistical significance). Required fields: order_id, store_id, order_status, cancellation_reason, delivery times, peak_hour, distance, weather, store city and zone. Queries 13–17.

## PS02 — Revenue and contribution optimization
Stakeholder: Head of Finance and Category Management. Decision: review discount policy and product mix. Population: delivered orders and their embedded items, same period. Net revenue = gross sales − discounts. Contribution = net revenue − product cost − delivery − packaging. CM% = contribution / net revenue × 100. Allocate shared costs by line gross / order gross. Compare high revenue (strictly above dimension median) and weak margin (below weighted company margin). Required fields: customer segment, product category, quantities, transaction prices/costs, order gross/discount/net, delivery and packaging costs. Queries 18–23.
