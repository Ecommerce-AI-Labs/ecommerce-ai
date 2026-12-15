# Phase 8.1 — Agency Performance Intelligence

## Delivered
- New dashboard route: `/dashboard/agency-performance`.
- Authenticated endpoint: `GET /agency/clients/performance?days=30&search=`.
- Compares each approved, active client business against the immediately preceding equal-length period.
- Provides client-level and store-level order/revenue comparisons.
- Keeps each currency separate; no FX conversion or cross-currency aggregation.
- Percentage changes are null when the prior period has no baseline.
- Adds executive portfolio summaries and searchable client comparisons.
- Uses the existing agency dashboard shell and visual conventions.

## Data boundaries
- Only approved agency-client links for the authenticated agency user are included.
- Only active businesses and active stores are included.
- Metrics use synced Shopify orders, not live platform queries.
- Revenue is gross order value; refunds, taxes, fees and costs may not be fully represented.
- No cross-client customer identity stitching or profit consolidation is performed.

## API
`GET /agency/clients/performance?days=30&search=client`

`days` must be between 1 and 365. Search is optional and matches business names.
