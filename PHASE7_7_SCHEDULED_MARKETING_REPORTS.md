# Phase 7.7 — Scheduled Marketing Reports

Adds `marketing_attribution_summary` as a first-class scheduled report type using the existing business report scheduler, report history, notifications and `report.completed` webhook delivery pipeline.

## Included
- Daily, weekly and monthly schedule support through the existing scheduler.
- Configurable 1–365 day Shopify attribution reporting window.
- Order counts and revenue grouped by UTM/referral source, medium, campaign and currency.
- Explicit unattributed order grouping and separate currency totals.
- Reuses existing report history, schedule pause/resume, owner/admin notifications and webhook delivery.
- Schedule creation UI exposes the marketing attribution report type in the existing Scheduled Reports page, retaining AgencyGrid dashboard styling.

## Data integrity
This scheduled snapshot reports Shopify order attribution fields available when the job runs. It does not include a historical advertising-spend ledger, provider-reported conversions, CAC, or blended ROAS. Currency totals are never converted or combined. A scheduler must call the existing authenticated `/jobs/run-due` endpoint as documented in `backend/SCHEDULED_REPORT_DELIVERY.md`.

## Setup
No new environment variables or database migration are required; the existing `report_schedules` and `reports` tables are reused. Apply the existing migrations as part of the normal deployment setup.
