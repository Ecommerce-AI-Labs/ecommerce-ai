# Phase 9.5 — Application & Infrastructure Hardening

## Implemented

- Hardened user-configurable AI provider endpoints against SSRF to private, loopback, link-local, reserved and cloud metadata destinations.
- Endpoint hostnames are resolved during provider configuration/use; any non-global resolved address is rejected. Explicit loopback is retained only for Ollama so a self-hosted backend can reach its local Ollama instance.
- Disabled HTTP redirects on model discovery and inference requests so a permitted endpoint cannot redirect requests to a protected destination.
- Deliverable uploads continue to enforce the global request-body cap, a 20 MiB route cap, an extension/content-type allowlist, content signatures, random storage keys and private file permissions.
- Added rollback cleanup so a failed database commit does not leave an unreferenced uploaded file behind; old files are removed only after a successful metadata commit.
- Added regression tests for private IPs, link-local metadata, hostnames resolving to private addresses, and the supported local Ollama endpoint.

## Verification

- Focused provider and deliverable tests: 15 passed.
- Full backend suite and Python compilation are recorded in the phase handoff after execution.

## Remaining launch requirements

- DNS validation at application level cannot fully eliminate DNS-rebinding races between resolution and socket connection. Production deployment should add network egress controls that deny private, link-local and metadata ranges, with a narrowly scoped exception for the configured Ollama host.
- Persistent object storage and malware scanning are still required for production deliverable uploads.
- Rate limiting should be enforced at the reverse proxy/API gateway or with a shared Redis-backed limiter; process-local counters are not sufficient across multiple workers.
- Run dependency scanning and an external penetration test before public launch.
