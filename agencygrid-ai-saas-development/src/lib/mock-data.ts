export type PageId =
  | "dashboard"
  | "assistant"
  | "revenue"
  | "products"
  | "customers"
  | "financial"
  | "marketing"
  | "sales"
  | "behavior"
  | "inventory"
  | "stores"
  | "forecasting"
  | "reports"
  | "notifications"
  | "team"
  | "settings"
  | "business-manager"
  | "agents"
  | "workflows"
  | "simulator"
  | "competitors"
  | "pricing"
  | "inventory-ai"
  | "action-center"
  | "collaboration"
  | "ai-integrations"
  | "integrations"
  | "white-label"
  | "billing";

export type NavigationItem = { id: PageId; label: string; icon: string; badge?: string };
export type NavigationGroup = { label: string; items: NavigationItem[] };

export const navigationGroups: NavigationGroup[] = [
  {
    label: "OVERVIEW",
    items: [
      { id: "dashboard", label: "Main dashboard", icon: "LayoutDashboard" },
      { id: "assistant", label: "AI business assistant", icon: "Sparkles", badge: "AI" },
    ],
  },
  {
    label: "ANALYTICS",
    items: [
      { id: "revenue", label: "Revenue & profit", icon: "ChartNoAxesCombined" },
      { id: "products", label: "Product analytics", icon: "Package" },
      { id: "customers", label: "Customer analytics", icon: "UsersRound" },
      { id: "financial", label: "Financial analytics", icon: "Landmark" },
      { id: "marketing", label: "Marketing & ads", icon: "Megaphone" },
      { id: "sales", label: "Sales tracking", icon: "ShoppingCart" },
      { id: "behavior", label: "Customer behaviour", icon: "MousePointerClick" },
    ],
  },
  {
    label: "OPERATIONS",
    items: [
      { id: "inventory", label: "Inventory management", icon: "Boxes", badge: "3" },
      { id: "stores", label: "Multi-store management", icon: "Store" },
    ],
  },
  {
    label: "INTELLIGENCE",
    items: [
      { id: "forecasting", label: "Forecasting", icon: "WandSparkles" },
      { id: "reports", label: "Business reports", icon: "FileBarChart" },
      { id: "notifications", label: "Alerts & notifications", icon: "Bell", badge: "4" },
    ],
  },
  {
    label: "ADMINISTRATION",
    items: [
      { id: "team", label: "Users & team", icon: "UserRoundCog" },
      { id: "settings", label: "Settings", icon: "Settings2" },
    ],
  },
  {
    label: "ADVANCED",
    items: [
      { id: "business-manager", label: "AI business manager", icon: "BrainCircuit" },
      { id: "agents", label: "AI agents", icon: "Bot" },
      { id: "workflows", label: "Automated workflows", icon: "Workflow" },
      { id: "simulator", label: "Scenario simulator", icon: "SlidersHorizontal" },
      { id: "competitors", label: "Competitor intelligence", icon: "ScanSearch" },
      { id: "pricing", label: "Dynamic pricing", icon: "Tags" },
      { id: "inventory-ai", label: "Inventory intelligence", icon: "Boxes" },
      { id: "action-center", label: "AI action centre", icon: "ListChecks", badge: "3" },
      { id: "collaboration", label: "Team collaboration", icon: "MessagesSquare" },
      { id: "ai-integrations", label: "Custom AI integrations", icon: "PlugZap" },
    ],
  },
  {
    label: "PLATFORM",
    items: [
      { id: "integrations", label: "Integrations", icon: "Blocks" },
      { id: "white-label", label: "White-label", icon: "Palette" },
      { id: "billing", label: "Subscription & billing", icon: "CreditCard" },
    ],
  },
];

export const pageMeta: Record<PageId, { title: string; eyebrow: string; description: string }> = {
  dashboard: { title: "Business overview", eyebrow: "OVERVIEW", description: "A clear view of the numbers moving your business forward." },
  assistant: { title: "AI business assistant", eyebrow: "YOUR BUSINESS ANALYST", description: "Ask questions about your business and get answers grounded in your workspace data." },
  revenue: { title: "Revenue & profit", eyebrow: "ANALYTICS", description: "Understand what is growing, what is profitable, and where it comes from." },
  products: { title: "Product analytics", eyebrow: "ANALYTICS", description: "Find your best performers, margin leaders, and opportunities in the catalogue." },
  customers: { title: "Customer analytics", eyebrow: "ANALYTICS", description: "Know who is buying, how often they return, and what they are worth." },
  financial: { title: "Financial analytics", eyebrow: "ANALYTICS", description: "A connected view of revenue, costs, cash flow, and profitability." },
  marketing: { title: "Marketing & advertising", eyebrow: "ANALYTICS", description: "See how every channel turns advertising spend into customers and revenue." },
  sales: { title: "Sales tracking", eyebrow: "ANALYTICS", description: "Follow order health and sales momentum across every channel." },
  behavior: { title: "Customer behaviour", eyebrow: "ANALYTICS", description: "Understand the paths, preferences, and moments that shape a purchase." },
  inventory: { title: "Inventory management", eyebrow: "OPERATIONS", description: "Keep every product in stock without tying up cash in the wrong places." },
  stores: { title: "Multi-store management", eyebrow: "OPERATIONS", description: "Compare performance and operations across your connected storefronts." },
  forecasting: { title: "Revenue & profit forecast", eyebrow: "INTELLIGENCE", description: "Plan for what comes next with transparent scenarios and confidence ranges." },
  reports: { title: "Business reports", eyebrow: "INTELLIGENCE", description: "Build a reliable view of performance for every review and decision." },
  notifications: { title: "Alerts & notifications", eyebrow: "INTELLIGENCE", description: "Important changes, exceptions, and recommendations in one place." },
  team: { title: "Users & team", eyebrow: "ADMINISTRATION", description: "Bring the right people into your business workspace with clear permissions." },
  settings: { title: "Settings", eyebrow: "ADMINISTRATION", description: "Manage your organisation, preferences, security, and connected data." },
  "business-manager": { title: "AI business manager", eyebrow: "INTELLIGENCE", description: "A daily operating brief across your financial and operational health." },
  agents: { title: "AI agents", eyebrow: "INTELLIGENCE", description: "Specialised analysts monitor the questions that matter to your team." },
  workflows: { title: "Automated workflows", eyebrow: "INTELLIGENCE", description: "Turn useful signals into consistent, reviewable business processes." },
  simulator: { title: "Scenario simulator", eyebrow: "INTELLIGENCE", description: "Model a decision before you make it and see its estimated business impact." },
  competitors: { title: "Competitor intelligence", eyebrow: "INTELLIGENCE", description: "Track the market context around your category, pricing, and positioning." },
  pricing: { title: "Dynamic pricing intelligence", eyebrow: "INTELLIGENCE", description: "Find a confident price point that balances margin, demand, and market context." },
  "inventory-ai": { title: "Advanced inventory intelligence", eyebrow: "INTELLIGENCE", description: "Use demand signals to make smarter replenishment decisions." },
  "action-center": { title: "AI action centre", eyebrow: "INTELLIGENCE", description: "Review proposed actions, understand the expected impact, and decide what happens next." },
  collaboration: { title: "Team collaboration", eyebrow: "WORKSPACE", description: "Share context, reports, and decisions with the people behind the numbers." },
  "ai-integrations": { title: "Custom AI integrations", eyebrow: "PLATFORM", description: "Configure the AI services and model providers used by your organisation." },
  integrations: { title: "Integrations", eyebrow: "PLATFORM", description: "Connect your commerce, payments, analytics, and marketing tools." },
  "white-label": { title: "White-label platform", eyebrow: "PLATFORM", description: "Shape the client-facing experience with your organisation’s brand." },
  billing: { title: "Subscription & billing", eyebrow: "PLATFORM", description: "Review your plan, usage, billing details, and invoices." },
};

export const stores = [
  { name: "All stores", region: "Consolidated view", initials: "↗", color: "blue" },
  { name: "Northstar Supply", region: "Shopify · United States", initials: "NS", color: "blue" },
  { name: "Northstar EU", region: "Shopify · Europe", initials: "NE", color: "violet" },
  { name: "Northstar Market", region: "Amazon · United States", initials: "NM", color: "amber" },
  { name: "Northstar Wholesale", region: "B2B · United States", initials: "NW", color: "green" },
];

export const rangeOptions = ["Today", "Last 7 days", "Last 30 days", "Last 90 days", "This month", "Previous month", "Custom range"] as const;
export type RangeOption = (typeof rangeOptions)[number];

export const dashboardMetrics = [
  { id: "revenue", label: "Total revenue", raw: 284592, format: "currency", change: 12.8, positive: true, previous: "vs. $252,265", series: [22, 28, 25, 35, 33, 41, 38, 48, 45, 57, 53, 67] },
  { id: "net-profit", label: "Net profit", raw: 68412, format: "currency", change: 9.4, positive: true, previous: "vs. $62,542", series: [18, 22, 21, 29, 26, 35, 31, 40, 39, 46, 43, 56] },
  { id: "gross-profit", label: "Gross profit", raw: 151889, format: "currency", change: 14.2, positive: true, previous: "vs. $133,002", series: [14, 19, 16, 24, 23, 30, 29, 38, 35, 47, 45, 58] },
  { id: "orders", label: "Total orders", raw: 3284, format: "number", change: 8.6, positive: true, previous: "vs. 3,024", series: [18, 23, 22, 27, 29, 32, 30, 38, 34, 43, 45, 52] },
  { id: "aov", label: "Average order value", raw: 86.69, format: "currency-small", change: 3.9, positive: true, previous: "vs. $83.44", series: [23, 21, 25, 27, 24, 31, 29, 34, 33, 38, 36, 42] },
  { id: "conversion", label: "Conversion rate", raw: 3.42, format: "percent", change: 0.32, positive: true, previous: "vs. 3.10%", series: [20, 19, 25, 23, 26, 28, 29, 33, 31, 39, 37, 46] },
  { id: "customers", label: "Total customers", raw: 2416, format: "number", change: 11.2, positive: true, previous: "vs. 2,173", series: [17, 21, 20, 25, 29, 27, 35, 34, 39, 42, 41, 50] },
  { id: "cac", label: "Customer acquisition", raw: 24.8, format: "currency-small", change: 6.4, positive: true, inverse: true, previous: "vs. $26.50", series: [49, 47, 46, 43, 42, 40, 38, 39, 35, 34, 31, 28] },
  { id: "roas", label: "Return on ad spend", raw: 4.82, format: "multiple", change: 0.5, positive: true, previous: "vs. 4.32x", series: [18, 21, 20, 27, 25, 32, 30, 38, 36, 44, 42, 51] },
  { id: "margin", label: "Net profit margin", raw: 24.05, format: "percent", change: 1.4, positive: true, previous: "vs. 22.65%", series: [19, 20, 24, 23, 27, 25, 31, 32, 34, 38, 39, 45] },
] as const;

export const revenueSeries = [
  { label: "May 05", revenue: 21.8, profit: 5.1, expenses: 15.3, orders: 236 },
  { label: "May 06", revenue: 24.4, profit: 6.3, expenses: 16.5, orders: 271 },
  { label: "May 07", revenue: 22.1, profit: 5.4, expenses: 15.4, orders: 249 },
  { label: "May 08", revenue: 28.7, profit: 7.4, expenses: 19.3, orders: 302 },
  { label: "May 09", revenue: 26.5, profit: 6.8, expenses: 17.7, orders: 284 },
  { label: "May 10", revenue: 34.8, profit: 8.9, expenses: 23.5, orders: 388 },
  { label: "May 11", revenue: 31.7, profit: 8.1, expenses: 21.2, orders: 343 },
  { label: "May 12", revenue: 39.2, profit: 9.8, expenses: 26.5, orders: 426 },
  { label: "May 13", revenue: 36.8, profit: 9.3, expenses: 24.8, orders: 401 },
  { label: "May 14", revenue: 45.6, profit: 11.7, expenses: 30.4, orders: 481 },
  { label: "May 15", revenue: 42.3, profit: 10.8, expenses: 28.4, orders: 454 },
  { label: "May 16", revenue: 53.1, profit: 13.6, expenses: 35.5, orders: 540 },
];

export const products = [
  { name: "Everyday Carry Backpack", sku: "NS-BP-014", category: "Accessories", revenue: 42860, units: 486, margin: 42.8, change: 18.2, stock: 142, status: "Healthy", color: "#7894b6" },
  { name: "Merino Travel Set", sku: "NS-TR-008", category: "Travel", revenue: 36240, units: 312, margin: 56.4, change: 12.6, stock: 38, status: "Low stock", color: "#b4a18a" },
  { name: "Field Notes — Set of 3", sku: "NS-NT-032", category: "Stationery", revenue: 24820, units: 924, margin: 68.1, change: 24.8, stock: 416, status: "Healthy", color: "#c18f87" },
  { name: "Studio Desk Organizer", sku: "NS-DS-021", category: "Workspace", revenue: 21680, units: 186, margin: 38.2, change: -4.3, stock: 14, status: "Low stock", color: "#858e85" },
  { name: "Alpine Insulated Bottle", sku: "NS-OT-004", category: "Outdoors", revenue: 19420, units: 258, margin: 51.6, change: 8.1, stock: 0, status: "Out of stock", color: "#8194a8" },
  { name: "Weekender Duffle", sku: "NS-BG-019", category: "Travel", revenue: 17650, units: 142, margin: 44.3, change: 6.7, stock: 86, status: "Healthy", color: "#988b77" },
];

export const channels = [
  { name: "Online store", short: "Shopify", revenue: 172940, share: 60.8, orders: 1942, color: "#738a73" },
  { name: "Amazon", short: "Amazon", revenue: 68430, share: 24.1, orders: 887, color: "#db9a68" },
  { name: "Wholesale", short: "B2B", revenue: 28680, share: 10.1, orders: 286, color: "#8495b4" },
  { name: "Social commerce", short: "Social", revenue: 14542, share: 5.0, orders: 169, color: "#a18ab2" },
];

export const inventory = [
  { name: "Everyday Carry Backpack", sku: "NS-BP-014", category: "Accessories", onHand: 142, reserved: 18, reorderAt: 60, unitCost: 48, supplier: "Morrow Goods Co.", location: "New Jersey · A-12", updated: "12 min ago", status: "Healthy" },
  { name: "Merino Travel Set", sku: "NS-TR-008", category: "Travel", onHand: 38, reserved: 12, reorderAt: 55, unitCost: 42, supplier: "Northstar Textiles", location: "New Jersey · B-04", updated: "26 min ago", status: "Low stock" },
  { name: "Field Notes — Set of 3", sku: "NS-NT-032", category: "Stationery", onHand: 416, reserved: 34, reorderAt: 100, unitCost: 6.8, supplier: "Paper Atlas Ltd.", location: "New Jersey · C-18", updated: "1 hr ago", status: "Healthy" },
  { name: "Studio Desk Organizer", sku: "NS-DS-021", category: "Workspace", onHand: 14, reserved: 8, reorderAt: 40, unitCost: 31, supplier: "Forma Workshop", location: "Portland · A-06", updated: "2 hrs ago", status: "Low stock" },
  { name: "Alpine Insulated Bottle", sku: "NS-OT-004", category: "Outdoors", onHand: 0, reserved: 0, reorderAt: 48, unitCost: 18.5, supplier: "Morrow Goods Co.", location: "Portland · D-02", updated: "3 hrs ago", status: "Out of stock" },
  { name: "Weekender Duffle", sku: "NS-BG-019", category: "Travel", onHand: 86, reserved: 9, reorderAt: 35, unitCost: 54, supplier: "Northstar Textiles", location: "New Jersey · B-11", updated: "4 hrs ago", status: "Healthy" },
  { name: "Ceramic Pour-over Set", sku: "NS-KT-006", category: "Home", onHand: 63, reserved: 7, reorderAt: 30, unitCost: 22, supplier: "Clay & Co.", location: "Portland · E-14", updated: "Yesterday", status: "Healthy" },
  { name: "Canvas Utility Pouch", sku: "NS-AC-027", category: "Accessories", onHand: 22, reserved: 11, reorderAt: 36, unitCost: 9.4, supplier: "Morrow Goods Co.", location: "New Jersey · A-09", updated: "Yesterday", status: "Low stock" },
];

export const storePerformance = [
  { name: "Northstar Supply", location: "United States", platform: "Shopify", revenue: 172940, orders: 1942, growth: 14.2, margin: 25.8, share: 60.8, color: "blue" },
  { name: "Northstar EU", location: "Europe", platform: "Shopify", revenue: 68430, orders: 887, growth: 9.6, margin: 21.4, share: 24.1, color: "violet" },
  { name: "Northstar Market", location: "United States", platform: "Amazon", revenue: 28680, orders: 286, growth: 8.3, margin: 18.7, share: 10.1, color: "amber" },
  { name: "Northstar Wholesale", location: "United States", platform: "B2B portal", revenue: 14542, orders: 169, growth: -2.1, margin: 31.2, share: 5.0, color: "green" },
];

export const campaigns = [
  { name: "Spring refresh · Prospecting", channel: "Meta Ads", spend: 12480, revenue: 64220, roas: 5.15, cac: 21.3, status: "Scaling", trend: 18.4 },
  { name: "Everyday carry · Search", channel: "Google Ads", spend: 8640, revenue: 39860, roas: 4.61, cac: 24.8, status: "On track", trend: 8.7 },
  { name: "Weekend edit · Retargeting", channel: "Meta Ads", spend: 5280, revenue: 28490, roas: 5.40, cac: 16.2, status: "Scaling", trend: 13.6 },
  { name: "Brand discovery · Video", channel: "TikTok Ads", spend: 3920, revenue: 11860, roas: 3.03, cac: 32.1, status: "Review", trend: -11.2 },
];

export const insightItems = [
  { id: "stock", type: "warning", label: "Inventory risk", title: "Alpine Bottle is out of stock", detail: "At the current sales pace, you may miss around $4,770 in revenue this month.", action: "Review replenishment", page: "inventory-ai" as PageId, impact: "$4,770 at risk" },
  { id: "profit", type: "success", label: "Profit opportunity", title: "Field Notes leads on margin", detail: "A 68.1% margin and 24.8% growth make this your strongest scalable product.", action: "View product", page: "products" as PageId, impact: "+$6.2k opportunity" },
  { id: "marketing", type: "info", label: "Marketing insight", title: "Retargeting ROAS is 5.40x", detail: "Weekend Edit outperforms prospecting by 0.25x with a lower acquisition cost.", action: "Review campaigns", page: "marketing" as PageId, impact: "5.40x ROAS" },
  { id: "expense", type: "warning", label: "Expense watch", title: "Fulfilment costs rose 8.6%", detail: "Carrier surcharges contributed $1,240 more than the previous 30-day period.", action: "Review finances", page: "financial" as PageId, impact: "+$1,240" },
];

export const notifications = [
  { id: "N-1048", category: "Inventory", priority: "High", title: "Alpine Insulated Bottle is out of stock", detail: "NS-OT-004 · Portland fulfilment centre", time: "12 min ago", unread: true },
  { id: "N-1047", category: "Revenue", priority: "Medium", title: "Weekly revenue is up 12.8%", detail: "Growth is led by Everyday Carry and the online store.", time: "48 min ago", unread: true },
  { id: "N-1046", category: "Marketing", priority: "Medium", title: "TikTok prospecting ROAS fell below 3.2x", detail: "Campaign: Brand discovery · Video", time: "2 hrs ago", unread: true },
  { id: "N-1045", category: "AI insight", priority: "Low", title: "A high-margin product is gaining momentum", detail: "Field Notes has grown 24.8% over the selected period.", time: "5 hrs ago", unread: true },
  { id: "N-1044", category: "Customers", priority: "Low", title: "Returning customer rate improved", detail: "Up 2.1 points to 38.6% this month.", time: "Yesterday", unread: false },
  { id: "N-1043", category: "System", priority: "Low", title: "Monthly financial report is ready", detail: "April 2025 · Prepared for Northstar Supply.", time: "Yesterday", unread: false },
  { id: "N-1042", category: "Profit", priority: "Medium", title: "Fulfilment expenses are trending higher", detail: "Carrier surcharges are 8.6% above the previous period.", time: "2 days ago", unread: false },
];

export const integrations = [
  { name: "Shopify", category: "Commerce", description: "Sync orders, products, customers, and store performance.", initials: "S", color: "#86a86e" },
  { name: "Stripe", category: "Payments", description: "Bring payments, fees, refunds, and payout data into view.", initials: "S", color: "#8070cf" },
  { name: "Google Analytics", category: "Analytics", description: "Connect sessions, conversion events, and acquisition journeys.", initials: "G", color: "#e6a341" },
  { name: "Meta Ads", category: "Marketing", description: "Understand paid social spend, results, and campaign return.", initials: "∞", color: "#6487d6" },
  { name: "Google Ads", category: "Marketing", description: "Connect search and shopping campaign performance.", initials: "G", color: "#609e73" },
  { name: "WhatsApp", category: "Engagement", description: "Bring conversational commerce and customer engagement signals together.", initials: "◔", color: "#68a682" },
  { name: "Slack", category: "Productivity", description: "Route key alerts and shared business insights to your team.", initials: "#bd7390", color: "#bd7390" },
  { name: "WooCommerce", category: "Commerce", description: "Sync products, orders, and customers from WooCommerce stores.", initials: "W", color: "#8d75bc" },
  { name: "TikTok Ads", category: "Marketing", description: "Compare creator-led campaigns and paid video performance.", initials: "♪", color: "#29343b" },
  { name: "Klaviyo", category: "Engagement", description: "Connect email and SMS performance to customer revenue.", initials: "K", color: "#7e8b56" },
];

export const customerSegments = [
  { name: "Loyal regulars", customers: 416, share: 17.2, spend: 248, color: "#8b79cf" },
  { name: "Repeat buyers", customers: 517, share: 21.4, spend: 142, color: "#7798c7" },
  { name: "New customers", customers: 934, share: 38.7, spend: 86, color: "#81a18a" },
  { name: "At-risk", customers: 281, share: 11.6, spend: 114, color: "#d6a16e" },
  { name: "One-time", customers: 268, share: 11.1, spend: 62, color: "#c28c8c" },
];

export const forecastSeries = [
  { label: "Jan", actual: 214, forecast: null, low: null, high: null },
  { label: "Feb", actual: 228, forecast: null, low: null, high: null },
  { label: "Mar", actual: 241, forecast: null, low: null, high: null },
  { label: "Apr", actual: 263, forecast: null, low: null, high: null },
  { label: "May", actual: 285, forecast: 285, low: 285, high: 285 },
  { label: "Jun", actual: null, forecast: 302, low: 282, high: 326 },
  { label: "Jul", actual: null, forecast: 318, low: 288, high: 352 },
  { label: "Aug", actual: null, forecast: 337, low: 296, high: 378 },
  { label: "Sep", actual: null, forecast: 358, low: 307, high: 408 },
];

export const baseCurrency = "USD";
export const formatCurrency = (amount: number, currency = "USD", compact = false) =>
  new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: compact ? 1 : 0,
    notation: compact ? "compact" : "standard",
  }).format(amount);

export const formatNumber = (amount: number) => new Intl.NumberFormat("en-US").format(amount);
