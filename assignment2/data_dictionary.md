# Data dictionary

All fields required; only cancellation_reason may be null. MongoDB generates `_id` (ObjectId) on import. Dates use Extended JSON `$date`; Number denotes JSON numeric values (BSON numeric subtype may vary). Examples are illustrative.

## customers

| Field | Type | Meaning / constraints | Example |
|---|---|---|---|
| customer_id | String | Unique business ID | CUST0001 |
| customer_name | String | Fictional label | Synthetic Customer 001 |
| age | Integer | Age in years; 18–75 | 30 |
| city | String | Customer city; four modeled cities | Delhi |
| customer_segment | String | Budget / Convenience / Premium | Budget |
| membership_type | String | Standard / Plus | Standard |
| registration_date | Date | Registration timestamp UTC | 2024-01-01 |

## products

| Field | Type | Meaning / constraints | Example |
|---|---|---|---|
| product_id | String | Unique business ID | PRD001 |
| product_name | String | Product label | Apple |
| category | String | One of eight product categories | Fruits & Vegetables |
| selling_price | Number | INR per unit, positive | 100 |
| unit_cost | Number | INR per unit, nonnegative | 70 |
| shelf_life_days | Integer | Illustrative shelf life in days | 5 |
| product_status | String | Active | Active |

## dark_stores

| Field | Type | Meaning / constraints | Example |
|---|---|---|---|
| store_id | String | Unique business ID | ST01 |
| store_name | String | Fictional store label | QuickMart Dwarka |
| city | String | Store city | Delhi |
| zone | String | Store service zone | Dwarka |
| storage_capacity | Integer | Illustrative storage units | 2000 |
| employee_count | Integer | Headcount | 15 |
| delivery_partner_count | Integer | Partner headcount | 20 |
| operating_since | Date | Opening timestamp UTC | 2023-01-01 |

## orders

| Field | Type | Meaning / constraints | Example |
|---|---|---|---|
| order_id | String | Unique business ID | ORD00001 |
| customer_id | String | Reference customers.customer_id | CUST0001 |
| store_id | String | Reference dark_stores.store_id | ST01 |
| order_date | Date | Placed timestamp UTC | 2026-01-01 |
| order_status | String | Delivered / Cancelled | Delivered |
| payment_method | String | UPI / Card / Cash on Delivery / Wallet | UPI |
| gross_order_value | Number | Sum of line_gross, INR | 200 |
| discount_amount | Number | Order discount INR | 20 |
| net_order_value | Number | Gross minus discount; intended value for cancelled orders | 180 |
| total_product_cost | Number | Sum of line_product_cost; intended basket cost for cancelled orders | 140 |
| packaging_cost | Number | INR; zero if cancelled | 10 |
| cancellation_reason | String or null | Stock unavailable / Customer cancelled / Delivery capacity / Payment failure; null if delivered | null |
| items | Array | 1–5 distinct product line objects | [...] |
| items.product_id | String | Reference products.product_id | PRD001 |
| items.quantity | Integer | Units; 1–3 | 2 |
| items.selling_price | Number | Transaction unit price INR | 100 |
| items.unit_cost | Number | Transaction unit cost INR | 70 |
| items.line_gross | Number | Quantity × selling price INR | 200 |
| items.line_product_cost | Number | Quantity × unit cost INR | 140 |

## deliveries

| Field | Type | Meaning / constraints | Example |
|---|---|---|---|
| delivery_id | String | Unique business ID | DEL00001 |
| order_id | String | Unique reference to delivered order | ORD00001 |
| delivery_distance_km | Number | Distance in km; 0.5–5 | 2.5 |
| promised_delivery_minutes | Integer | 15 / 20 / 25 / 30 minutes | 20 |
| actual_delivery_minutes | Integer | Actual duration in minutes | 25 |
| delivery_cost | Number | Variable delivery cost INR; 20–80 | 45 |
| delivery_status | String | Delivered | Delivered |
| peak_hour | Boolean | Simulated peak hour flag | true |
| weather_condition | String | Clear / Rain / Hot | Clear |

## Product category domain

Fruits & Vegetables; Dairy & Eggs; Snacks & Beverages; Grocery & Staples; Frozen Foods; Personal Care; Household Essentials; Bakery & Breakfast.

City domain: Delhi, Gurugram, Noida, Bengaluru.
