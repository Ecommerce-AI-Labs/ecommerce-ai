# Phase 8.2 — Agency Client Management & Onboarding

## Delivered
- Agency users can submit client access requests with a requested access level and optional introduction message.
- Agencies can view request status and cancel pending requests.
- Business owners and admins can list pending requests for their business and approve or reject them.
- Approval creates or updates the existing approved `AgencyClientDB` relationship, so existing tenant access checks remain the source of truth.
- Every request, cancellation, approval and rejection is audit logged.
- Requests are scoped to the authenticated agency user or to a business owner/admin; client data is not exposed to an agency before approval.
- Dashboard route: `/dashboard/client-onboarding`.
- Migration: `backend/migrations/009_agency_client_onboarding.sql`.

## API
- `POST /agency/clients/requests`
- `GET /agency/clients/requests`
- `DELETE /agency/clients/requests/{request_id}`
- `GET /businesses/{business_id}/agency-access-requests`
- `POST /businesses/{business_id}/agency-access-requests/{request_id}/decision`

## Notes
- Business IDs are exchanged directly between the agency and client; the request form does not expose a directory of businesses.
- Only the client's owner or admin can review a request.
- Approval is explicit. Submitting a request never grants access.
- No automated email delivery is claimed; notifications can be integrated in a later phase.
