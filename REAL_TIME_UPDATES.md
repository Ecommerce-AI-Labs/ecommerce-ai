# AgencyGrid near-real-time updates

## Current behavior

- The dashboard layout mounts an authenticated client-side refresh bridge.
- It polls the same-origin `/api/agency/notifications` proxy every 15 seconds and when the browser regains focus.
- The Next.js proxy obtains the Supabase session on the server and forwards the bearer token to the backend. Tokens are never placed in browser JavaScript.
- When the notification feed changes, the client refreshes the current server-rendered route and emits `agencygrid:live-update` for components that want to react to the event.
- The UI reports whether polling is connected and shows the current unread notification count.
- Shopify inbound webhook events for order creation/payment/cancellation, product creation/update and inventory-level changes create concise notifications for business owners, admins and managers. Customer PII is not copied into notification messages or metadata.

## Important limitations

This is near-real-time polling, not a WebSocket or Server-Sent Events connection. Typical event visibility is within 15 seconds, subject to Shopify webhook delivery and backend availability.

The existing overview metric/revenue/product datasets in `src/lib/data.ts` are demonstration seed data. Refreshing the route does not turn those metrics into live Shopify aggregates. A separate data integration phase is required to replace those fixtures with tenant-scoped backend queries and live analytics.

## Shopify webhook topics

The backend currently surfaces these topics to the activity feed:

- `orders/create`
- `orders/paid`
- `orders/cancelled`
- `products/create`
- `products/update`
- `inventory_levels/update`

Shopify webhook signature validation and webhook-ID deduplication remain in place. The Shopify webhook secret must be configured and the corresponding topics must be subscribed in the Shopify app configuration.
