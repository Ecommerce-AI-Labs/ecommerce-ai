-- Phase 7.2: preserve Shopify order acquisition touch data.
ALTER TABLE shopify_orders ADD COLUMN landing_page_url VARCHAR(2048);
ALTER TABLE shopify_orders ADD COLUMN referring_site VARCHAR(2048);
ALTER TABLE shopify_orders ADD COLUMN source_name VARCHAR(180);
ALTER TABLE shopify_orders ADD COLUMN utm_source VARCHAR(255);
ALTER TABLE shopify_orders ADD COLUMN utm_medium VARCHAR(255);
ALTER TABLE shopify_orders ADD COLUMN utm_campaign VARCHAR(255);
ALTER TABLE shopify_orders ADD COLUMN utm_content VARCHAR(255);
ALTER TABLE shopify_orders ADD COLUMN utm_term VARCHAR(255);
ALTER TABLE shopify_orders ADD COLUMN attribution_data JSON;
CREATE INDEX ix_shopify_orders_utm_source ON shopify_orders(utm_source);
CREATE INDEX ix_shopify_orders_utm_campaign ON shopify_orders(utm_campaign);

ALTER TABLE shopify_orders ADD COLUMN customer_order_index INTEGER;
ALTER TABLE shopify_orders ADD COLUMN customer_journey_ready INTEGER;
