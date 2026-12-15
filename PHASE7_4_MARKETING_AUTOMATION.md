# Phase 7.4 — Marketing Automation

## Included
- Store-scoped marketing monitoring rules for provider-reported spend, clicks, conversions and ROAS.
- Rule creation, listing, pause/activate and deletion with `manage_alerts` authorization.
- On-demand rule evaluation against Meta and Google campaign metrics.
- Cooldown windows to reduce repeated alerts.
- Persisted evaluation history, including the campaign and observed metric that triggered each rule.
- Dashboard route: `/dashboard/marketing-automation`.

## Evaluation semantics
- Spend is expressed in the connected ad account's configured reporting currency.
- ROAS is the provider-reported conversion value divided by provider-reported spend.
- Provider and currency context is retained on each trigger; Meta and Google values are not blended.
- Missing metric values do not trigger rules.
- Evaluations only create a record of matching rules. They do not alter budgets, bids, targeting or creative.

## Recurring execution
Evaluation is currently on demand. A deployment scheduler can call the authenticated
`POST /marketing/stores/{store_id}/automation/evaluate?days=30` endpoint at the desired
interval using an appropriately authorized service account. This phase does not add a
public unauthenticated job endpoint or silently grant a scheduler user permissions.

## Migration
Apply `backend/migrations/007_marketing_automation.sql` before using this feature.
