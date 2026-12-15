# Notifications & Activity Center

The dashboard route `/dashboard/notifications` provides a user-scoped activity feed backed by `GET /notifications`.

## Included
- Displays the latest 100 notifications visible to the authenticated user.
- Filters by all, unread, read, and notification category.
- Displays severity, category, business ID, and relative/absolute creation time.
- Marks individual notifications read with `POST /notifications/{notification_id}/read`.
- Marks all currently accessible unread notifications read with `POST /notifications/read-all`.
- Bulk marking checks current business access per business and never updates another user's notifications or inaccessible business notifications.

## API
- `GET /notifications?limit=100&unread_only=false`
- `POST /notifications/{notification_id}/read`
- `POST /notifications/read-all`

All routes require the existing authenticated session. The API returns only notifications owned by the current user and associated with businesses they can currently access.

## Current scope
This phase implements the activity center and read-state management. Per-category delivery preferences, email/push delivery, and a live websocket feed are not part of this phase.
