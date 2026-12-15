# Phase 9.0 — Security Baseline

## Implemented

- CORS uses an explicit origin allowlist derived from `FRONTEND_URL` and optional comma-separated `FRONTEND_URLS`; wildcard origins are not enabled.
- CORS methods and request headers are explicitly allowlisted.
- Development additionally permits `http://127.0.0.1:3000`; production does not add that development origin automatically.
- API responses receive `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, and `Cross-Origin-Resource-Policy` headers.
- Production responses receive HSTS. TLS termination and HTTPS enforcement must still be configured at the hosting platform / reverse proxy.
- Requests larger than `MAX_REQUEST_BODY_BYTES` are rejected with HTTP 413 before route processing, including streamed/chunked requests without `Content-Length` (completed in Phase 9.1). Default is 25 MiB to allow multipart overhead above the 20 MiB deliverable file limit.
- Supabase JWT verification already enforces signature, issuer, audience, expiry, not-before, subject and supported algorithms; retained and covered by existing tests.
- Job runner endpoint requires a configured `JOB_RUNNER_TOKEN`; Phase 9.1 adds constant-time comparison and rejects oversized supplied tokens.

## Configuration

- `ENVIRONMENT=production`
- `FRONTEND_URL=https://your-frontend.example`
- `FRONTEND_URLS=https://additional-trusted-origin.example` (optional)
- `MAX_REQUEST_BODY_BYTES=26214400`

Never put secrets in frontend environment variables or commit real `.env` files.

## Verification

- Security middleware + auth tests: 14 passed.
- Full backend suite: 350 passed, 919 warnings.
- `python -m compileall -q app`: passed.

## Known gaps / not yet production certification

- Body-size guard currently rejects requests with an oversized `Content-Length`; streaming/chunked bodies without that header still need an ASGI receive-byte limiter.
- No distributed rate limiting yet; production needs a shared Redis-backed or gateway-level limiter, not per-process memory counters.
- No automated dependency vulnerability scan / SAST / DAST / penetration test performed.
- CORS is not a substitute for CSRF protections if cookie-based authentication is introduced; current API auth uses bearer tokens.
- HSTS only affects clients after HTTPS is correctly configured. Confirm proxy TLS and trusted-host configuration before launch.
- Need a full tenant-isolation review across every router, file-storage malware scanning, secrets rotation, backup/restore tests, alerting, and incident-response procedures.
