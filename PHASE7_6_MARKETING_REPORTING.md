# Phase 7.6 — Marketing Reporting & Executive Intelligence

## Delivered

- Added `/dashboard/marketing-reports`, using the existing AgencyGrid dashboard shell, typography, form controls, cards, tables and responsive conventions.
- Business, Shopify store and reporting-window selection.
- Executive snapshot showing Shopify order attribution and connected advertising spend separately, grouped by currency.
- Shopify UTM/referral campaign breakdown with order counts and revenue.
- Meta and Google campaign performance tables using provider-reported spend, clicks, conversions, CPA and ROAS.
- AI executive report generation through the user's selected AI provider, with a structured request for an executive summary, campaign observations, risks, opportunities and a 30-day action plan.
- CSV export for the Shopify UTM/referral breakdown.
- Browser print-to-PDF support.
- Methodology and data-quality caveats displayed with the report.
- Added Marketing reports to Analytics navigation and removed an existing duplicate Marketing intelligence AI navigation entry.

## Data integrity safeguards

- Shopify UTM/referral revenue and ad platform spend are not presented as reconciled metrics.
- Spend remains grouped by provider currency; no currency conversion or cross-provider addition is performed.
- Meta and Google attribution are kept separate.
- CAC, incremental lift and verified blended ROAS are not claimed because spend allocation and acquisition matching are not validated.
- AI report generation uses the existing selected AI provider and its server-side credentials; no provider key is sent to the browser.

## Exports

- CSV: Shopify attribution groups (source, medium, campaign, currency, orders, revenue).
- PDF: browser print dialog; choose Save as PDF.

## Verification status

The backend is unchanged in this phase; the page consumes existing authenticated marketing campaign, attribution and AI-analysis endpoints. Run the frontend production build in the setup/QA phase because dependencies are not installed in this environment. Live Shopify, Meta, Google and AI-provider calls require the user's own connected accounts and credentials.
