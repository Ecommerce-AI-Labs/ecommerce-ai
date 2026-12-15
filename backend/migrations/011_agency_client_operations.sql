CREATE TABLE IF NOT EXISTS agency_client_tasks (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 agency_owner_user_id VARCHAR(128) NOT NULL,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 title VARCHAR(180) NOT NULL,
 description TEXT NOT NULL DEFAULT '',
 status VARCHAR(20) NOT NULL DEFAULT 'todo' CHECK(status IN ('todo','in_progress','blocked','done')),
 priority VARCHAR(16) NOT NULL DEFAULT 'normal' CHECK(priority IN ('low','normal','high','urgent')),
 due_date DATE,
 assigned_staff_id INTEGER REFERENCES agency_staff(id) ON DELETE SET NULL,
 created_by VARCHAR(128) NOT NULL,
 created_at DATETIME NOT NULL,
 updated_at DATETIME NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_client_tasks_owner ON agency_client_tasks(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_client_tasks_business ON agency_client_tasks(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_client_tasks_assignee ON agency_client_tasks(assigned_staff_id);
CREATE TABLE IF NOT EXISTS agency_client_notes (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 agency_owner_user_id VARCHAR(128) NOT NULL,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 body TEXT NOT NULL,
 created_by VARCHAR(128) NOT NULL,
 created_at DATETIME NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_client_notes_owner ON agency_client_notes(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_client_notes_business ON agency_client_notes(business_id);
