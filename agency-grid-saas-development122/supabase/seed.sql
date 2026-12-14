-- Agency Grid default catalogue. Safe to re-run after the schema migration.

insert into public.plans (key, name, price_monthly, price_yearly, is_popular, sort_order)
values
  ('starter', 'Starter', 29, 290, false, 1),
  ('growth', 'Growth', 89, 890, true, 2),
  ('scale', 'Scale', 249, 2490, false, 3)
on conflict (key) do update set
  name = excluded.name,
  price_monthly = excluded.price_monthly,
  price_yearly = excluded.price_yearly,
  is_popular = excluded.is_popular,
  sort_order = excluded.sort_order;

insert into public.features (key, name, description, category, status) values
  ('main_dashboard', 'Main Dashboard', 'A live view of the numbers that move your business.', 'Analytics', 'live'),
  ('ai_business_assistant', 'AI Business Assistant (Chatbot)', 'Ask questions about your store and get useful answers.', 'AI', 'live'),
  ('revenue_profit_analytics', 'Revenue & Profit Analytics', 'Understand revenue, margin, and cash contribution.', 'Analytics', 'live'),
  ('product_analytics', 'Product Analytics', 'Find the products driving your growth.', 'Analytics', 'live'),
  ('customer_analytics', 'Customer Analytics', 'See who buys, returns, and comes back.', 'Analytics', 'live'),
  ('financial_analytics', 'Financial Analytics', 'Connect operating performance to your bottom line.', 'Analytics', 'live'),
  ('marketing_advertising_analytics', 'Marketing & Advertising Analytics', 'Measure channel efficiency in one place.', 'Analytics', 'live'),
  ('inventory_management', 'Inventory Management', 'Keep stock healthy and avoid missed sales.', 'Operations', 'live'),
  ('sales_tracking', 'Sales Tracking', 'Follow order velocity and sales performance.', 'Analytics', 'live'),
  ('customer_behaviour_analysis', 'Customer Behaviour Analysis', 'Reveal the journeys behind your best customers.', 'Analytics', 'live'),
  ('revenue_profit_forecasting', 'Revenue & Profit Forecasting', 'Plan ahead with forward-looking performance.', 'AI', 'live'),
  ('business_performance_reports', 'Business Performance Reports', 'Turn your metrics into clear weekly reports.', 'Analytics', 'live'),
  ('alerts_notifications', 'Alerts & Notifications', 'Know when a number needs your attention.', 'Operations', 'live'),
  ('multi_store_dashboard', 'Multi-store Dashboard', 'Compare every store from one command view.', 'Analytics', 'live'),
  ('user_team_management', 'User & Team Management', 'Bring your team into the decisions that matter.', 'Operations', 'live'),
  ('settings_account_management', 'Settings & Account Management', 'Manage your workspace and preferences.', 'Operations', 'live'),
  ('ai_business_analysis', 'AI Business Analysis', 'A clear, contextual read on business performance.', 'AI', 'live'),
  ('conversational_bi', 'Conversational BI', 'Explore complex metrics using natural language.', 'AI', 'live'),
  ('automated_insights', 'Automated Insights', 'Important changes surfaced before you ask.', 'AI', 'live'),
  ('revenue_predictions', 'Revenue Predictions', 'Predict where revenue is heading next.', 'AI', 'live'),
  ('profit_predictions', 'Profit Predictions', 'Forecast margin with a clearer view of costs.', 'AI', 'live'),
  ('customer_behaviour_predictions', 'Customer Behaviour Predictions', 'Anticipate retention and customer value trends.', 'AI', 'live'),
  ('inventory_demand_predictions', 'Inventory Demand Predictions', 'Get ahead of the next replenishment window.', 'AI', 'live'),
  ('product_performance_analysis', 'Product Performance Analysis', 'AI-generated context for product movement.', 'AI', 'live'),
  ('marketing_performance_analysis', 'Marketing Performance Analysis', 'Understand what is driving efficient growth.', 'AI', 'live'),
  ('profitability_recommendations', 'Profitability Recommendations', 'Practical opportunities to protect margin.', 'AI', 'live'),
  ('growth_recommendations', 'Growth Recommendations', 'Find the next best move for your business.', 'AI', 'live'),
  ('anomaly_risk_detection', 'Anomaly & Risk Detection', 'Catch unusual movement and emerging risk.', 'AI', 'live'),
  ('ai_financial_assistant', 'AI Financial Assistant', 'Get grounded answers for finance questions.', 'AI', 'live'),
  ('ai_marketing_assistant', 'AI Marketing Assistant', 'Turn campaign data into confident next steps.', 'AI', 'live'),
  ('ai_product_assistant', 'AI Product Assistant', 'Ask what to make, stock, and promote next.', 'AI', 'live'),
  ('ai_business_reports', 'AI Business Reports', 'Create a concise narrative from your metrics.', 'AI', 'live'),
  ('ai_business_manager', 'AI Business Manager', 'A proactive operating partner for your store.', 'Advanced', 'coming_soon'),
  ('ai_agents', 'AI Agents', 'Purpose-built agents for repetitive analysis.', 'Advanced', 'coming_soon'),
  ('automated_workflows', 'Automated Workflows', 'Connect insight to repeatable action.', 'Advanced', 'coming_soon'),
  ('scenario_simulator', 'Scenario Simulator', 'Model decisions before putting them in motion.', 'Advanced', 'coming_soon'),
  ('competitor_intelligence', 'Competitor Intelligence', 'Add market context to your decision making.', 'Advanced', 'coming_soon'),
  ('dynamic_pricing', 'Dynamic Pricing', 'Explore pricing opportunities with AI.', 'Advanced', 'coming_soon'),
  ('advanced_inventory_intelligence', 'Advanced Inventory Intelligence', 'A deeper, predictive view of stock health.', 'Advanced', 'coming_soon'),
  ('multi_business_management', 'Multi-business Management', 'Operate multiple commerce brands together.', 'Advanced', 'coming_soon'),
  ('team_collaboration', 'Team Collaboration', 'Make decisions together in one workspace.', 'Advanced', 'coming_soon'),
  ('custom_ai_integrations', 'Custom AI Integrations', 'Connect your own tools and intelligence.', 'Advanced', 'coming_soon'),
  ('ai_action_centre', 'AI Action Centre', 'Review and manage recommended next steps.', 'Advanced', 'coming_soon'),
  ('white_label', 'White-label', 'Make Agency Grid feel like your own platform.', 'Advanced', 'coming_soon')
on conflict (key) do update set
  name = excluded.name,
  description = excluded.description,
  category = excluded.category,
  status = excluded.status;

-- Starter: core dashboard, revenue, inventory, sales, alerts and settings.
insert into public.plan_features (plan_id, feature_id)
select p.id, f.id
from public.plans p
join public.features f on f.key = any(array[
  'main_dashboard', 'revenue_profit_analytics', 'inventory_management',
  'sales_tracking', 'alerts_notifications', 'settings_account_management'
])
where p.key = 'starter'
on conflict do nothing;

-- Growth: all core analytics, reports, forecasting, AI chat, insights, and team access.
insert into public.plan_features (plan_id, feature_id)
select p.id, f.id
from public.plans p
join public.features f on f.key = any(array[
  'main_dashboard', 'ai_business_assistant', 'revenue_profit_analytics',
  'product_analytics', 'customer_analytics', 'financial_analytics',
  'marketing_advertising_analytics', 'inventory_management', 'sales_tracking',
  'customer_behaviour_analysis', 'revenue_profit_forecasting',
  'business_performance_reports', 'alerts_notifications', 'user_team_management',
  'settings_account_management', 'ai_business_analysis', 'conversational_bi',
  'automated_insights', 'product_performance_analysis',
  'marketing_performance_analysis', 'profitability_recommendations',
  'growth_recommendations', 'ai_business_reports'
])
where p.key = 'growth'
on conflict do nothing;

-- Scale includes every live capability plus the announced advanced roadmap.
insert into public.plan_features (plan_id, feature_id)
select p.id, f.id
from public.plans p
cross join public.features f
where p.key = 'scale'
on conflict do nothing;

insert into public.plan_limits (plan_id, limit_key, value)
select p.id, limits.limit_key, limits.value
from public.plans p
cross join (values
  ('starter', 'max_stores', 1), ('starter', 'max_team_members', 1), ('starter', 'ai_messages_per_month', 100),
  ('growth', 'max_stores', 3), ('growth', 'max_team_members', 5), ('growth', 'ai_messages_per_month', 2000),
  ('scale', 'max_stores', -1), ('scale', 'max_team_members', -1), ('scale', 'ai_messages_per_month', -1)
) as limits(plan_key, limit_key, value)
where p.key = limits.plan_key
on conflict (plan_id, limit_key) do update set value = excluded.value;
