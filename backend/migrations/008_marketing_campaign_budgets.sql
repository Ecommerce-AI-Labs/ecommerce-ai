CREATE TABLE IF NOT EXISTS marketing_campaign_budgets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
  store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
  provider VARCHAR(24) NOT NULL,
  campaign_id VARCHAR(128) NOT NULL,
  campaign_name VARCHAR(240) NOT NULL,
  budget_type VARCHAR(16) NOT NULL CHECK (budget_type IN ('daily', 'lifetime')),
  budget_amount FLOAT NOT NULL CHECK (budget_amount > 0),
  currency VARCHAR(3) NOT NULL,
  start_date DATE NOT NULL,
  end_date DATE,
  is_active BOOLEAN NOT NULL DEFAULT 1,
  created_by VARCHAR(128) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT uq_marketing_campaign_budget UNIQUE (store_id, provider, campaign_id),
  CHECK (end_date IS NULL OR end_date >= start_date)
);
CREATE INDEX IF NOT EXISTS ix_marketing_campaign_budgets_business_id ON marketing_campaign_budgets(business_id);
CREATE INDEX IF NOT EXISTS ix_marketing_campaign_budgets_store_id ON marketing_campaign_budgets(store_id);
