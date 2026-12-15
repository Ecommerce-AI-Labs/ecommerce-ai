# AgencyGrid Backend — Phase 3 API notes

Phase 3 expands the existing commerce, inventory, and finance APIs. All endpoints remain protected by the existing Supabase JWT authentication and business/store permission checks.

## Commerce

Base routes are scoped by store:

- `GET /stores/{store_id}/products` — supports `q`, `status`, `min_inventory`, `max_inventory`, `sort=title|inventory`, `direction=asc|desc`, `offset`, and `limit`.
- `GET /stores/{store_id}/products/{product_id}` — product detail, including synced variants.
- `GET /stores/{store_id}/orders` — supports date range, text search, minimum/maximum order total, and pagination.
- `GET /stores/{store_id}/orders/{order_id}` — order detail.
- `GET /stores/{store_id}/customers` — supports text search, `min_orders`, and pagination.
- `GET /stores/{store_id}/customers/{customer_id}` — customer detail.
- `GET /stores/{store_id}/commerce-summary` — order/customer/product counts and gross sales grouped by currency.

List endpoints return `items`, `total`, `offset`, `limit`, and `has_more`. Sales are deliberately grouped by currency; the API does not add USD, EUR, or other currencies together.

## Inventory

- `GET /inventory/stores/{store_id}/movements`
- `POST /inventory/stores/{store_id}/products/{product_id}/adjust`
- `GET /inventory/stores/{store_id}/alerts`
- `PUT /inventory/stores/{store_id}/products/{product_id}/alert`
- `GET /inventory/businesses/{business_id}/valuation`

Adjustments can be product-level or variant-level. A `variant_id` may match the synced Shopify variant ID or SKU. Variant-level adjustments update the local synced record and the inventory movement ledger. They do **not** call the Shopify Admin API in this phase; a later integration step must safely push and reconcile adjustments with Shopify to prevent a subsequent sync from overwriting a local-only change.

Valuation multiplies synced variant `inventory_quantity` by synced `unit_cost`, and groups values by currency. Units without unit-cost data are excluded from the monetary valuation and reported separately. The result is marked `complete`, `partial`, or `unavailable_unit_cost_data` accordingly.

## Finance

- `GET /businesses/{business_id}/finance/transactions`
- `POST /businesses/{business_id}/finance/transactions`
- `PATCH /businesses/{business_id}/finance/transactions/{transaction_id}`
- `DELETE /businesses/{business_id}/finance/transactions/{transaction_id}`
- `GET /businesses/{business_id}/finance/summary`
- `GET /businesses/{business_id}/finance/period-comparison`

Finance totals are grouped by currency and never combined across currencies. Period comparison accepts explicit `current_from`, `current_to`, `previous_from`, and `previous_to` timestamps. Transactions are an internal ledger; this phase does not automatically import or reconcile Shopify payouts, fees, refunds, taxes, or payment processor settlements. Do not treat the ledger as audited accounting data without reconciliation and accounting controls.

## Verification

Run from this directory:

```bash
PYTHONPATH=. pytest -q tests
PYTHONPATH=. python -c "from app.main import app; print(len(app.routes))"
```

The standalone root-level `test_openai.py` requires the optional `openai` package. The backend's maintained test suite is under `tests/`.
