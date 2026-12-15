# Phase 8.4 — Agency Operations & Client Management

## Delivered
- `/dashboard/agency-operations` client operations dashboard using the existing dashboard shell and visual conventions.
- Operational client health derived from urgent or overdue open agency tasks; it is explicitly not presented as financial or customer-satisfaction scoring.
- Client task CRUD with status, priority, due date, optional active agency staff assignment, and audit logging.
- Internal agency client notes, scoped to the agency's own approved relationship.
- Staff workload summary based on open tasks assigned to active agency staff.
- API endpoints under `/agency/operations`.
- Migration `011_agency_client_operations.sql`.

## Access controls
- Every task and note is scoped by authenticated agency owner ID.
- Operations require an explicitly approved client relationship.
- Staff assignees must belong to the same agency and be active.
- A client cannot be selected by guessing its business ID without an approved relationship.
- Task mutations and note creation are audit logged.

## Limitations
- Notes are internal agency notes; they are not visible to the client account.
- Client health is a simple operational signal based on task urgency and overdue dates.
- No email delivery, calendar sync, recurring tasks, or external project-management integration is included.
