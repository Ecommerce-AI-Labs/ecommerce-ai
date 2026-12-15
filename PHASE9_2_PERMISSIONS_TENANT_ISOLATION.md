# Phase 9.2 — Permissions & Tenant Isolation

See `backend/PHASE9_2_PERMISSIONS_TENANT_ISOLATION.md` for the implementation record, verification commands, and remaining security work.

## Phase 9.3 — API authorization audit (initial hardening)

- Global application-role enforcement now reads only Supabase server-controlled `app_metadata.role`.
- The top-level Supabase `role` claim (normally `authenticated`) and user-editable `user_metadata.role` cannot grant application administrator privileges.
- Added regression tests proving user-controlled claims cannot satisfy a global admin role and trusted `app_metadata` can.
- Endpoint classification audit: health/readiness are intentionally public; Stripe and Shopify inbound webhooks rely on provider signature verification; the job runner relies on its dedicated shared secret; OAuth callback relies on single-use, expiring, user/store-bound state; normal business and agency APIs use authenticated dependencies.
