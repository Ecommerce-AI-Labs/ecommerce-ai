# Phase 8.7 — Agency Client Portal

## Delivered

- Added a client-facing `/dashboard/client-portal` workspace using the existing AgencyGrid dashboard shell and visual system.
- Added authenticated `GET /client-portal` endpoint.
- Portal visibility is based on active business membership for the signed-in user; agency access alone does not grant the client portal membership view.
- For an approved agency relationship, the portal exposes that business's shared projects, milestones, tasks, completed report metadata, recent conversation messages, and unread message count.
- Internal agency notes, staff workload, internal time entries, and report result payloads are not exposed.
- Client portal can send and read messages through the existing agency-client messaging API.
- Summary metrics include shared project count, open tasks, overdue tasks, and unread messages.

## Access and data boundaries

- Business list is derived from `BusinessMembershipDB.user_id` for the authenticated subject.
- Only active businesses are returned.
- Agency work is included only when an approved `AgencyClientDB` relationship exists for the business.
- Project, task, milestone, report, and message queries are constrained to the business and its approved agency owner.
- Reports are listed as metadata only; the stored report result is not returned.
- `AgencyClientNoteDB` is deliberately excluded because those notes are internal agency records.

## API

- `GET /client-portal`
  - Returns `clients[]` and aggregate `summary`.
  - Each client includes business identity, membership role, agency connection status, shared projects/milestones, tasks, completed report metadata, recent messages, and unread message count.

## Verification

- New client portal tests: 3 passed.
- Focused agency project/message/client portal regression tests: 9 passed.
- Full backend suite: 339 passed (`--ignore=test_openai.py`).
- Python compilation: passed.
- Frontend build: not run because `node_modules` is not installed in this project snapshot.
- Live Supabase/backend integration: not tested.

## Not included

- File attachments and shared file storage.
- Client-side editing of agency-created tasks, projects, milestones, or reports.
- Download/view of report result payloads; only completed report metadata is shown.
- Multi-agency selector for a single business.
