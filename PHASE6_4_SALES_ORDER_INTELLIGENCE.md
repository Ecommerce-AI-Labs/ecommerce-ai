# Phase 6.4 — Sales & Order Intelligence

## Dashboard
- Route: `/dashboard/sales-intelligence`
- Select business, Shopify store, date range (7/30/90/180/365 days), and daily/weekly/monthly grouping.
- Displays order value, order count, average order value, units sold, and recorded line-item discounts.
- Currency buckets are kept separate throughout aggregation and display.

## API
`GET /analytics/stores/{store_id}/sales-trends?days=30&granularity=day`

`days` is 1–365. `granularity` is `day`, `week`, or `month`. Access is checked using the authenticated store membership and `view_business` permission.

## Data definitions and limitations
- Order value uses the persisted Shopify `total_price` field; depending on Shopify source configuration it may include taxes and shipping.
- Discounts include line-item `total_discount` or line-item discount allocations when available. Order-level discounts may be absent.
- The current `ShopifyOrder` persistence model does not retain financial status, refund records, cancellation status/timestamps, shipping/billing addresses, or traffic sessions. Therefore this phase does not claim refund/cancellation analysis, geographic analysis, or conversion rate.
- The page provides descriptive historical trends, not a sales forecast.
- Amounts in different currencies are never added together.

## Verification
Backend suite: `PYTHONPATH=. pytest -q --ignore=test_openai.py`.
