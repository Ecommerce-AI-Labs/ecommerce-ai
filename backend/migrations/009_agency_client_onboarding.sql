CREATE TABLE IF NOT EXISTS agency_access_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agency_user_id VARCHAR(128) NOT NULL,
    business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    requested_access_level VARCHAR(32) NOT NULL DEFAULT 'analyst',
    message VARCHAR(1000),
    status VARCHAR(16) NOT NULL DEFAULT 'pending',
    reviewed_by VARCHAR(128),
    reviewed_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_agency_access_request UNIQUE (agency_user_id, business_id)
);
CREATE INDEX IF NOT EXISTS ix_agency_access_requests_agency_user_id ON agency_access_requests(agency_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_access_requests_business_id ON agency_access_requests(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_access_requests_status ON agency_access_requests(status);
