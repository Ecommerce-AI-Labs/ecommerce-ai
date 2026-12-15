# Phase 6.3 — Customer Intelligence

## Included
- Authenticated endpoint: `GET /analytics/stores/{store_id}/customers/intelligence?days=90`.
- Customer lifetime value and lifetime revenue by currency, derived from synced Shopify order totals.
- Repeat purchase rate and one-time/repeat customer counts.
- Customer recency with a transparent 60-day at-risk heuristic.
- First-observed order-month cohorts and top customer summary.
- Customer/store/business access checks using the existing tenant permission layer.
- Dashboard page: `/dashboard/customer-intelligence`.

## Metric semantics and limitations
- Lifetime calculations use all order history currently synced for the store; `days` controls the recent-activity window, not the lifetime calculation window.
- A customer is identified by Shopify customer ID, falling back to normalized email. Orders without either identifier are excluded from customer-level attribution.
- Amounts are grouped by currency and never summed across currencies.
- LTV is based on synced order totals. It is not a predictive future-value model and may include tax/shipping depending on Shopify's stored order total.
- Repeat purchase rate means customers with more than one synced order divided by identified customers in that currency.
- At-risk is a simple 60-day last-order recency rule, not a churn prediction.
- Cohorts show first observed order month and current repeat status. A true month-by-month cohort retention matrix requires complete historical order ingestion and is not represented here.
- The dashboard avoids displaying customer email addresses.

## API response
Returns `by_currency`, `top_customers`, `cohorts`, metric definitions and data limitations. All amounts remain currency-specific.
