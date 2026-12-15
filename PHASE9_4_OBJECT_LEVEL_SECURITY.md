# Phase 9.4 — Object-Level Security

## Scope

This increment hardens authorization at the individual business, agency, staff-assignment, project, task, time-entry, and message-thread level. It builds on the global-role and tenant-isolation work in Phases 9.2 and 9.3.

## Changes

### Delegated agency staff access

- `app/tenant_access.py` now validates delegated staff access against the underlying agency staff record and explicit `AgencyStaffAssignmentDB` row.
- A delegated staff member must be active, assigned to the requested business, and backed by the agency owner's still-approved client relationship.
- The assignment's access level is authoritative; a stale or elevated role stored on the delegated `AgencyClientDB` row cannot grant extra permissions.
- Revoked client approval, removed assignment, or suspended staff status blocks further business access.

### Staff assignment object scoping

- Agency task creation and updates validate that assigned staff belongs to the same agency and has an active assignment to the task's specific client business.
- Time-entry creation applies the same business-specific assignment check. Staff assigned to Client A cannot be attached to Client B's tasks or time entries.

### Agency message threads

- Message access now validates the caller through `require_business_access` before selecting a thread.
- Agency-side users can access only their own approved agency-client thread.
- A client connected to multiple agencies must specify `agency_user_id`; the API returns HTTP 409 rather than selecting an arbitrary first agency and potentially exposing the wrong private thread.
- Explicit selection is checked against an approved relationship; unknown or unapproved agency IDs return 404.

### Client portal and active-tenant listings

- The client portal includes each approved agency workspace rather than arbitrarily selecting the first relationship. Project, task, and recent-message records identify the relevant agency user so the client can select the correct message thread.
- Client portal membership roles are restricted to the supported business roles (`owner`, `admin`, `manager`, `viewer`). Invalid role strings do not receive portal data.
- Agency task, project, and time-entry listings now exclude inactive businesses as well as unapproved tenant relationships.

## Regression coverage

Added tests cover:

- Staff access role derived from the explicit assignment rather than a stale delegated grant.
- Staff access revoked after assignment removal, owner/client approval revocation, or staff suspension.
- Cross-client task and time-entry staff assignment attempts.
- Multi-agency message thread selection and rejection of unapproved agency identifiers.
- Client portal aggregation across multiple approved agencies and invalid membership-role rejection.

## Verification

- Backend tests excluding `test_openai.py`: **368 passed** across five batches; no failures.
- `PYTHONPATH=. python -m compileall -q app`: passed.
- Frontend type-check was not run because `node_modules` is not installed; no dependency installation was performed.
- `test_openai.py` remains excluded because it requires external OpenAI configuration.

## Remaining security work / limitations

- This phase is code-level authorization hardening, not a penetration test or production security certification.
- No live Supabase, Shopify, Stripe, Meta, or Google integration test was performed.
- A full external dependency/vulnerability scan and production deployment review remain outstanding.
- Object-level security should be re-audited after final frontend/backend integration and before launch.
