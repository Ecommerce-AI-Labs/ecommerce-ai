# Phase 7.9 — Marketing Budget Allocation Intelligence

## Delivered
- AI-assisted campaign budget allocation proposals using the user's currently selected AI provider/model.
- Context includes provider-reported campaign spend, clicks, conversions and ROAS, plus saved AgencyGrid campaign budget records.
- Model context excludes customer identifiers, order-level personal data and integration credentials.
- Proposals are persisted in the existing `ai_recommendations` table and scoped to the authorized business and store.
- Review queue supports pending, accepted and dismissed states; decisions are recorded with timestamps and the reviewing user.
- Dedicated dashboard route `/dashboard/marketing-budget-optimization`, using the existing AgencyGrid dashboard shell and visual conventions.
- Proposal evidence records the reporting window, selected model metadata, campaign metrics and any matching saved budget values.
- Uses the existing `manage_marketing_budgets` permission for proposal generation, viewing and review decisions.

## Safety and methodology
- Approval records an internal decision only. It does not write to Meta Ads or Google Ads and does not change budgets, bids, targeting, creative or campaign status.
- Provider-reported ROAS is directional and is not proof of profitability or causal attribution.
- Campaigns are not combined across providers or currencies. Missing planned budgets are labelled as missing rather than inferred.
- AI output is advisory. Users must validate figures and recommendations in the source advertising account before taking action.
- No migration is required; the existing `ai_recommendations` table is reused.

## API
- `GET /marketing/stores/{store_id}/budget-allocation-proposals`
- `POST /marketing/stores/{store_id}/budget-allocation-proposals?days=30`
- `PATCH /marketing/stores/{store_id}/budget-allocation-proposals/{proposal_id}/decision`

## Dependency
A saved AI provider and model must exist in AI Model Settings. Meta/Google account connections must provide campaign metrics. No external ad account write permissions are required.
