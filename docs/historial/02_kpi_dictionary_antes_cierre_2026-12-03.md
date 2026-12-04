# KPI Dictionary — provisional definitions

All definitions must be validated against raw table cardinalities and date rules before final use.

| KPI | Proposed definition | Grain / source | Important caveat |
|---|---|---|---|
| Orders placed | `COUNT(DISTINCT order_id)` where purchase timestamp falls in the selected period | order / `orders` | Separate canceled and unavailable orders in reporting |
| Delivered orders | Count of distinct orders with `order_status = 'delivered'` | order / `orders` | Status alone does not guarantee all delivery timestamps are present |
| Item gross value | Sum of `order_items.price` across item rows | item / `order_items` | Not profit, not net recognized revenue; excludes freight |
| Freight charged | Sum of `order_items.freight_value` | item / `order_items` | Keep separate from product value |
| Payment amount | Sum of `order_payments.payment_value`, first aggregated to order | payment / `order_payments` | Can differ from item value + freight; investigate discrepancies |
| Average order item value | Total item gross value / distinct orders with item rows | order aggregate | Not necessarily invoice-level average from payment ledger |
| On-time delivery rate | Delivered orders with non-null actual + estimated delivery dates and actual <= estimated / eligible delivered orders | order / `orders` | Report missing delivery dates separately |
| Delivery delay days | Actual customer delivery date - estimated delivery date, in days | order / `orders` | Only meaningful when both timestamps exist; values may be negative |
| Mean review score | Average review score under a documented per-order review aggregation rule | review/order | Some orders may have multiple or missing reviews |
| Repeat-customer rate | Distinct `customer_unique_id` values with 2+ orders / distinct `customer_unique_id` values in scope | customer / `customers` + `orders` | Historical sample window truncates lifetime purchasing |

## Data contracts
- Use `customer_unique_id` for repeat purchasers, not per-order `customer_id`.
- Document eligible populations and filters for every metric.
- Prefer named staging/aggregate models to ad hoc joined reporting queries.
- Do not label item totals as 'revenue' without an accounting-specific definition.
