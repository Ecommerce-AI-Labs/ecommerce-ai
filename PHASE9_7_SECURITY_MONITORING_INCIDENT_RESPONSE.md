# Phase 9.7 — Security Monitoring & Incident Response Foundations

## Implemented
- Stateless ASGI telemetry middleware emits structured metadata events for HTTP 401/403/429 responses, 5xx responses, and slow requests.
- Generates a cryptographically random request correlation ID, or preserves a supplied ID only when it matches a strict 8–64 character allowlist; returns it in `X-Request-ID`.
- Logs method, bounded path, status, duration, and correlation ID only. It deliberately excludes request/response bodies, query strings, authorization and other headers, cookies, and client IP addresses.
- Middleware is stateless so behavior is consistent across workers; log aggregation and alerting belong in the deployment platform.

## Operational alert rules to configure
Create centralized log alerts for:
- repeated `http.security_rejection` events grouped by route and time window;
- elevated 401/403 rates and any unusual 429 spikes;
- `http.server_error` bursts and sustained `http.slow_request` events.

Route alerts to an on-call channel with a documented escalation path. Preserve logs in a restricted-access, tamper-resistant central sink with an approved retention schedule.

## Incident response runbook
1. Triage the correlated request IDs and event timestamps in the central log sink.
2. Determine affected routes, tenants, and accounts using application audit records; do not copy secrets or raw customer payloads into incident notes.
3. Contain by disabling compromised sessions/credentials, revoking affected integrations, or temporarily restricting the impacted route.
4. Preserve relevant logs and database audit records with access controls.
5. Rotate exposed credentials, restore safe service, and verify tenant isolation.
6. Record impact, root cause, remediation, and follow-up controls.

## Limitations / production requirements
- This change does not implement a distributed rate limiter, SIEM, alert delivery, automatic account lockout, IP reputation, or anomaly scoring.
- Alert thresholds must be tuned using real traffic to avoid false positives.
- Configure centralized structured logging, restricted access, retention, alert routing, and an incident owner before public launch.
- No penetration test or external security certification is implied.
