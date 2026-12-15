# Phase 8.9 — Agency Billing & Client Invoicing

Implemented agency-owned client invoices, line items, tax calculation, invoice issuance, payment recording, outstanding balances, voiding eligible unpaid invoices, and recurring retainer templates. Client users with an active business membership can view invoices only while the originating agency relationship remains approved.

## API
- `GET/POST /agency/billing` — list and create invoices
- `POST /agency/billing/{id}/send` — issue a draft invoice
- `POST /agency/billing/{id}/payments` — record a payment against an issued invoice
- `POST /agency/billing/{id}/void` — void an unpaid draft/sent invoice
- `GET/POST /agency/billing/retainers` — manage recurring retainer templates

## Scope and limitations
Payment records are manual bookkeeping entries, not payment processing. Retainers are recurring billing templates only; automatic invoice generation and collection are not enabled. Invoices are not yet downloadable as PDF or sent by email. Existing Stripe billing remains for AgencyGrid SaaS subscriptions and is not conflated with agency-to-client invoices.

Apply migration `013_agency_billing_invoices.sql` before using these endpoints.
