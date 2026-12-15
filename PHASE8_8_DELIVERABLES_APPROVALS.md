# Phase 8.8 — Agency Deliverables & Client Approvals

## Delivered
- Agency-created deliverable records scoped to an approved agency-client relationship.
- Private file upload and download endpoints. Files are stored outside the web root in `AGENCY_DELIVERABLE_STORAGE_DIR` (default `./private_uploads/agency_deliverables`), with generated storage keys, restrictive local permissions, filename normalization, extension/MIME allowlists, basic file-signature checks, and a 20 MB limit.
- Supported formats: PDF, PNG, JPEG, WebP, CSV, TXT, DOCX and XLSX.
- Client business members can download and approve, reject, or request revisions after a file is uploaded.
- Review history and audit log events.
- Agency and client dashboard UI at `/dashboard/agency-deliverables`.
- Binary-safe authenticated Next.js API proxy handling for uploads and downloads.

## Access controls
- Agency creation/upload requires the authenticated agency owner and an active approved client link.
- Client review/download requires an active business membership and the same approved agency link.
- Agency cannot submit a client review on its own deliverable.
- File keys are random and never exposed to clients; files are served only through authenticated API routes.
- Client cannot review until a file is uploaded. Approved deliverables cannot be re-reviewed.

## Operations and deployment notes
- Apply migration `backend/migrations/014_agency_deliverables.sql`.
- Configure `AGENCY_DELIVERABLE_STORAGE_DIR` to a private persistent volume in production and ensure backups/retention are configured.
- Basic signature checks are not malware scanning. Production deployment should place an antivirus/content-scanning service in the upload pipeline before enabling external client uploads. Object storage with private buckets and short-lived signed downloads is recommended for multi-instance/cloud deployments.

## Not included
- Email/push notifications for approvals and revision requests.
- Malware scanning, versioned immutable file history, cloud object storage, and configurable per-tenant quotas.
