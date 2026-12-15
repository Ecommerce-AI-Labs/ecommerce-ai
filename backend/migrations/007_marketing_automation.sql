CREATE TABLE IF NOT EXISTS marketing_automation_rules (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
  store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
  name VARCHAR(180) NOT NULL,
  metric VARCHAR(24) NOT NULL,
  operator VARCHAR(8) NOT NULL,
  threshold FLOAT NOT NULL,
  severity VARCHAR(16) NOT NULL DEFAULT 'warning',
  is_active BOOLEAN NOT NULL DEFAULT 1,
  cooldown_hours INTEGER NOT NULL DEFAULT 24,
  last_triggered_at DATETIME,
  created_by VARCHAR(128) NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_marketing_automation_rules_business_id ON marketing_automation_rules(business_id);
CREATE INDEX IF NOT EXISTS ix_marketing_automation_rules_store_id ON marketing_automation_rules(store_id);
CREATE TABLE IF NOT EXISTS marketing_automation_runs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
  store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
  period_days INTEGER NOT NULL,
  result JSON NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS ix_marketing_automation_runs_business_id ON marketing_automation_runs(business_id);
CREATE INDEX IF NOT EXISTS ix_marketing_automation_runs_store_id ON marketing_automation_runs(store_id);
