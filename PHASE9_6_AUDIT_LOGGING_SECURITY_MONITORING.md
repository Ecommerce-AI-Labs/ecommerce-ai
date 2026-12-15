# Phase 9.6 — Audit Logging, Security Monitoring & Incident Response

## Implemented
- Added a centralized audit utility that bounds event metadata and removes sensitive-key values (passwords, tokens, API keys, authorization, cookies, payment/card fields and common PII fields).
- Added defensive redaction for bearer strings and common API-token formats, bounded nesting, list sizes and string lengths.
- Added `GET /businesses/{business_id}/audit-logs` with strict business membership/agency access checks, `view_business` permission, tenant filtering, bounded page size (1–100), descending cursor pagination and action/resource filters.
- Added composite indexes for tenant/time and tenant/action audit queries.
- Added regression tests for redaction, persistence through the centralized helper and tenant isolation.

## Important boundaries
- Existing feature routes already write audit rows using legacy local helpers. The new central `record_audit` utility is available for migrating those call sites incrementally; it does not silently rewrite every existing audit writer.
- Audit logs are business-scoped. Events with no business context (for example, a global authentication failure) are not exposed through this business endpoint and need a separately governed platform-security event sink before launch.
- Audit events are not a tamper-proof ledger. Production deployments should restrict database write access, ship security events to an append-only external log/SIEM, alert on privileged changes and suspicious authentication patterns, and monitor log pipeline health.
- Retention must be configured to the business/legal policy. No automatic deletion job is enabled by this phase. A controlled retention job should delete only records older than the approved retention window and preserve any legal hold.
- Never log request bodies, Authorization headers, raw invitation/OAuth tokens, API keys, payment credentials, or full customer records. Existing legacy audit detail payloads should be reviewed before production.

## Operational incident response checklist
1. Revoke affected sessions/credentials and rotate provider/webhook secrets.
2. Disable compromised users and revoke agency/client access links.
3. Preserve application, database and infrastructure logs before cleanup.
4. Identify affected business IDs, actors, resources and time window from audit events.
5. Contain suspicious integrations/webhooks and verify outbound network controls.
6. Record remediation and notify affected parties under the applicable legal policy.

## Verification
Run `PYTHONPATH=. pytest -q tests/test_audit_security.py tests/test_team.py` and `PYTHONPATH=. python -m compileall -q app` from `backend/`.
