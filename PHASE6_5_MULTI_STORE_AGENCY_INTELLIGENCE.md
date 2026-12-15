# Phase 6.5 — Multi-Store & Agency Intelligence

## Included
- Business-scoped portfolio endpoint: `GET /analytics/businesses/{business_id}/portfolio?days=30`.
- Authenticated business access and `view_business` permission enforcement.
- Aggregates active Shopify stores belonging to the selected business.
- Portfolio and per-store order value, order count, units and average order value.
- Currency-separated totals; no implicit FX conversion.
- Dashboard route: `/dashboard/agency-intelligence`.
- Date ranges: 7, 30, 90, 180 and 365 days.

## Data boundaries
- Reads synced Shopify orders, not live Shopify API data.
- Does not merge customer identities across stores.
- Does not consolidate profitability because complete cost coverage is not guaranteed.
- Does not aggregate across separate businesses in one request. An agency user must have approved access to each business and select its portfolio individually.
