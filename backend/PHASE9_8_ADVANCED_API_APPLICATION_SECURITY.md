# Phase 9.8 — Advanced API & Application Security

## Implemented

- Added a bounded sliding-window API rate limiter keyed by the direct ASGI peer address.
- Added a stricter independent limit for `/auth` routes.
- Added `429` responses with `Retry-After`, `X-RateLimit-Limit`, and `X-RateLimit-Remaining` headers.
- Added environment settings `API_RATE_LIMIT_PER_MINUTE` (default `300`) and `AUTH_RATE_LIMIT_PER_MINUTE` (default `10`). Both must be positive integers.
- The in-process key store has a configurable hard bound and removes expired buckets before evicting an old entry.
- The limiter deliberately ignores client-supplied `X-Forwarded-For` to prevent trivial identity spoofing.
- Registered the limiter inside security-event telemetry so rejected requests are visible as HTTP 429 security events.
- Added tests for API throttling, separate authentication throttling, spoofed forwarded headers, and bounded state.

## Deployment constraints

This limiter is process-local. It is useful as an application-level safety net, but it is not a distributed quota: multiple workers or replicas each maintain independent counters. Production must also enforce rate limits at a trusted reverse proxy/API gateway or use a shared Redis-backed limiter. If operating behind a proxy, configure the proxy to enforce limits using the real client address; do not trust arbitrary forwarded headers in this middleware. Tune limits for legitimate Shopify webhook bursts and scheduled jobs at the edge rather than globally disabling protection.

## Deferred production work

- Shared Redis/API-gateway quotas and endpoint-specific policies.
- External WAF/bot management and DDoS protection.
- Malware scanning and persistent object storage for uploaded deliverables.
- External dependency scanning and penetration testing.
- End-to-end security verification in the deployed environment.

## Configuration

```env
API_RATE_LIMIT_PER_MINUTE=300
AUTH_RATE_LIMIT_PER_MINUTE=10
```

The values are defaults, not a substitute for load testing and per-route capacity planning.
