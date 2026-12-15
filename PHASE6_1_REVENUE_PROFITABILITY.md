# Phase 6.1 — Revenue & Profitability Intelligence

## Included

- Authenticated `GET /analytics/stores/{store_id}/profitability?days=30` endpoint (1–365 days).
- Currency-separated merchandise sales, recorded line-item discounts, units, cost coverage, cost of goods sold, gross profit and gross margin.
- Unit cost resolution from the order line item first, then the synced Shopify product variant (`unit_cost`).
- Gross profit and margin are withheld for a currency bucket whenever any sold line item in that period has an unknown or invalid unit cost.
- New `/dashboard/profitability` page with business/store/date selectors and cost completeness warnings.

## Calculation policy

Merchandise sales are computed as `quantity × unit price − recorded line-item discounts`. Cost of goods sold is `quantity × known unit cost`. Gross profit is merchandise sales less COGS, only when cost coverage is complete for the currency bucket.

This is **gross profit before refunds**, not net profit. The current persisted Shopify order schema does not store refunds, taxes, shipping, payment processing fees or full operating expenses. Those values are explicitly excluded and called out by the API/UI. Order-level totals are not used as a substitute for merchandise revenue because they can include taxes and shipping.

## API

`GET /analytics/stores/{store_id}/profitability?days=7|30|90`

Access requires the existing store-level `view_business` permission. Results are grouped by currency; currencies are never summed together.

## Remaining work

A subsequent data-model/sync phase should persist Shopify refunds and refund line items, tax and shipping allocations, payment fees, and dated cost history. Dated cost history is important because current variant cost is not necessarily the cost at the time an older order was fulfilled.
