# AgencyGrid Phase 9.2 — Permissions & Tenant Isolation

## Implemented

- Deliverable reads now require an active business and a currently approved agency-client relationship.
- Client deliverable access validates the caller's business membership role against the supported role set; malformed or unsupported roles are denied.
- Deliverable approval/rejection/revision actions are limited to business owners, admins, and managers. Viewer members may read/download but cannot make approval decisions.
- Client invoice listings now exclude draft and void invoices. They also require an active business, a supported business membership role, and an approved agency relationship belonging to the invoice's agency owner.
- Invoice access checks enforce active business state and supported membership roles for client-side access. Draft and void invoices remain hidden from clients.
- Added regression tests for viewer review denial, invalid membership role denial, and client invoice confidentiality.

## Verification scope

Run the backend test suite with:

```bash
PYTHONPATH=. pytest -q --ignore=test_openai.py
PYTHONPATH=. python -m compileall -q app
```

The OpenAI integration test is excluded because it requires external OpenAI configuration. These tests do not constitute a live Supabase authorization test, independent penetration test, or production security certification.

## Remaining security work

- Complete a route-by-route authorization audit for all business, agency, staff, project, task, communication, billing, and file endpoints.
- Verify tenant isolation against production-like PostgreSQL constraints and concurrent requests.
- Add persistent audit coverage for all sensitive permission changes.
- Complete storage malware scanning and cloud object-storage isolation before production launch.
- Perform independent vulnerability scanning and penetration testing before launch.
