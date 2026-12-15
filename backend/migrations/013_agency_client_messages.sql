CREATE TABLE IF NOT EXISTS agency_messages (
    id INTEGER PRIMARY KEY,
    business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    agency_owner_user_id VARCHAR(128) NOT NULL,
    sender_user_id VARCHAR(128) NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    read_at TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_agency_messages_business_id ON agency_messages(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_messages_agency_owner_user_id ON agency_messages(agency_owner_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_messages_sender_user_id ON agency_messages(sender_user_id);
CREATE INDEX IF NOT EXISTS ix_agency_messages_created_at ON agency_messages(created_at);
