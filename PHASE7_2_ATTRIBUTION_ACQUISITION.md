# Phase 7.2 — Attribution & Acquisition Intelligence

## Included
- Persists Shopify order landing page, referrer, source and UTM fields when available.
- Persists Shopify customer journey first/last visit payloads when exposed by the connected Shopify API scope/version.
- Adds `/marketing/stores/{store_id}/attribution` with attributed/unattributed order and revenue totals, UTM campaign grouping, currency separation, and observed first/repeat order counts.
- Adds `/dashboard/attribution` using the existing AgencyGrid dashboard shell, component styles, typography, controls and responsive table patterns.
- Adds migration `backend/migrations/006_marketing_attribution.sql`.

## Attribution semantics
- Campaign grouping uses the latest recorded UTM values. First/last journey payloads are retained as source evidence but this page does not claim to reconstruct a complete multi-session path.
- Orders without available UTM/referral/landing data are explicitly shown as unattributed.
- Shopify-confirmed first/repeat order counts use `customerJourneySummary.customerOrderIndex` only when Shopify marks the journey as ready. A separate observed count uses the synced database and may undercount prior purchases if older orders were not synced.
- Revenue and ad spend are not combined. CAC, blended ROAS, incrementality and cross-platform campaign matching are intentionally not reported until spend coverage, currency and identity matching are validated.

## Migration
Apply `006_marketing_attribution.sql` after migrations 001–005. Review against the live PostgreSQL schema before deployment. Existing rows remain valid with null attribution fields; run a Shopify order sync to populate supported journey fields.

## External dependencies
Shopify documents `customerJourneySummary` as requiring `read_orders` (or the applicable marketplace/buyer membership order scope). The query also depends on the connected API version supporting these fields. Missing fields are handled as null. No live Shopify credentials are included or tested by this phase.
