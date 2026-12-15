-- AgencyGrid Phase 8.9: agency invoices, line items and recurring retainer templates
CREATE TABLE IF NOT EXISTS agency_invoices (
 id SERIAL PRIMARY KEY, agency_owner_user_id VARCHAR(128) NOT NULL, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 invoice_number VARCHAR(40) NOT NULL, currency VARCHAR(3) NOT NULL, issue_date DATE NOT NULL, due_date DATE NOT NULL,
 status VARCHAR(20) NOT NULL DEFAULT 'draft', subtotal DOUBLE PRECISION NOT NULL DEFAULT 0, tax_rate DOUBLE PRECISION NOT NULL DEFAULT 0,
 tax_amount DOUBLE PRECISION NOT NULL DEFAULT 0, total DOUBLE PRECISION NOT NULL DEFAULT 0, amount_paid DOUBLE PRECISION NOT NULL DEFAULT 0,
 notes TEXT NOT NULL DEFAULT '', created_by VARCHAR(128) NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT uq_agency_invoice_number UNIQUE(agency_owner_user_id,invoice_number));
CREATE INDEX IF NOT EXISTS ix_agency_invoices_business ON agency_invoices(business_id);
CREATE INDEX IF NOT EXISTS ix_agency_invoices_status ON agency_invoices(status);
CREATE TABLE IF NOT EXISTS agency_invoice_lines (
 id SERIAL PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES agency_invoices(id) ON DELETE CASCADE, description VARCHAR(240) NOT NULL,
 quantity DOUBLE PRECISION NOT NULL, unit_price DOUBLE PRECISION NOT NULL, amount DOUBLE PRECISION NOT NULL,
 time_entry_id INTEGER REFERENCES agency_time_entries(id) ON DELETE SET NULL);
CREATE INDEX IF NOT EXISTS ix_agency_invoice_lines_invoice ON agency_invoice_lines(invoice_id);
CREATE TABLE IF NOT EXISTS agency_retainers (
 id SERIAL PRIMARY KEY, agency_owner_user_id VARCHAR(128) NOT NULL, business_id INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
 name VARCHAR(180) NOT NULL, amount DOUBLE PRECISION NOT NULL, currency VARCHAR(3) NOT NULL, frequency VARCHAR(16) NOT NULL DEFAULT 'monthly',
 next_invoice_date DATE NOT NULL, is_active BOOLEAN NOT NULL DEFAULT TRUE, created_by VARCHAR(128) NOT NULL, created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS ix_agency_retainers_business ON agency_retainers(business_id);
