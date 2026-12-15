# Backend: new features

Run the suite with `PYTHONPATH=. pytest`. Apply `migrations/003_team_alerts_schedules_webhooks.sql`
after 001 and 002 (generated from `app/feature_models.py`).

## New environment variables

| Variable | Purpose |
|---|---|
| `JOB_RUNNER_TOKEN` | Shared secret for `POST /jobs/run-due` (header `X-Job-Token`). Endpoint returns 503 until set. |
| `SHOPIFY_WEBHOOK_SECRET` | Verifies inbound Shopify webhooks. Falls back to `SHOPIFY_CLIENT_SECRET`. |
| `INVITE_TTL_DAYS` | Invitation lifetime, default `7`. |

`APP_ENCRYPTION_KEY` (already required) also encrypts webhook signing secrets.

## Endpoints

**Team & roles** (`app/routers/team.py`)
- `GET  /businesses/{id}/me`: caller's role and permissions
- `POST/GET /businesses/{id}/invites`, `DELETE /businesses/{id}/invites/{invite_id}`
- `POST /invites/accept` `{token}`: invitee redeems; email must match the invite
- `POST /businesses/{id}/transfer-ownership` `{user_id}` (owner only)

**Alerts** (`app/routers/alerts.py`), metrics: `revenue`, `orders`, `average_order_value` (daily, from synced
orders, last complete UTC day vs prior 28), and `low_stock`. Rule types: `anomaly` (robust median/MAD) and `threshold`.
- `POST/GET /businesses/{id}/alerts/rules`, `PATCH/DELETE .../rules/{rule_id}`
- `POST .../alerts/evaluate`, `GET .../alerts/events`, `POST .../events/{id}/acknowledge`

**Scheduled reports** (`app/routers/schedules.py`): `daily|weekly|monthly` `business_summary` reports.
- `POST/GET /businesses/{id}/report-schedules`, `PATCH/DELETE .../{schedule_id}`

**Webhooks**
- Outbound: `/businesses/{id}/webhook-endpoints` (+ `/{id}/test`). Events: `alert.triggered`, `report.completed`.
  Each delivery is signed: `X-Webhook-Signature: sha256=HMAC(secret, "<X-Webhook-Timestamp>.<body>")`.
- Inbound: `POST /webhooks/shopify` (HMAC-verified, de-duplicated by webhook id).

**Jobs**: `POST /jobs/run-due` runs due scheduled reports and evaluates all active alert rules. Call it every
5-15 minutes from any scheduler, e.g.
`curl -X POST -H "X-Job-Token: $JOB_RUNNER_TOKEN" https://your-api/jobs/run-due`.

**Integrations**: `GET /integrations/providers`, `POST /integrations/connections/{store_id}/{provider}/test`;
new providers `woocommerce` (`store_url`, `consumer_key`, `consumer_secret`) and `klaviyo` (`api_key`).

## Known limits
- Invitation emails are not sent (no mail service in the project). The create response returns the raw token once;
  deliver it in a link to the frontend, which calls `/invites/accept`.
- Alerts and reports use UTC days, not the business timezone.
- WooCommerce/Klaviyo have clients and connection testing but no data sync yet.
- Shopify `orders/*` and `products/*` webhooks are recorded but do not trigger an incremental sync yet.
  Privacy topics notify admins; they do not erase data automatically.
- Webhook URLs are checked for public addresses at save time and again at send time, but a hostile DNS server
  could still rebind between the check and the connection; use an egress proxy for stronger isolation.
