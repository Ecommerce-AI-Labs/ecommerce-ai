-- AgencyGrid MVP initial schema. Run once against an empty Supabase public schema.
-- Generated from the SQLAlchemy model definitions shipped with this backend.
BEGIN;
CREATE TABLE businesses (
	id SERIAL NOT NULL,
	name VARCHAR(180) NOT NULL,
	legal_name VARCHAR(220),
	currency VARCHAR(3) NOT NULL,
	timezone VARCHAR(64) NOT NULL,
	created_by VARCHAR(128) NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	is_active BOOLEAN NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE customers (
	id SERIAL NOT NULL,
	customer_id VARCHAR NOT NULL,
	name VARCHAR NOT NULL,
	email VARCHAR NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (customer_id),
	UNIQUE (email)
);

CREATE TABLE insights (
	id SERIAL NOT NULL,
	question VARCHAR NOT NULL,
	answer VARCHAR NOT NULL,
	confidence_score FLOAT,
	timestamp TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id)
);

CREATE TABLE products (
	id SERIAL NOT NULL,
	name VARCHAR NOT NULL,
	price FLOAT NOT NULL,
	cost FLOAT NOT NULL,
	quantity INTEGER NOT NULL,
	PRIMARY KEY (id)
);

CREATE TABLE recommendations (
	id SERIAL NOT NULL,
	action VARCHAR NOT NULL,
	impact FLOAT NOT NULL,
	priority INTEGER NOT NULL,
	timestamp TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id)
);

CREATE TABLE agency_clients (
	id SERIAL NOT NULL,
	agency_user_id VARCHAR(128) NOT NULL,
	business_id INTEGER NOT NULL,
	access_level VARCHAR(32) NOT NULL,
	approved_by VARCHAR(128),
	approved_at TIMESTAMP WITHOUT TIME ZONE,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_agency_business UNIQUE (agency_user_id, business_id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE ai_conversations (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	user_id VARCHAR(128) NOT NULL,
	title VARCHAR(200) NOT NULL,
	is_archived BOOLEAN NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE audit_logs (
	id SERIAL NOT NULL,
	business_id INTEGER,
	actor_user_id VARCHAR(128) NOT NULL,
	action VARCHAR(100) NOT NULL,
	resource_type VARCHAR(64) NOT NULL,
	resource_id VARCHAR(128),
	details JSON NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE SET NULL
);

CREATE TABLE business_memberships (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	user_id VARCHAR(128) NOT NULL,
	role VARCHAR(32) NOT NULL,
	invited_by VARCHAR(128),
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_business_user UNIQUE (business_id, user_id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE notifications (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	user_id VARCHAR(128) NOT NULL,
	category VARCHAR(48) NOT NULL,
	title VARCHAR(180) NOT NULL,
	message TEXT NOT NULL,
	severity VARCHAR(16) NOT NULL,
	read_at TIMESTAMP WITHOUT TIME ZONE,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	metadata_json JSON NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE orders (
	id SERIAL NOT NULL,
	order_id VARCHAR NOT NULL,
	customer_id VARCHAR NOT NULL,
	product_name VARCHAR NOT NULL,
	quantity INTEGER NOT NULL,
	price FLOAT NOT NULL,
	cost FLOAT NOT NULL,
	order_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	UNIQUE (order_id),
	FOREIGN KEY(customer_id) REFERENCES customers (customer_id)
);

CREATE TABLE reports (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	created_by VARCHAR(128) NOT NULL,
	report_type VARCHAR(48) NOT NULL,
	title VARCHAR(180) NOT NULL,
	parameters JSON NOT NULL,
	result JSON,
	status VARCHAR(24) NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	completed_at TIMESTAMP WITHOUT TIME ZONE,
	PRIMARY KEY (id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE stores (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	name VARCHAR(180) NOT NULL,
	platform VARCHAR(32) NOT NULL,
	external_store_id VARCHAR(180),
	domain VARCHAR(255),
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	is_active BOOLEAN NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_platform_external_store UNIQUE (platform, external_store_id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE subscriptions (
	id SERIAL NOT NULL,
	business_id INTEGER NOT NULL,
	provider VARCHAR(24) NOT NULL,
	provider_customer_id VARCHAR(180),
	provider_subscription_id VARCHAR(180),
	plan_key VARCHAR(48) NOT NULL,
	status VARCHAR(32) NOT NULL,
	current_period_start TIMESTAMP WITHOUT TIME ZONE,
	current_period_end TIMESTAMP WITHOUT TIME ZONE,
	cancel_at_period_end BOOLEAN NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE,
	UNIQUE (provider_customer_id),
	UNIQUE (provider_subscription_id)
);

CREATE TABLE ai_messages (
	id SERIAL NOT NULL,
	conversation_id INTEGER NOT NULL,
	business_id INTEGER NOT NULL,
	user_id VARCHAR(128) NOT NULL,
	role VARCHAR(16) NOT NULL,
	content TEXT NOT NULL,
	evidence JSON NOT NULL,
	confidence FLOAT,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(conversation_id) REFERENCES ai_conversations (id) ON DELETE CASCADE,
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE analytics_snapshots (
	id SERIAL NOT NULL,
	store_id INTEGER NOT NULL,
	snapshot_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	metrics JSON NOT NULL,
	data_quality JSON NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_analytics_snapshot_store_day UNIQUE (store_id, snapshot_date),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE integration_connections (
	id SERIAL NOT NULL,
	store_id INTEGER NOT NULL,
	provider VARCHAR(40) NOT NULL,
	credentials_encrypted TEXT,
	scopes JSON NOT NULL,
	status VARCHAR(24) NOT NULL,
	last_synced_at TIMESTAMP WITHOUT TIME ZONE,
	last_error TEXT,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	updated_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	CONSTRAINT uq_store_provider UNIQUE (store_id, provider),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE oauth_states (
	state VARCHAR(128) NOT NULL,
	provider VARCHAR(40) NOT NULL,
	store_id INTEGER NOT NULL,
	business_id INTEGER NOT NULL,
	user_id VARCHAR(128) NOT NULL,
	client_id VARCHAR(255) NOT NULL,
	redirect_uri VARCHAR(1000) NOT NULL,
	expires_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (state),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE,
	FOREIGN KEY(business_id) REFERENCES businesses (id) ON DELETE CASCADE
);

CREATE TABLE shopify_customers (
	id SERIAL NOT NULL,
	store_id INTEGER,
	shopify_id VARCHAR NOT NULL,
	first_name VARCHAR,
	last_name VARCHAR,
	email VARCHAR,
	number_of_orders INTEGER NOT NULL,
	amount_spent FLOAT NOT NULL,
	currency VARCHAR,
	PRIMARY KEY (id),
	CONSTRAINT uq_shopify_customer_store_id UNIQUE (store_id, shopify_id),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE shopify_orders (
	id SERIAL NOT NULL,
	store_id INTEGER,
	shopify_id VARCHAR NOT NULL,
	order_name VARCHAR NOT NULL,
	created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	total_price FLOAT NOT NULL,
	currency VARCHAR NOT NULL,
	customer_id VARCHAR,
	customer_name VARCHAR,
	customer_email VARCHAR,
	line_items JSON,
	PRIMARY KEY (id),
	CONSTRAINT uq_shopify_order_store_id UNIQUE (store_id, shopify_id),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE shopify_products (
	id SERIAL NOT NULL,
	store_id INTEGER,
	shopify_id VARCHAR NOT NULL,
	title VARCHAR NOT NULL,
	status VARCHAR,
	total_inventory INTEGER,
	variants JSON,
	PRIMARY KEY (id),
	CONSTRAINT uq_shopify_product_store_id UNIQUE (store_id, shopify_id),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE store_snapshots (
	id SERIAL NOT NULL,
	store_id INTEGER,
	snapshot_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	total_revenue FLOAT NOT NULL,
	total_cost FLOAT NOT NULL,
	total_profit FLOAT NOT NULL,
	total_orders INTEGER NOT NULL,
	total_customers INTEGER NOT NULL,
	average_order_value FLOAT NOT NULL,
	profit_margin_percentage FLOAT NOT NULL,
	metric VARCHAR NOT NULL,
	label VARCHAR NOT NULL,
	magnitude FLOAT NOT NULL,
	period TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(store_id) REFERENCES stores (id) ON DELETE CASCADE
);

CREATE TABLE trend_analysis (
	id SERIAL NOT NULL,
	metric VARCHAR NOT NULL,
	label VARCHAR NOT NULL,
	magnitude FLOAT NOT NULL,
	period TIMESTAMP WITHOUT TIME ZONE NOT NULL,
	snapshot_id INTEGER,
	PRIMARY KEY (id),
	FOREIGN KEY(snapshot_id) REFERENCES store_snapshots (id)
);

CREATE INDEX ix_businesses_id ON businesses (id);
CREATE INDEX ix_businesses_created_by ON businesses (created_by);

CREATE INDEX ix_customers_id ON customers (id);

CREATE INDEX ix_insights_id ON insights (id);

CREATE INDEX ix_products_id ON products (id);

CREATE INDEX ix_recommendations_id ON recommendations (id);

CREATE INDEX ix_agency_clients_agency_user_id ON agency_clients (agency_user_id);
CREATE INDEX ix_agency_clients_business_id ON agency_clients (business_id);

CREATE INDEX ix_ai_conversations_business_id ON ai_conversations (business_id);
CREATE INDEX ix_ai_conversations_user_id ON ai_conversations (user_id);
CREATE INDEX ix_ai_conversation_business_user_updated ON ai_conversations (business_id, user_id, updated_at);

CREATE INDEX ix_audit_logs_actor_user_id ON audit_logs (actor_user_id);
CREATE INDEX ix_audit_logs_business_id ON audit_logs (business_id);

CREATE INDEX ix_business_memberships_business_id ON business_memberships (business_id);
CREATE INDEX ix_business_memberships_user_id ON business_memberships (user_id);

CREATE INDEX ix_notification_user_created ON notifications (user_id, created_at);
CREATE INDEX ix_notifications_user_id ON notifications (user_id);
CREATE INDEX ix_notifications_business_id ON notifications (business_id);

CREATE INDEX ix_orders_id ON orders (id);

CREATE INDEX ix_reports_business_id ON reports (business_id);

CREATE INDEX ix_stores_business_id ON stores (business_id);

CREATE UNIQUE INDEX ix_subscriptions_business_id ON subscriptions (business_id);

CREATE INDEX ix_ai_message_conversation_created ON ai_messages (conversation_id, created_at);
CREATE INDEX ix_ai_messages_conversation_id ON ai_messages (conversation_id);
CREATE INDEX ix_ai_messages_user_id ON ai_messages (user_id);
CREATE INDEX ix_ai_messages_business_id ON ai_messages (business_id);

CREATE INDEX ix_analytics_snapshots_store_id ON analytics_snapshots (store_id);

CREATE INDEX ix_integration_connections_store_id ON integration_connections (store_id);

CREATE INDEX ix_oauth_states_provider ON oauth_states (provider);
CREATE INDEX ix_oauth_states_user_id ON oauth_states (user_id);
CREATE INDEX ix_oauth_states_store_id ON oauth_states (store_id);
CREATE INDEX ix_oauth_states_business_id ON oauth_states (business_id);
CREATE INDEX ix_oauth_states_expires_at ON oauth_states (expires_at);

CREATE INDEX ix_shopify_customers_shopify_id ON shopify_customers (shopify_id);
CREATE INDEX ix_shopify_customers_id ON shopify_customers (id);
CREATE INDEX ix_shopify_customers_store_id ON shopify_customers (store_id);

CREATE INDEX ix_shopify_orders_id ON shopify_orders (id);
CREATE INDEX ix_shopify_orders_store_id ON shopify_orders (store_id);
CREATE INDEX ix_shopify_orders_shopify_id ON shopify_orders (shopify_id);

CREATE INDEX ix_shopify_products_id ON shopify_products (id);
CREATE INDEX ix_shopify_products_shopify_id ON shopify_products (shopify_id);
CREATE INDEX ix_shopify_products_store_id ON shopify_products (store_id);

CREATE INDEX ix_store_snapshots_id ON store_snapshots (id);
CREATE INDEX ix_store_snapshots_store_id ON store_snapshots (store_id);

CREATE INDEX ix_trend_analysis_id ON trend_analysis (id);

COMMIT;
