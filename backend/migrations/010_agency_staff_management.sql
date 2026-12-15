CREATE TABLE IF NOT EXISTS agency_staff_invites (
  id INTEGER PRIMARY KEY,
  agency_owner_user_id VARCHAR(128) NOT NULL,
  email VARCHAR(320) NOT NULL,
  role VARCHAR(24) NOT NULL DEFAULT 'analyst',
  token_hash VARCHAR(64) NOT NULL UNIQUE,
  status VARCHAR(16) NOT NULL DEFAULT 'pending',
  invited_by VARCHAR(128) NOT NULL,
  expires_at TIMESTAMP NOT NULL,
  accepted_by VARCHAR(128),
  accepted_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_agency_staff_invites_owner ON agency_staff_invites(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_staff_invites_email ON agency_staff_invites(email);
CREATE TABLE IF NOT EXISTS agency_staff (
  id INTEGER PRIMARY KEY,
  agency_owner_user_id VARCHAR(128) NOT NULL,
  staff_user_id VARCHAR(128) NOT NULL,
  email VARCHAR(320) NOT NULL,
  role VARCHAR(24) NOT NULL DEFAULT 'analyst',
  status VARCHAR(16) NOT NULL DEFAULT 'active',
  invited_by VARCHAR(128) NOT NULL,
  created_at TIMESTAMP NOT NULL,
  updated_at TIMESTAMP NOT NULL,
  CONSTRAINT uq_agency_staff_user UNIQUE (agency_owner_user_id, staff_user_id)
);
CREATE INDEX IF NOT EXISTS ix_agency_staff_owner ON agency_staff(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_staff_user ON agency_staff(staff_user_id);
CREATE TABLE IF NOT EXISTS agency_staff_assignments (
  id INTEGER PRIMARY KEY,
  staff_id INTEGER NOT NULL REFERENCES agency_staff(id) ON DELETE CASCADE,
  business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
  access_level VARCHAR(24) NOT NULL DEFAULT 'analyst',
  created_by VARCHAR(128) NOT NULL,
  created_at TIMESTAMP NOT NULL,
  CONSTRAINT uq_agency_staff_client UNIQUE (staff_id, business_id)
);
CREATE INDEX IF NOT EXISTS ix_agency_staff_assignments_staff ON agency_staff_assignments(staff_id);
CREATE INDEX IF NOT EXISTS ix_agency_staff_assignments_business ON agency_staff_assignments(business_id);
