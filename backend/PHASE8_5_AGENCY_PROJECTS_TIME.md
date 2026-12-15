# Phase 8.5 — Agency Project & Time Management

Adds agency-owned projects scoped to explicitly approved client businesses, project milestones, milestone completion tracking, and staff-linked time entries with billable/non-billable classification.

## API
- `GET/POST /agency/projects`
- `POST /agency/projects/{project_id}/milestones`
- `PATCH /agency/projects/milestones/{milestone_id}?status=pending|completed`
- `GET/POST /agency/projects/time`

All endpoints require an authenticated user. Project and time queries are restricted to the agency owner's approved client relationships. A time entry's project must belong to the same agency and client. Staff assignments must refer to active staff in the same agency. Time is capped at 24 hours per entry and must be positive.

## Data
Migration `012_agency_projects_time.sql` creates project, milestone and time-entry tables. Time totals distinguish billable from non-billable hours; no invoice or revenue is inferred from hours.

## Dashboard
`/dashboard/agency-projects` adds project creation, milestone management, time logging, billable-hour summaries and project progress. Uses the existing AgencyGrid dashboard shell and same-origin authenticated backend proxy.

## Limitations
This phase records time and project progress; it does not yet generate invoices, enforce timer sessions, or calculate billable revenue. Frontend build and live Supabase integration require the later full integration pass.
