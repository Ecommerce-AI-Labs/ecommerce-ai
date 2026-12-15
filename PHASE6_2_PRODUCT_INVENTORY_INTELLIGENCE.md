# Phase 6.2 — Product & Inventory Intelligence

## Included
- Authenticated `GET /analytics/stores/{store_id}/products-inventory?days=30` endpoint.
- Product-level units sold and merchandise revenue from synced order line items.
- Current on-hand inventory from synced product/variant snapshots.
- Observed daily sales velocity and estimated days of inventory cover.
- Risk classifications: out of stock, critical (<=7 days), low stock (<=14 days), watch (<=30 days), dead stock (no sales in selected period), healthy.
- Summary counters and urgency-ranked product table in `/dashboard/product-inventory`.
- Navigation entry under Analytics.

## Methodology and limitations
- Velocity = units sold / selected period days.
- Days of cover = current on-hand stock / observed daily velocity. This is a simple run-rate estimate, not a demand forecast.
- Dead stock means no recorded sales in the selected period; it does not prove obsolescence.
- Inventory turnover ratio is intentionally not calculated because historical average inventory snapshots are not yet persisted.
- Product revenue is before discounts and refunds. Multi-currency amounts are not aggregated into a single total.
- Product matching uses Shopify product IDs where present, with a normalized title fallback.
- Results reflect the latest synced Shopify records, not a direct live query.

## API access
The endpoint uses the existing authenticated user dependency, store access check and `view_business` permission. No new credentials or environment variables are required.
