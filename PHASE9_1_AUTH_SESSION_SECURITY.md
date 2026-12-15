# Phase 9.1 — Authentication & Session Security

## Implemented

- Supabase JWT verification continues to enforce the configured issuer, `authenticated` audience, signature, expiry, not-before, non-empty subject, and an explicit algorithm allowlist (`RS256`, `ES256`, `HS256`).
- Access-token input is capped at 16 KiB before JWT parsing to bound attacker-controlled parser work.
- Job-runner credentials are compared with `hmac.compare_digest` rather than ordinary string equality; oversized supplied tokens are rejected before comparison.
- Request-body middleware now enforces the configured byte limit for both declared `Content-Length` and streamed/chunked bodies without that header. It buffers no more than the configured limit and replays accepted request chunks to downstream handlers.
- Tests cover oversized and accepted chunked bodies, oversized access tokens, job-token rejection, and the existing auth/job regression paths.

## Session revocation boundary

Supabase access tokens are signed JWTs. This API verifies them locally and does not maintain a per-token revocation list or call Supabase Auth on every request. A token that has not expired may remain usable until expiry unless the application adds an online session-revocation check or short-lived token policy. Refresh-token revocation and user sign-out should be performed through Supabase Auth. Do not represent local JWT verification as immediate session revocation.

## Operational requirements

- Use a unique, high-entropy `JOB_RUNNER_TOKEN` (at least 32 random bytes) and rotate it if exposed.
- Keep Supabase secrets server-side; never ship the JWT secret or service-role key to browser code.
- Configure access-token lifetime and refresh-token/session policies in Supabase.
- TLS must terminate securely at the hosting platform or reverse proxy.

## Verification

- Focused auth, job-runner, and middleware tests: 22 passed.
- Full backend suite: 354 passed, 919 warnings (run with `--ignore=test_openai.py`).
- Python compilation: passed.
- No live Supabase integration, frontend build, external vulnerability scan, or penetration test was performed.
