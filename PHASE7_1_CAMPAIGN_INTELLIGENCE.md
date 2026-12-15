# Phase 7.1 — Campaign Intelligence

## Added
- Dashboard at `/dashboard/campaign-intelligence`, linked from the existing Analytics navigation and using the same dashboard shell, typography, control styling, cards, borders and responsive table conventions as the existing Marketing Intelligence page.
- Authenticated endpoint: `GET /marketing/stores/{store_id}/campaigns?days=30` (7–365 days).
- Meta Ads campaign-level insights: campaign ID/name, spend, impressions, clicks, purchase conversions and purchase conversion value.
- Google Ads campaign-level GAQL metrics: campaign ID/name/status, spend, impressions, clicks, conversions and conversion value.
- Derived CPC, CPA and provider-reported ROAS at campaign level. Metrics are calculated only when their denominators are non-zero.
- Business/store access enforcement and encrypted credentials reused from Phase 7.0.
- Provider errors are isolated and sanitized; tokens are not returned.

## Metric definitions and caveats
- CPC = provider-reported spend / clicks.
- CPA = provider-reported spend / provider-reported conversions.
- ROAS = provider-reported conversion value / provider-reported spend. It is not independently reconciled to Shopify purchases.
- Meta and Google use different attribution models and conversion windows. Do not combine their conversion totals or conversion values as if mutually exclusive.
- Budget pacing is intentionally omitted because this connection layer does not consistently retain campaign budget and pacing history.
- Up to 500 campaign rows are requested per provider for the selected period.
- Provider currency must be verified against the connected ad account's billing currency.

## Credentials
Uses existing `meta_ads` and `google_ads` integration credentials configured in Phase 7.0. No additional secrets or environment variables are required.
