# Phase 8.0 — Agency Client Portfolio Management

## Delivered
- New dashboard route: `/dashboard/client-portfolio`, integrated into the existing AgencyGrid dashboard shell and design system.
- Agency portfolio roster sourced exclusively from client businesses that explicitly approved the authenticated agency user's access.
- Search by client business name and reporting windows of 7, 30, 90, 180 and 365 days.
- Portfolio-level active store and synced order counts, plus revenue grouped by currency.
- Per-client access level, active store counts, Shopify store counts, order counts and currency-separated synced revenue.
- Agency user can remove their own approved agency-client relationship from the portfolio. This does not alter client memberships, business ownership, or another agency user's access.
- Audit log entry for agency portfolio access removal.

## Data and security boundaries
- Only active businesses with an approved `agency_clients` relationship for the authenticated agency user are included.
- No customer identities or order-level personal information are returned.
- Revenue is based on synced Shopify orders and is not a live platform query.
- Currencies are not converted or combined.
- No profit consolidation is claimed because complete cost coverage is not guaranteed.
- Client owners remain in control of granting and approving agency access levels.

## API
- `GET /agency/clients/portfolio?days=30&search=...`
- `DELETE /agency/clients/{business_id}`

No schema migration is required; existing approved agency-client relationships and audit logs are reused.
