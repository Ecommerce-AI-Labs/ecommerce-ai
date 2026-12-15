# Phase 7.3 — Marketing Optimization

## Delivered
- New authenticated endpoint: `GET /marketing/stores/{store_id}/optimization?days=30`.
- New dashboard route: `/dashboard/marketing-optimization`.
- Deterministic diagnostics for spend without clicks, clicks without provider-reported conversions, low conversion sample sizes, potential scale candidates, and materially below-peer campaign ROAS.
- Peer comparisons are restricted to the same ad provider account and currency.
- Each recommendation includes its observed evidence, priority, category, and suggested next action.
- The dashboard follows the existing AgencyGrid dashboard shell and styling conventions.

## Decision safeguards
- No automatic campaign, budget, bid, audience, or creative changes are made.
- Thresholds are transparent heuristics, not predictive AI or causal conclusions.
- Provider-reported ROAS and conversions remain subject to provider attribution models/windows.
- ROAS does not establish profitability; margin, refunds, fees, and operating costs are not fully included.
- Meta and Google metrics are not blended, and currencies are not converted.
- Low-volume data is surfaced as insufficient evidence rather than treated as a performance failure.

## Configuration
Uses the existing Meta Ads and Google Ads integrations. No new credentials or environment variables are introduced.
