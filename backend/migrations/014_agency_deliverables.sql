CREATE TABLE IF NOT EXISTS agency_deliverables (
 id SERIAL PRIMARY KEY, agency_owner_user_id VARCHAR(128) NOT NULL, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 title VARCHAR(180) NOT NULL, description TEXT NOT NULL DEFAULT '', status VARCHAR(24) NOT NULL DEFAULT 'pending',
 file_name VARCHAR(255), storage_key VARCHAR(80) UNIQUE, content_type VARCHAR(120), file_size INTEGER, uploaded_by VARCHAR(128) NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, reviewed_by VARCHAR(128), reviewed_at TIMESTAMP, review_comment TEXT
);
CREATE INDEX IF NOT EXISTS ix_agency_deliverables_owner ON agency_deliverables(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_deliverables_business ON agency_deliverables(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_deliverables_status ON agency_deliverables(status);
CREATE TABLE IF NOT EXISTS agency_deliverable_reviews (
 id SERIAL PRIMARY KEY, deliverable_id INTEGER NOT NULL REFERENCES agency_deliverables(id) ON DELETE CASCADE, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 actor_user_id VARCHAR(128) NOT NULL, action VARCHAR(24) NOT NULL, comment TEXT NOT NULL DEFAULT '', created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_agency_deliverable_reviews_deliverable ON agency_deliverable_reviews(deliverable_id);
