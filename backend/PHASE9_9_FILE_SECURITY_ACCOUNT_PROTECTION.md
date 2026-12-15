# Phase 9.9 — File Security & Account Protection

## Implemented

- Added centralized deliverable payload validation for PDF, PNG, JPEG, WebP, UTF-8 text/CSV, DOCX and XLSX uploads.
- DOCX/XLSX are now validated as OOXML ZIP archives rather than accepting any file beginning with a ZIP signature.
- OOXML validation rejects malformed archives, encrypted entries, path traversal, symlinks, excessive entry counts, oversized expanded members, excessive total expansion and suspicious compression ratios; archive CRCs are checked without extracting files to disk.
- Text and CSV validation checks the entire payload for UTF-8 validity and disallowed control characters rather than checking only the first bytes.
- Upload filenames reject control characters to reduce header and audit-log injection risk.
- Existing authorization, 20 MB upload cap, random storage keys, private file permissions, private/no-store downloads and DB-failure cleanup remain in place.

## Security boundaries and production requirements

- Signature/structure checks are not malware scanning. Before public production use, place uploads in quarantine and scan them with a maintained malware-scanning service (for example, ClamAV or a managed scanning pipeline) before making them downloadable.
- Keep uploaded objects outside the web root and use private object storage in multi-instance deployments. The current local storage implementation is not a shared durable object store.
- Supabase remains the identity/session authority. Immediate session revocation and refresh-token lifecycle must be enforced through Supabase; local JWT verification alone cannot revoke an already-issued token.
- Configure MFA for privileged accounts and enforce provider-side password, breached-password and session policies in Supabase.

## Verification

Run the focused deliverable tests and Python compilation. Full-suite and deployment-level security testing remain separate release gates.
