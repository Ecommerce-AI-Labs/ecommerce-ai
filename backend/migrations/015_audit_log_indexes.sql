-- Audit history pagination and tenant-scoped time-window queries.
CREATE INDEX IF NOT EXISTS ix_audit_logs_business_created_id
    ON audit_logs (business_id, created_at DESC, id DESC);
CREATE INDEX IF NOT EXISTS ix_audit_logs_business_action_id
    ON audit_logs (business_id, action, id DESC);
