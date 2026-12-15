# Phase 7 — Marketing Intelligence foundation

## Added
- Marketing performance dashboard at `/dashboard/marketing`.
- Authenticated endpoint: `GET /marketing/stores/{store_id}/performance?days=30` (7–365 days).
- Encrypted integration connection support for `meta_ads` and `google_ads` through the existing integration credential store.
- Meta Ads account-level insights: spend, impressions, clicks, purchase actions and purchase action value.
- Google Ads customer-level metrics: cost, impressions, clicks, conversions and conversion value.
- Synced Shopify order revenue displayed separately by currency.
- Provider errors are isolated and sanitized; credentials never appear in API responses.

## Required credentials
Save connections using `POST /integrations/connections` with `store_id`, provider, and credentials:

- `meta_ads`: `access_token`, `ad_account_id`; optional `currency`.
- `google_ads`: `access_token`, `developer_token`, `customer_id`; optional `login_customer_id`, `currency`.

Tokens must be issued by the relevant provider with appropriate reporting permissions. These are manually supplied credentials for this phase; OAuth authorization and token refresh are not implemented here.

## Metric caveats
- Meta and Google attribution models/windows differ; their conversion values must not be summed as if mutually exclusive.
- Provider spend currency must be verified against the ad account's actual billing currency.
- Shopify revenue is not yet joined to ad clicks/campaigns through a validated attribution model. The UI therefore does not claim blended ROAS or CAC.
- This first release retrieves account-level aggregates, not campaign/ad-set/ad creative breakdowns.
- The Google Ads API version may need updating as Google retires API versions; credentials and account eligibility depend on Google's developer-token approval.


## Phase 7.1 — Campaign Intelligence
See `PHASE7_1_CAMPAIGN_INTELLIGENCE.md` for campaign-level Meta Ads and Google Ads metrics, derived CPC/CPA/provider-reported ROAS, endpoint details and attribution limitations.

## Phase 7.2 — Attribution & Acquisition
See `PHASE7_2_ATTRIBUTION_ACQUISITION.md`. This adds order-level Shopify UTM/referral capture and attribution reporting while keeping unattributed revenue explicit. It does not calculate CAC or blended ROAS without validated campaign spend matching.


## Phase 7.4 — Marketing Automation

See `PHASE7_4_MARKETING_AUTOMATION.md` for store-scoped monitoring rules, on-demand evaluation, cooldowns, persisted evaluation history, API routes and scheduler integration notes. Apply migration `007_marketing_automation.sql`.
