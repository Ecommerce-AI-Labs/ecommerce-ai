# AgencyGrid Webhook Management

The dashboard route is `/dashboard/webhooks`. Users with the `manage_webhooks` business permission can create, list, enable/disable, test, and delete outbound webhook endpoints.

## Supported events

- `alert.triggered`
- `report.completed`
- `inventory.low_stock`
- `order.created`
- `product.updated`

Endpoints must use public HTTPS URLs. Localhost, private, link-local, and cloud metadata destinations are rejected. Redirects are not followed. Each endpoint has a unique signing secret; the secret is returned only at creation time and is encrypted at rest.

## Signature verification

Each request includes `X-Webhook-Timestamp` and `X-Webhook-Signature`. The signature is `sha256=` followed by the HMAC-SHA256 hex digest of `timestamp + "." + raw_request_body`, keyed by the endpoint secret. Verify against the exact raw body before parsing JSON, and reject stale timestamps to mitigate replay attacks.

Endpoints are automatically disabled after 10 consecutive failed deliveries. The dashboard exposes the last delivery time, HTTP status, latest error, and consecutive failure count.

## API

- `GET/POST /businesses/{business_id}/webhook-endpoints`
- `PATCH/DELETE /businesses/{business_id}/webhook-endpoints/{endpoint_id}`
- `POST /businesses/{business_id}/webhook-endpoints/{endpoint_id}/test`

The Next.js dashboard uses the authenticated same-origin `/api/agency/*` proxy. Backend authorization remains authoritative.
