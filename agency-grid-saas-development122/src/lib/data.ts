export type FeatureStatus = "live" | "coming_soon";
export type FeatureCategory = "Analytics" | "AI" | "Operations" | "Advanced";

export type Feature = {
  key: string;
  name: string;
  description: string;
  category: FeatureCategory;
  status: FeatureStatus;
  tiers: string[];
};

export type Plan = {
  id: string;
  key: string;
  name: string;
  priceMonthly: number;
  priceYearly: number;
  isPopular: boolean;
  sortOrder: number;
  featureKeys: string[];
  limits: Record<string, number>;
};

export type Integration = {
  name: string;
  category: string;
  initials: string;
  description: string;
  status: "available" | "coming_soon";
  connected?: boolean;
};

const featureSeed: Feature[] = [
  { key: "main_dashboard", name: "Main Dashboard", description: "A live view of the numbers that move your business.", category: "Analytics", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "ai_business_assistant", name: "AI Business Assistant (Chatbot)", description: "Ask questions about your store and get useful answers.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "revenue_profit_analytics", name: "Revenue & Profit Analytics", description: "Understand revenue, margin, and cash contribution.", category: "Analytics", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "product_analytics", name: "Product Analytics", description: "Find the products driving your growth.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "customer_analytics", name: "Customer Analytics", description: "See who buys, returns, and comes back.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "financial_analytics", name: "Financial Analytics", description: "Connect operating performance to your bottom line.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "marketing_advertising_analytics", name: "Marketing & Advertising Analytics", description: "Measure channel efficiency in one place.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "inventory_management", name: "Inventory Management", description: "Keep stock healthy and avoid missed sales.", category: "Operations", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "sales_tracking", name: "Sales Tracking", description: "Follow order velocity and sales performance.", category: "Analytics", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "customer_behaviour_analysis", name: "Customer Behaviour Analysis", description: "Reveal the journeys behind your best customers.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "revenue_profit_forecasting", name: "Revenue & Profit Forecasting", description: "Plan ahead with forward-looking performance.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "business_performance_reports", name: "Business Performance Reports", description: "Turn your metrics into clear weekly reports.", category: "Analytics", status: "live", tiers: ["growth", "scale"] },
  { key: "alerts_notifications", name: "Alerts & Notifications", description: "Know when a number needs your attention.", category: "Operations", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "multi_store_dashboard", name: "Multi-store Dashboard", description: "Compare every store from one command view.", category: "Analytics", status: "live", tiers: ["scale"] },
  { key: "user_team_management", name: "User & Team Management", description: "Bring your team into the decisions that matter.", category: "Operations", status: "live", tiers: ["growth", "scale"] },
  { key: "settings_account_management", name: "Settings & Account Management", description: "Manage your workspace and preferences.", category: "Operations", status: "live", tiers: ["starter", "growth", "scale"] },
  { key: "ai_business_analysis", name: "AI Business Analysis", description: "A clear, contextual read on business performance.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "conversational_bi", name: "Conversational BI", description: "Explore complex metrics using natural language.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "automated_insights", name: "Automated Insights", description: "Important changes surfaced before you ask.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "revenue_predictions", name: "Revenue Predictions", description: "Predict where revenue is heading next.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "profit_predictions", name: "Profit Predictions", description: "Forecast margin with a clearer view of costs.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "customer_behaviour_predictions", name: "Customer Behaviour Predictions", description: "Anticipate retention and customer value trends.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "inventory_demand_predictions", name: "Inventory Demand Predictions", description: "Get ahead of the next replenishment window.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "product_performance_analysis", name: "Product Performance Analysis", description: "AI-generated context for product movement.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "marketing_performance_analysis", name: "Marketing Performance Analysis", description: "Understand what is driving efficient growth.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "profitability_recommendations", name: "Profitability Recommendations", description: "Practical opportunities to protect margin.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "growth_recommendations", name: "Growth Recommendations", description: "Find the next best move for your business.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "anomaly_risk_detection", name: "Anomaly & Risk Detection", description: "Catch unusual movement and emerging risk.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "ai_financial_assistant", name: "AI Financial Assistant", description: "Get grounded answers for finance questions.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "ai_marketing_assistant", name: "AI Marketing Assistant", description: "Turn campaign data into confident next steps.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "ai_product_assistant", name: "AI Product Assistant", description: "Ask what to make, stock, and promote next.", category: "AI", status: "live", tiers: ["scale"] },
  { key: "ai_business_reports", name: "AI Business Reports", description: "Create a concise narrative from your metrics.", category: "AI", status: "live", tiers: ["growth", "scale"] },
  { key: "ai_business_manager", name: "AI Business Manager", description: "A proactive operating partner for your store.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "ai_agents", name: "AI Agents", description: "Purpose-built agents for repetitive analysis.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "automated_workflows", name: "Automated Workflows", description: "Connect insight to repeatable action.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "scenario_simulator", name: "Scenario Simulator", description: "Model decisions before putting them in motion.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "competitor_intelligence", name: "Competitor Intelligence", description: "Add market context to your decision making.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "dynamic_pricing", name: "Dynamic Pricing", description: "Explore pricing opportunities with AI.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "advanced_inventory_intelligence", name: "Advanced Inventory Intelligence", description: "A deeper, predictive view of stock health.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "multi_business_management", name: "Multi-business Management", description: "Operate multiple commerce brands together.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "team_collaboration", name: "Team Collaboration", description: "Make decisions together in one workspace.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "custom_ai_integrations", name: "Custom AI Integrations", description: "Connect your own tools and intelligence.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "ai_action_centre", name: "AI Action Centre", description: "Review and manage recommended next steps.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
  { key: "white_label", name: "White-label", description: "Make Agency Grid feel like your own platform.", category: "Advanced", status: "coming_soon", tiers: ["scale"] },
];

const planSeed: Plan[] = [
  {
    id: "starter",
    key: "starter",
    name: "Starter",
    priceMonthly: 29,
    priceYearly: 290,
    isPopular: false,
    sortOrder: 1,
    featureKeys: featureSeed.filter((feature) => feature.tiers.includes("starter")).map((feature) => feature.key),
    limits: { max_stores: 1, max_team_members: 1, ai_messages_per_month: 100 },
  },
  {
    id: "growth",
    key: "growth",
    name: "Growth",
    priceMonthly: 89,
    priceYearly: 890,
    isPopular: true,
    sortOrder: 2,
    featureKeys: featureSeed.filter((feature) => feature.tiers.includes("growth")).map((feature) => feature.key),
    limits: { max_stores: 3, max_team_members: 5, ai_messages_per_month: 2000 },
  },
  {
    id: "scale",
    key: "scale",
    name: "Scale",
    priceMonthly: 249,
    priceYearly: 2490,
    isPopular: false,
    sortOrder: 3,
    featureKeys: featureSeed.filter((feature) => feature.tiers.includes("scale")).map((feature) => feature.key),
    limits: { max_stores: -1, max_team_members: -1, ai_messages_per_month: -1 },
  },
];

const integrationSeed: Integration[] = [
  { name: "Shopify", category: "Commerce", initials: "S", description: "Orders, products, customers and inventory.", status: "available", connected: true },
  { name: "Stripe", category: "Payments", initials: "St", description: "Payments, fees, refunds and payouts.", status: "available" },
  { name: "Google Analytics", category: "Analytics", initials: "G", description: "Sessions, acquisition and conversion.", status: "available" },
  { name: "Meta Ads", category: "Marketing", initials: "M", description: "Campaign spend and conversion signals.", status: "available" },
  { name: "Google Ads", category: "Marketing", initials: "G", description: "Search and shopping campaign performance.", status: "available" },
  { name: "WhatsApp", category: "Communication", initials: "W", description: "Customer conversations and notifications.", status: "available" },
  { name: "Slack", category: "Communication", initials: "Sl", description: "Bring useful business alerts to your team.", status: "available" },
  { name: "WooCommerce", category: "Commerce", initials: "W", description: "Sync your WooCommerce store data.", status: "coming_soon" },
  { name: "TikTok Ads", category: "Marketing", initials: "T", description: "Understand performance across TikTok Ads.", status: "coming_soon" },
  { name: "Klaviyo", category: "Marketing", initials: "K", description: "Connect lifecycle marketing performance.", status: "coming_soon" },
];

export const features = featureSeed;
export const plans = planSeed;
export const integrations = integrationSeed;

export async function getPlans() {
  return planSeed.map((plan) => ({ ...plan, featureKeys: [...plan.featureKeys], limits: { ...plan.limits } }));
}

export async function getFeatures() {
  return featureSeed.map((feature) => ({ ...feature, tiers: [...feature.tiers] }));
}

export async function getIntegrations() {
  return integrationSeed.map((integration) => ({ ...integration }));
}

export type DashboardMetric = { label: string; value: number; change: number; format: "currency" | "number" | "percent" };

export async function getDashboardOverview() {
  const metrics: DashboardMetric[] = [
    { label: "Total revenue", value: 84263, change: 12.8, format: "currency" },
    { label: "Net profit", value: 21874, change: 8.4, format: "currency" },
    { label: "Orders", value: 1842, change: 6.2, format: "number" },
    { label: "Conversion rate", value: 3.84, change: -0.3, format: "percent" },
  ];
  const revenue = [
    { day: "Mon", revenue: 11200, profit: 3400 }, { day: "Tue", revenue: 14600, profit: 4400 },
    { day: "Wed", revenue: 12800, profit: 3900 }, { day: "Thu", revenue: 17100, profit: 5200 },
    { day: "Fri", revenue: 15300, profit: 4700 }, { day: "Sat", revenue: 20300, profit: 6800 },
    { day: "Sun", revenue: 18100, profit: 5900 },
  ];
  const products = [
    { name: "Everyday Tote", revenue: 18420, units: 483 }, { name: "Canvas Weekender", revenue: 14280, units: 217 },
    { name: "Studio Bottle", revenue: 9860, units: 384 }, { name: "Travel Pouch Set", revenue: 7640, units: 261 },
  ];
  const activity = [
    { title: "Revenue is up 12.8%", detail: "Your weekend campaign contributed $4.2k in incremental sales.", time: "12 min ago", kind: "insight" },
    { title: "Low stock: Everyday Tote", detail: "At current velocity, this item will be out in 6 days.", time: "38 min ago", kind: "alert" },
    { title: "Repeat purchases increased", detail: "Returning customers drove 34% of this week’s orders.", time: "2 hr ago", kind: "insight" },
  ];
  return { metrics, revenue, products, activity };
}

export type MarketingFAQ = { question: string; answer: string };
export const faqs: MarketingFAQ[] = [
  { question: "What is Agency Grid?", answer: "Agency Grid brings your commerce data into one calm, useful workspace. It helps you understand what is happening, why it matters, and what to do next." },
  { question: "Which platforms can I connect?", answer: "Shopify, Stripe, Google Analytics, Meta Ads, Google Ads, WhatsApp and Slack are supported. WooCommerce, TikTok Ads and Klaviyo are on the roadmap." },
  { question: "Do I need a data team to use it?", answer: "No. Agency Grid is designed for operators, founders and teams who want clear answers without building dashboards or writing queries." },
  { question: "Can I change plans later?", answer: "Yes. You can move between plans as your business changes. Plan features and limits are managed centrally, so the experience stays up to date." },
  { question: "Is my store data secure?", answer: "Your data is protected with row-level security and scoped to your workspace. Integrations use secure, revocable connections." },
];
