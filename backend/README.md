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

## AgencyGrid feature implementation status (2026-12-15)

The current implementation adds the following API foundations:

- Team membership inspection, invitations, invite acceptance/revocation and ownership transfer (`app/routers/team.py`). Invitation tokens are returned once and stored as SHA-256 hashes.
- Shopify product, order and customer read APIs with tenant-scoped filtering and pagination (`app/routers/commerce.py`).
- Inventory adjustment ledger, stock movement history and low-stock threshold configuration (`app/routers/inventory.py`). Adjustments currently update the local synchronized inventory record; remote Shopify inventory mutation is not yet wired.
- Financial transaction CRUD and period-filterable summary (`app/routers/finance.py`). This is an internal ledger and is not yet reconciled against Shopify payouts or accounting-provider feeds.
- Persistent AI conversation/message storage and recommendation accept/dismiss state (`app/routers/ai_conversations.py`). Message persistence is implemented; assistant response generation and recommendation generation still need to be connected.

New schema objects are defined in `app/feature_models.py`. Apply `migrations/004_inventory_finance_ai.sql` after reviewing the target database schema. Existing migrations are not automatically executed by application startup.

The alerts, scheduled-report API, job runner and webhook endpoint/inbound-webhook API modules remain pending and are deliberately not mounted in `app/main.py` until their implementations and tests are complete. Do not treat this build as production-ready.

## Phase 4 — Pluggable AI model providers

AgencyGrid now includes a model-provider layer with these adapters:

- **Ollama** (`/api/tags`, `/api/chat`) for locally hosted models.
- **OpenAI-compatible** (`/models`, `/chat/completions`) for OpenAI and compatible inference servers.
- **Anthropic** (`/v1/messages`) for Claude models.

Authenticated endpoints:

- `GET /ai/providers` — read the current user's provider/model selection (never returns API keys).
- `PUT /ai/providers` — save provider, endpoint, model ID, and optionally an API key.
- `GET /ai/providers/models` — discover models from the configured provider.
- `POST /ai/providers/test` — test connectivity and return a bounded model list.

Run migration `migrations/005_ai_provider_configs.sql` before using provider settings. Set `APP_ENCRYPTION_KEY` to a Fernet key (generate one with `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`) so third-party API keys are encrypted at rest. Do not commit the key.

For Ollama, use `http://127.0.0.1:11434` when the AgencyGrid API runs on the same computer as Ollama. If the API runs in a cloud host, `127.0.0.1` refers to that host, not the user's PC; connect through a private, secured network endpoint or run the API locally. Never expose Ollama directly to the public internet.

Model IDs are discovered from the provider. The UI/backend must use the exact returned identifier (for example, `qwen3.1:7b` only if that exact tag appears in the Ollama model list). Conversations remain stored independently of provider choice; assistant message metadata records the provider and model used for each response.

### Scheduled report types

Business report schedules support four report types:

- `business_summary` — period revenue and order totals, compared with the previous matching period. Parameters: `period_days` (1–365, default 7).
- `sales_performance` — sales totals and per-store average order value, compared with the previous matching period. Parameters: `period_days` (1–365, default 30).
- `inventory_snapshot` — product counts, tracked/untracked inventory, units on hand, out-of-stock items, and low-stock items. Parameters: `low_stock_threshold` (0–10000, default 5).
- `customer_insights` — aggregate customer counts, repeat-customer rate, total/average lifetime spend, and total customer orders. No parameters; personal customer contact details are not included.

Create schedules with `POST /businesses/{business_id}/report-schedules`. Schedules run through the existing background job runner and publish a report-ready notification to business owners and admins.
