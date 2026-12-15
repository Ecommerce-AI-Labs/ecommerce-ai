# Phase 9.3 — API Authorization Audit

## Implemented in this increment

- Hardened the global `require_role` dependency in `backend/app/security.py`.
- Global application roles are now read exclusively from Supabase's server-controlled `app_metadata.role` claim.
- The top-level Supabase `role` claim (commonly `authenticated`) and user-editable `user_metadata.role` are explicitly not accepted as application privileges.
- Added regression tests proving an attacker cannot obtain a global admin role by supplying a top-level or user metadata role, while a server-controlled application role is accepted.
- Reviewed unauthenticated route classes: health/readiness are intentionally public; Stripe and Shopify inbound webhooks use provider signature validation; the job runner uses its dedicated secret; OAuth callback uses a single-use, expiring state bound to the initiating user and store. Normal business and agency APIs use authentication and tenant access dependencies.

## Verification

- `PYTHONPATH=. pytest -q tests/test_auth_security.py`: 13 passed.
- `PYTHONPATH=. pytest -q --ignore=test_openai.py`: 359 passed.
- `PYTHONPATH=. python -m compileall -q app`: passed.

## Remaining audit work

This is an incremental authorization hardening pass, not a claim that every endpoint has undergone a manual security review or penetration test. Continue reviewing object-level access for every router, especially ID-based resource lookups, nested resource ownership, staff assignments, file downloads, and global administrative operations. Production OAuth/webhook validation and external security testing remain part of launch readiness.

## Follow-up

Phase 9.4 adds object-level authorization checks for delegated agency staff, client-specific task/time assignments, multi-agency message threads, client-portal memberships, and active-business listings. See `PHASE9_4_OBJECT_LEVEL_SECURITY.md`.
