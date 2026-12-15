# Phase 6 — Live Commerce Analytics

The dashboard overview now reads authenticated analytics from the AgencyGrid backend instead of the previous seeded demonstration metrics.

## API

`GET /analytics/stores/{store_id}/overview?days=7`

- Requires a valid user session and `view_business` permission for the store.
- Supports 1–365 days and compares the selected period with the immediately preceding period of equal length.
- Returns gross sales and order counts grouped by currency, average order value per currency, daily sales, top products, and synced customer/product counts.
- Never combines amounts in different currencies.
- Profit and conversion rate are explicitly unavailable until complete cost/refund and analytics-session data are connected.

## Dashboard

The overview discovers businesses and Shopify stores through authenticated API calls, lets the user select the business/store and 7/30/90-day range, and fetches the matching analytics. No demonstration revenue, conversion or profit numbers are presented as live values.

## Data freshness

Analytics are calculated from the most recently synced Shopify records in the AgencyGrid database. They are not a direct live query to Shopify. Use the existing Shopify sync/webhook mechanisms to keep the local data current.
