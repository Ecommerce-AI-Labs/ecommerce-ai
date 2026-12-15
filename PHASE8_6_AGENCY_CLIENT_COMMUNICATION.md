# Phase 8.6 — Agency Client Communication

- Added client-scoped agency message threads at `/dashboard/agency-messages`.
- Authenticated users may read and send messages only where an approved agency-client relationship exists and they are either the agency owner or an authorized member of the client business.
- Messages are scoped by business and agency owner; read timestamps are updated when the recipient opens the thread.
- Message creation is audit logged.
- Message body length is capped at 10,000 characters; empty messages are rejected.
- Attachments are intentionally not enabled in this release. A secure attachment implementation needs object storage, malware scanning, content-type/size validation, signed download URLs and retention controls.
- Migration: `013_agency_client_messages.sql`.
