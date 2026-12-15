# Phase 7.8 — Marketing Budget & Forecasting Intelligence

## Delivered
- Persistent per-store, per-provider, per-campaign budget records.
- Daily and lifetime budget types, currency, campaign name/ID, active dates and activation status.
- Authenticated list/create/update/delete API with store/business scoping and a dedicated `manage_marketing_budgets` permission for business owners, admins and managers.
- Dashboard route `/dashboard/marketing-budgets`, matching the existing AgencyGrid dashboard shell and component styling.
- Planned budget, matched provider-reported spend, budget consumption and a straight-line run-rate spend estimate. Summary totals are withheld as a consolidated amount when multiple currencies are present; mismatched or unknown provider currencies suppress spend comparisons.
- Currency mismatch warnings and explicit forecasting/attribution limitations.
- Duplicate campaign-budget prevention and date/amount validation.

## Forecast methodology
The dashboard estimates period-end spend as observed spend divided by elapsed days, multiplied by the selected reporting-window length. This is a linear run-rate estimate, not a machine-learning forecast. Daily budgets are multiplied by the selected reporting-window length; lifetime budgets use their entered total. Users should align the reporting period with the campaign flight. Spend is retrieved from the connected Meta/Google account and is subject to provider reporting delays and permissions.

## Safety and limitations
- No live advertising budgets, bids, campaigns or delivery settings are changed.
- Budget records are planning values maintained in AgencyGrid; they are not synchronized back to Meta or Google.
- Spend comparisons are valid only when campaign identity, reporting period and currency match.
- Cross-currency totals are not converted or presented as consolidated financial figures.
- OAuth/token refresh and live provider writes are outside this phase.

## Database
Apply `backend/migrations/008_marketing_campaign_budgets.sql` using the project's existing migration process. SQLAlchemy model: `MarketingCampaignBudgetDB`.
