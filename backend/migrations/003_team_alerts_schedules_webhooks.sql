-- 003: team invitations, alerts, scheduled reports and webhooks
-- Generated from app/feature_models.py. Requires 001_saas_foundation.sql.

CREATE TABLE business_invites (
	id SERIAL NOT NULL, 
	business_id INTEGER NOT NULL, 
	email VARCHAR(320) NOT NULL, 
	role VARCHAR(32) NOT NULL, 
	token_hash VARCHAR(64) NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	invited_by VARCHAR(128) NOT NULL, 
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	accepted_by VARCHAR(128), 
	accepted_at TIMESTAMP WITHOUT TIME ZONE, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE, 
	UNIQUE (token_hash)
);

CREATE INDEX ix_business_invites_business_id ON business_invites (business_id);
CREATE INDEX ix_business_invites_email ON business_invites (email);

CREATE TABLE alert_rules (
	id SERIAL NOT NULL, 
	business_id INTEGER NOT NULL, 
	store_id INTEGER NOT NULL, 
	name VARCHAR(180) NOT NULL, 
	metric VARCHAR(32) NOT NULL, 
	rule_type VARCHAR(16) NOT NULL, 
	params JSON NOT NULL, 
	severity VARCHAR(16) NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	cooldown_hours INTEGER NOT NULL, 
	last_triggered_at TIMESTAMP WITHOUT TIME ZONE, 
	created_by VARCHAR(128) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE, 
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE INDEX ix_alert_rules_business_id ON alert_rules (business_id);
CREATE INDEX ix_alert_rules_store_id ON alert_rules (store_id);

CREATE TABLE alert_events (
	id SERIAL NOT NULL, 
	rule_id INTEGER NOT NULL, 
	business_id INTEGER NOT NULL, 
	store_id INTEGER NOT NULL, 
	severity VARCHAR(16) NOT NULL, 
	message TEXT NOT NULL, 
	value FLOAT, 
	expected FLOAT, 
	status VARCHAR(16) NOT NULL, 
	details JSON NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	acknowledged_by VARCHAR(128), 
	acknowledged_at TIMESTAMP WITHOUT TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(rule_id) REFERENCES alert_rules (id) ON DELETE CASCADE, 
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE INDEX ix_alert_events_business_created ON alert_events (business_id, created_at);
CREATE INDEX ix_alert_events_business_id ON alert_events (business_id);
CREATE INDEX ix_alert_events_rule_id ON alert_events (rule_id);

CREATE TABLE report_schedules (
	id SERIAL NOT NULL, 
	business_id INTEGER NOT NULL, 
	created_by VARCHAR(128) NOT NULL, 
	title VARCHAR(180) NOT NULL, 
	report_type VARCHAR(48) NOT NULL, 
	parameters JSON NOT NULL, 
	frequency VARCHAR(16) NOT NULL, 
	next_run_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	last_run_at TIMESTAMP WITHOUT TIME ZONE, 
	last_status VARCHAR(16), 
	last_report_id INTEGER, 
	is_active BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE INDEX ix_report_schedules_business_id ON report_schedules (business_id);
CREATE INDEX ix_report_schedules_next_run_at ON report_schedules (next_run_at);

CREATE TABLE webhook_endpoints (
	id SERIAL NOT NULL, 
	business_id INTEGER NOT NULL, 
	url VARCHAR(1000) NOT NULL, 
	secret_encrypted TEXT NOT NULL, 
	events JSON NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_by VARCHAR(128) NOT NULL, 
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	last_delivery_at TIMESTAMP WITHOUT TIME ZONE, 
	last_status_code INTEGER, 
	last_error VARCHAR(255), 
	consecutive_failures INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE INDEX ix_webhook_endpoints_business_id ON webhook_endpoints (business_id);

CREATE TABLE inbound_webhook_events (
	id SERIAL NOT NULL, 
	provider VARCHAR(32) NOT NULL, 
	external_id VARCHAR(180) NOT NULL, 
	topic VARCHAR(100) NOT NULL, 
	store_id INTEGER, 
	received_at TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_inbound_webhook_provider_external UNIQUE (provider, external_id)
);

CREATE INDEX ix_inbound_webhook_events_store_id ON inbound_webhook_events (store_id);

