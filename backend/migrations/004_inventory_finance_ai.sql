-- AgencyGrid feature foundation: inventory ledger, finance ledger and persistent AI.
-- Apply after 001-003. Review against the live Supabase/PostgreSQL schema first.
CREATE TABLE inventory_movements (
 id SERIAL PRIMARY KEY,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
 product_id INTEGER NOT NULL REFERENCES shopify_products(id) ON DELETE CASCADE,
 variant_id VARCHAR(180), movement_type VARCHAR(32) NOT NULL,
 quantity_delta INTEGER NOT NULL, quantity_before INTEGER NOT NULL, quantity_after INTEGER NOT NULL,
 reason VARCHAR(500), reference VARCHAR(180), actor_user_id VARCHAR(128) NOT NULL,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_inventory_movements_business_id ON inventory_movements(business_id);
CREATE INDEX ix_inventory_movements_store_id ON inventory_movements(store_id);
CREATE INDEX ix_inventory_movements_product_id ON inventory_movements(product_id);
CREATE INDEX ix_inventory_movements_created_at ON inventory_movements(created_at);
CREATE TABLE inventory_alerts (
 id SERIAL PRIMARY KEY,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
 product_id INTEGER NOT NULL REFERENCES shopify_products(id) ON DELETE CASCADE,
 threshold INTEGER NOT NULL DEFAULT 5, is_active BOOLEAN NOT NULL DEFAULT TRUE,
 last_triggered_at TIMESTAMP, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT uq_inventory_alert_store_product UNIQUE(store_id, product_id)
);
CREATE TABLE financial_transactions (
 id SERIAL PRIMARY KEY,
 business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL,
 transaction_type VARCHAR(16) NOT NULL CHECK (transaction_type IN ('income','expense')),
 category VARCHAR(80) NOT NULL, description VARCHAR(500) NOT NULL,
 amount NUMERIC(14,2) NOT NULL CHECK (amount >= 0), currency VARCHAR(3) NOT NULL DEFAULT 'USD',
 transaction_date TIMESTAMP NOT NULL, reference VARCHAR(180), created_by VARCHAR(128) NOT NULL,
 updated_by VARCHAR(128), created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_financial_transactions_business_id ON financial_transactions(business_id);
CREATE INDEX ix_financial_transactions_transaction_date ON financial_transactions(transaction_date);
CREATE TABLE ai_conversations (
 id SERIAL PRIMARY KEY, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 user_id VARCHAR(128) NOT NULL, title VARCHAR(180) NOT NULL DEFAULT 'New conversation',
 context_json JSON NOT NULL DEFAULT '{}'::json, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, is_archived BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX ix_ai_conversations_business_user ON ai_conversations(business_id,user_id);
CREATE TABLE ai_messages (
 id SERIAL PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES ai_conversations(id) ON DELETE CASCADE,
 role VARCHAR(16) NOT NULL CHECK (role IN ('system','user','assistant','tool')),
 content TEXT NOT NULL, metadata_json JSON NOT NULL DEFAULT '{}'::json,
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_ai_messages_conversation_created ON ai_messages(conversation_id,created_at);
CREATE TABLE ai_recommendations (
 id SERIAL PRIMARY KEY, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL,
 recommendation_type VARCHAR(64) NOT NULL, title VARCHAR(180) NOT NULL, description TEXT NOT NULL,
 evidence JSON NOT NULL DEFAULT '{}'::json,
 status VARCHAR(16) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','accepted','dismissed')),
 created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, resolved_at TIMESTAMP, resolved_by VARCHAR(128)
);
CREATE INDEX ix_ai_recommendations_business_id ON ai_recommendations(business_id);
