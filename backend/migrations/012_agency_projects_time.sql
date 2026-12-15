CREATE TABLE IF NOT EXISTS agency_projects (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 agency_owner_user_id VARCHAR(128) NOT NULL,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 name VARCHAR(180) NOT NULL,
 description TEXT NOT NULL DEFAULT '',
 status VARCHAR(20) NOT NULL DEFAULT 'planned' CHECK(status IN ('planned','active','on_hold','completed','cancelled')),
 start_date DATE, due_date DATE, created_by VARCHAR(128) NOT NULL,
 created_at DATETIME NOT NULL, updated_at DATETIME NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_projects_owner ON agency_projects(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_projects_business ON agency_projects(business_id);
CREATE TABLE IF NOT EXISTS agency_project_milestones (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 project_id INTEGER NOT NULL REFERENCES agency_projects(id) ON DELETE CASCADE,
 title VARCHAR(180) NOT NULL, due_date DATE,
 status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','completed')),
 completed_at DATETIME, created_at DATETIME NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_project_milestones_project ON agency_project_milestones(project_id);
CREATE TABLE IF NOT EXISTS agency_time_entries (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 agency_owner_user_id VARCHAR(128) NOT NULL,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 project_id INTEGER REFERENCES agency_projects(id) ON DELETE SET NULL,
 staff_id INTEGER REFERENCES agency_staff(id) ON DELETE SET NULL,
 description VARCHAR(500) NOT NULL, work_date DATE NOT NULL,
 hours FLOAT NOT NULL CHECK(hours > 0 AND hours <= 24),
 billable BOOLEAN NOT NULL DEFAULT 1, created_by VARCHAR(128) NOT NULL,
 created_at DATETIME NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_time_entries_owner ON agency_time_entries(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_time_entries_business ON agency_time_entries(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_time_entries_project ON agency_time_entries(project_id);
