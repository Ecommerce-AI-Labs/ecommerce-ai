# Phase 8.3 — Agency Team & Staff Management

## Delivered
- Agency owner can invite staff by email and assign manager, analyst or viewer roles.
- Invitation tokens are random, hashed at rest, expire after seven days and are returned only once for the owner to share through their chosen channel.
- Invite acceptance requires an authenticated account whose email matches the invitation.
- Agency owners can list staff, assign approved client accounts, unassign clients, suspend/reactivate staff and remove staff.
- Client assignments are permitted only when the agency owner already has explicit client-approved access.
- Assigned staff receive an agency access link at the selected viewer/analyst/manager level. Suspending or removing staff revokes delegated links.
- Audit events are recorded for invites, acceptance, assignment, unassignment, suspension, reactivation and removal.
- Dashboard route: `/dashboard/agency-team`.
- Migration: `backend/migrations/010_agency_staff_management.sql`.

## API
- `GET /agency/team`
- `POST /agency/team/invites`
- `POST /agency/team/invites/accept`
- `POST /agency/team/{staff_id}/assignments`
- `DELETE /agency/team/{staff_id}/assignments/{business_id}`
- `PATCH /agency/team/{staff_id}/status`
- `DELETE /agency/team/{staff_id}`

## Security and limitations
- Team management is scoped to the authenticated agency owner; staff cannot manage their employer's team.
- No email delivery provider is configured in this phase. The invitation token must be securely shared by the agency owner; it is never stored in plaintext.
- Delegated staff access uses the existing tenant access layer. Client access remains limited to assigned business records.
- Agency role labels describe the team role; actual business permissions are constrained by the assigned client access level.
