
"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
} from "recharts";
import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  Bell,
  Check,
  ChevronDown,
  CircleHelp,
  ExternalLink,
  Filter,
  Gauge,
  LockKeyhole,
  MoreHorizontal,
  Package,
  Plus,
  Search,
  Settings2,
  ShoppingBag,
  Sparkles,
  Store,
  Users,
  WandSparkles,
} from "lucide-react";
import { FeatureGate } from "@/components/feature-gate";
import { useEntitlements } from "@/hooks/use-entitlements";
import { brand } from "@/config/brand";
import { CountUp, Reveal, Stagger } from "@/components/motion";
import { useToast } from "@/components/providers";
import { features, integrations, type Integration, type Plan } from "@/lib/data";
import { cn, formatCurrency } from "@/lib/utils";

const sectionConfig: Record<
  string,
  {
    title: string;
    eyebrow: string;
    description: string;
    feature: string;
  }
> = {
  revenue: {
    title: "Revenue & profit",
    eyebrow: "Analytics / Revenue",
    description: "See the numbers that shape the health of your business.",
    feature: "revenue_profit_analytics",
  },
  products: {
    title: "Product analytics",
    eyebrow: "Analytics / Products",
    description: "Understand what's selling, what's growing, and where margin lives.",
    feature: "product_analytics",
  },
  customers: {
    title: "Customer analytics",
    eyebrow: "Analytics / Customers",
    description: "See who buys, what brings them back, and what they're worth.",
    feature: "customer_analytics",
  },
  finance: {
    title: "Financial analytics",
    eyebrow: "Analytics / Financial",
    description: "Connect operating performance to the bottom line.",
    feature: "financial_analytics",
  },
  marketing: {
    title: "Marketing performance",
    eyebrow: "Analytics / Marketing",
    description: "Bring channel efficiency and business outcomes into one view.",
    feature: "marketing_advertising_analytics",
  },
  sales: {
    title: "Sales tracking",
    eyebrow: "Analytics / Sales",
    description: "Follow order velocity and sales performance as it moves.",
    feature: "sales_tracking",
  },
  behaviour: {
    title: "Customer behaviour",
    eyebrow: "Analytics / Behaviour",
    description: "Understand the patterns behind customer decisions.",
    feature: "customer_behaviour_analysis",
  },
  forecast: {
    title: "Revenue & profit forecast",
    eyebrow: "AI / Forecasting",
    description: "Look ahead with a thoughtful view of your current momentum.",
    feature: "revenue_profit_forecasting",
  },
  reports: {
    title: "Business reports",
    eyebrow: "AI / Reports",
    description: "A useful, concise read on the week that just happened.",
    feature: "business_performance_reports",
  },
  insights: {
    title: "Automated insights",
    eyebrow: "AI / Insights",
    description: "The changes worth noticing, surfaced before you ask.",
    feature: "automated_insights",
  },
  predictions: {
    title: "AI predictions",
    eyebrow: "AI / Predictions",
    description: "Explore where your business may be headed next.",
    feature: "revenue_predictions",
  },
  inventory: {
    title: "Inventory management",
    eyebrow: "Operations / Inventory",
    description: "Stay ahead of stock health and the next replenishment window.",
    feature: "inventory_management",
  },
  alerts: {
    title: "Alerts & notifications",
    eyebrow: "Operations / Alerts",
    description: "A calm view of the signals that need your attention.",
    feature: "alerts_notifications",
  },
  stores: {
    title: "Your stores",
    eyebrow: "Operations / Stores",
    description: "See your connected commerce workspaces together.",
    feature: "multi_store_dashboard",
  },
  team: {
    title: "Team & access",
    eyebrow: "Operations / Team",
    description: "Bring the right people into the decisions that matter.",
    feature: "user_team_management",
  },
  settings: {
    title: "Account settings",
    eyebrow: "Workspace / Settings",
    description: "Manage your workspace, preferences, and account details.",
    feature: "settings_account_management",
  },
};

const graphData = [
  { day: "Mon", revenue: 10200, profit: 2900 },
  { day: "Tue", revenue: 12800, profit: 3600 },
  { day: "Wed", revenue: 11500, profit: 3300 },
  { day: "Thu", revenue: 15900, profit: 4700 },
  { day: "Fri", revenue: 14300, profit: 4200 },
  { day: "Sat", revenue: 18600, profit: 5800 },
  { day: "Sun", revenue: 16700, profit: 5100 },
];

export function DashboardSection({
  section,
  plans,
  mode,
}: {
  section: string;
  plans: Plan[];
  mode: "demo" | "live";
}) {
  if (section === "roadmap") {
    return <RoadmapSection />;
  }

  if (section === "integrations") {
    return mode === "live" ? (
      <LiveIntegrationsSection />
    ) : (
      <IntegrationsSection />
    );
  }

  if (section === "billing") {
    return <BillingSection plans={plans} mode={mode} />;
  }

  if (section === "ai") {
    return mode === "live" ? (
      <LiveWorkspaceEmptyState
        title="AI Assistant"
        description="Live AI insights will become available when an authorised business workspace and synchronised store data are available."
      />
    ) : (
      <AssistantWorkspace />
    );
  }

  const config = sectionConfig[section];

  if (!config) {
    return <NotFoundSection />;
  }

  const isAnalyticsSection = ![
    "team",
    "settings",
    "stores",
    "alerts",
  ].includes(section);

  let content;

  if (mode === "live" && isAnalyticsSection) {
    content = <LiveAnalyticsEmptyState title={config.title} />;
  } else if (mode === "live" && section === "team") {
    content = (
      <LiveWorkspaceEmptyState
        title="Team & access"
        description="Team members and permissions will appear here when connected to an authorised business workspace."
      />
    );
  } else if (mode === "live" && section === "settings") {
    content = (
      <LiveWorkspaceEmptyState
        title="Account settings"
        description="Workspace settings are not connected yet. No business preferences have been changed."
      />
    );
  } else if (mode === "live" && section === "stores") {
    content = (
      <LiveWorkspaceEmptyState
        title="Stores"
        description="No live stores are available to display. An authorised business workspace and connected store are required."
      />
    );
  } else if (mode === "live" && section === "alerts") {
    content = (
      <LiveWorkspaceEmptyState
        title="Alerts"
        description="There are no live business alerts to display yet. Alerts will appear when real store data and monitoring rules are available."
      />
    );
  } else if (section === "team") {
    content = <TeamContent />;
  } else if (section === "settings") {
    content = <SettingsContent />;
  } else if (section === "stores") {
    content = <StoresContent />;
  } else if (section === "alerts") {
    content = <AlertsContent />;
  } else {
    content = <AnalyticsContent section={section} />;
  }

  return (
    <div className="space-y-6">
      <Reveal className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow text-muted">{config.eyebrow}</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em] sm:text-[38px]">
            {config.title}
          </h1>
          <p className="mt-2 max-w-xl text-xs leading-5 text-muted">
            {config.description}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-3 py-2.5 text-[10px] font-medium transition hover:border-ink">
            <Filter size={12} />
            Filters
          </button>

          <button className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-3 py-2.5 text-[10px] font-medium transition hover:border-ink">
            Last 30 days
            <ChevronDown size={12} />
          </button>
        </div>
      </Reveal>

      <FeatureGate feature={config.feature} preview={content}>
        {content}
      </FeatureGate>
    </div>
  );
}

function LiveWorkspaceEmptyState({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="grid min-h-[360px] place-items-center rounded-2xl border border-dashed border-line bg-white p-8 text-center">
      <div className="max-w-md">
        <h2 className="text-lg font-semibold tracking-tight">{title}</h2>
        <p className="mt-2 text-xs leading-5 text-muted">{description}</p>
      </div>
    </div>
  );
}

function LiveAnalyticsEmptyState({ title }: { title: string }) {
  return (
    <div className="grid min-h-[360px] place-items-center rounded-2xl border border-dashed border-line bg-white p-8 text-center">
      <div className="max-w-md">
        <h2 className="text-lg font-semibold tracking-tight">{title}</h2>
        <p className="mt-2 text-xs leading-5 text-muted">
          Live analytics are not available yet. Once a business workspace is
          linked and its store data has been synchronised, real figures will
          appear here.
        </p>
      </div>
    </div>
  );
}

function AnalyticsContent({ section }: { section: string }) {
  const metricLabel =
    section === "products"
      ? "Top products"
      : section === "customers" || section === "behaviour"
        ? "Customer signals"
        : section === "marketing"
          ? "Channel performance"
          : section === "forecast" || section === "predictions"
            ? "Business outlook"
            : "Performance overview";

  const rows =
    section === "inventory"
      ? [
          ["Everyday Tote", "Low stock", "6 days", "$4,820"],
          ["Canvas Weekender", "Healthy", "24 days", "$3,640"],
          ["Studio Bottle", "Reorder soon", "11 days", "$2,930"],
          ["Travel Pouch Set", "Healthy", "31 days", "$1,840"],
        ]
      : section === "marketing"
        ? [
            ["Organic search", "Strong", "4.6Ã—", "$18,420"],
            ["Meta Ads", "Improving", "3.8Ã—", "$14,230"],
            ["Email", "Strong", "8.2Ã—", "$9,860"],
            ["Google Ads", "Steady", "3.2Ã—", "$7,640"],
          ]
        : [
            ["Everyday Tote", "Moving up", "+18.4%", "$18,420"],
            ["Canvas Weekender", "Consistent", "+12.1%", "$14,280"],
            ["Studio Bottle", "Moving up", "+9.6%", "$9,860"],
            ["Travel Pouch Set", "Consistent", "+7.2%", "$7,640"],
          ];

  const icons =
    section === "inventory" ? (
      <Package size={15} />
    ) : section === "sales" ? (
      <ShoppingBag size={15} />
    ) : section === "customers" ? (
      <Users size={15} />
    ) : section === "marketing" ? (
      <Activity size={15} />
    ) : (
      <Gauge size={15} />
    );

  return (
    <div className="space-y-4">
      <Stagger className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {[
          {
            label: section === "customers" ? "Active customers" : "Net revenue",
            value: section === "customers" ? 12840 : 84263,
            format: section === "customers" ? "number" : "currency",
            change: "+12.8%",
          },
          {
            label: section === "products" ? "Units sold" : "Net profit",
            value: section === "products" ? 1842 : 21874,
            format: section === "products" ? "number" : "currency",
            change: "+8.4%",
          },
          {
            label: section === "marketing" ? "Blended ROAS" : "Orders",
            value: section === "marketing" ? 4.2 : 1842,
            format: section === "marketing" ? "multiple" : "number",
            change: "+6.2%",
          },
          {
            label:
              section === "inventory" ? "Stock health" : "Average order value",
            value: section === "inventory" ? 92 : 68.4,
            format: section === "inventory" ? "percent" : "currency",
            change: "+2.1%",
          },
        ].map((metric) => (
          <motion.article
            key={metric.label}
            variants={{
              hidden: { opacity: 0, y: 14 },
              visible: { opacity: 1, y: 0 },
            }}
            className="rounded-2xl border border-line bg-white p-4 sm:p-5"
          >
            <div className="flex items-center justify-between">
              <p className="text-[10px] text-muted">{metric.label}</p>
              <span className="grid h-7 w-7 place-items-center rounded-lg bg-soft">
                {icons}
              </span>
            </div>

            <p className="mt-4 text-2xl font-semibold tracking-[-.06em]">
              {metric.format === "currency" ? (
                <CountUp value={metric.value} prefix="$" />
              ) : metric.format === "percent" ? (
                <CountUp value={metric.value} suffix="%" />
              ) : metric.format === "multiple" ? (
                <CountUp value={metric.value} suffix="Ã—" decimals={1} />
              ) : (
                <CountUp value={metric.value} />
              )}
            </p>

            <p className="mt-2 inline-flex items-center gap-1 text-[9px] font-semibold text-positive">
              <ArrowUpRight size={11} />
              {metric.change}
              <span className="font-normal text-muted">
                vs. previous period
              </span>
            </p>
          </motion.article>
        ))}
      </Stagger>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.45fr)_minmax(300px,.8fr)]">
        <Reveal className="rounded-2xl border border-line bg-white p-4 sm:p-6">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xs font-semibold">
                {section === "forecast" || section === "predictions"
                  ? "Expected trajectory"
                  : "Revenue movement"}
              </h2>
              <p className="mt-1 text-[10px] text-muted">
                An illustrative view of your business data.
              </p>
            </div>
            <button aria-label="More chart options" className="text-muted">
              <MoreHorizontal size={15} />
            </button>
          </div>

          <div className="mt-5 h-[250px]">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={graphData}
                margin={{ top: 8, right: 4, left: -20, bottom: 0 }}
              >
                <defs>
                  <linearGradient
                    id="sectionFill"
                    x1="0"
                    y1="0"
                    x2="0"
                    y2="1"
                  >
                    <stop offset="0%" stopColor="#111" stopOpacity={0.12} />
                    <stop offset="100%" stopColor="#111" stopOpacity={0} />
                  </linearGradient>
                </defs>

                <CartesianGrid
                  vertical={false}
                  stroke="#ededeb"
                  strokeDasharray="3 4"
                />

                <XAxis
                  dataKey="day"
                  tickLine={false}
                  axisLine={false}
                  tick={{ fill: "#999a95", fontSize: 10 }}
                />

                <Tooltip
                  formatter={(value) => formatCurrency(Number(value))}
                  contentStyle={{
                    borderRadius: 12,
                    border: "1px solid #e7e7e4",
                    fontSize: 10,
                  }}
                />

                <Area
                  type="monotone"
                  dataKey="revenue"
                  stroke="#111"
                  strokeWidth={2}
                  fill="url(#sectionFill)"
                  animationDuration={1100}
                />

                <Area
                  type="monotone"
                  dataKey="profit"
                  stroke="#9b9b96"
                  strokeWidth={1.5}
                  fill="transparent"
                  strokeDasharray="4 4"
                  animationDuration={1400}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Reveal>

        <Reveal
          delay={0.05}
          className="rounded-2xl border border-line bg-white p-4 sm:p-6"
        >
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xs font-semibold">{metricLabel}</h2>
              <p className="mt-1 text-[10px] text-muted">
                A quick read on the details.
              </p>
            </div>
            <span className="grid h-8 w-8 place-items-center rounded-lg bg-soft">
              {icons}
            </span>
          </div>

          <div className="mt-4 divide-y divide-[#efefed]">
            {rows.map((row, index) => (
              <div key={row[0]} className="flex items-center gap-2 py-3">
                <span className="grid h-7 w-7 place-items-center rounded-lg bg-soft text-[9px] font-semibold">
                  0{index + 1}
                </span>
                <span className="min-w-0 flex-1 truncate text-[10px] font-semibold">
                  {row[0]}
                </span>
                <span className="hidden text-[9px] text-muted sm:block">
                  {row[1]}
                </span>
                <span className="w-14 text-right text-[9px] font-medium">
                  {row[2]}
                </span>
                <span className="w-[70px] text-right text-[9px] font-semibold">
                  {row[3]}
                </span>
              </div>
            ))}
          </div>

          <Link
            href="/dashboard/reports"
            className="mt-3 inline-flex items-center gap-1 text-[9px] font-semibold"
          >
            Explore performance
            <ArrowRight size={11} />
          </Link>
        </Reveal>
      </div>

      <Reveal className="rounded-2xl border border-line bg-white p-5 sm:p-6">
        <div className="flex items-start gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-xl bg-soft">
            <Sparkles size={15} />
          </span>
          <div>
            <p className="text-xs font-semibold">A note from Agency Grid</p>
            <p className="mt-1 max-w-3xl text-[10px] leading-5 text-muted">
              Your strongest days continue to be Friday and Saturday. Consider
              keeping your highest-velocity products in stock through the
              weekend and reviewing campaign spend on Monday.
            </p>
          </div>
        </div>
      </Reveal>
    </div>
  );
}

function IntegrationsSection() {
  const toast = useToast();
  const [connected, setConnected] = useState<Record<string, boolean>>({
    Shopify: true,
  });
  const [query, setQuery] = useState("");

  const filtered = integrations.filter((item) =>
    `${item.name} ${item.category}`
      .toLowerCase()
      .includes(query.toLowerCase())
  );

  const connect = async (item: Integration) => {
    if (item.status === "coming_soon") {
      toast({
        title: `${item.name} is coming soon`,
        description: "We'll let you know when this integration is available.",
      });
      return;
    }

    if (connected[item.name]) {
      toast({
        title: `${item.name} is already connected`,
        tone: "success",
      });
      return;
    }

    try {
      await fetch("/api/integrations/connect", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ provider: item.name }),
      });
    } catch {
      // Demo-only provider stub.
    }

    setConnected((current) => ({
      ...current,
      [item.name]: true,
    }));

    toast({
      title: `Connecting ${item.name}`,
      description:
        "OAuth can be enabled when provider credentials are configured.",
      tone: "success",
    });
  };

  return (
    <div className="space-y-6">
      <Reveal className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow text-muted">Operations / Connections</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em]">
            Integrations
          </h1>
          <p className="mt-2 text-xs text-muted">
            Connect the tools that make up your commerce business.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl border border-line bg-white px-3">
          <Search size={13} className="text-muted" />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Find an integration"
            className="h-10 w-48 bg-transparent text-[10px] outline-none"
          />
        </div>
      </Reveal>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {filtered.map((item, index) => (
          <Reveal key={item.name} delay={index * 0.025}>
            <article className="rounded-2xl border border-line bg-white p-5 transition hover:border-[#c9c9c5] hover:shadow-card">
              <div className="flex items-start justify-between">
                <span className="grid h-11 w-11 place-items-center rounded-xl border border-line text-sm font-semibold tracking-[-.05em]">
                  {item.initials}
                </span>

                {connected[item.name] ? (
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#f1f5f1] px-2.5 py-1 text-[8px] font-semibold text-positive">
                    <Check size={10} />
                    Connected
                  </span>
                ) : item.status === "coming_soon" ? (
                  <span className="rounded-full bg-soft px-2.5 py-1 text-[8px] font-semibold text-muted">
                    Coming soon
                  </span>
                ) : (
                  <span className="rounded-full bg-soft px-2.5 py-1 text-[8px] font-semibold text-muted">
                    Available
                  </span>
                )}
              </div>

              <p className="mt-4 text-sm font-semibold">{item.name}</p>
              <p className="mt-1 text-[9px] uppercase tracking-[.13em] text-muted">
                {item.category}
              </p>
              <p className="mt-3 min-h-8 text-[10px] leading-5 text-muted">
                {item.description}
              </p>

              <button
                onClick={() => void connect(item)}
                className={cn(
                  "mt-5 flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-[10px] font-semibold transition",
                  connected[item.name]
                    ? "border border-line bg-white hover:bg-soft"
                    : "bg-ink text-white hover:bg-[#333]"
                )}
              >
                {item.status === "coming_soon"
                  ? "Notify me"
                  : connected[item.name]
                    ? "Manage connection"
                    : "Connect"}
                {item.status === "coming_soon" ? (
                  <Bell size={12} />
                ) : (
                  <ExternalLink size={12} />
                )}
              </button>
            </article>
          </Reveal>
        ))}
      </div>
    </div>
  );
}

type LiveIntegrationData = {
  status?: string;
  store?: {
    id?: number;
    name?: string;
    platform?: string;
  };
  shopify?: {
    status?: string;
    configured?: boolean;
    connected?: boolean;
    syncing?: boolean;
    last_synced_at?: string | null;
    last_error?: string | null;
  };
  error?: string;
};

function LiveIntegrationsSection() {
  const toast = useToast();

  const [data, setData] = useState<LiveIntegrationData | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [query, setQuery] = useState("");

  const [shopDomain, setShopDomain] = useState("");
  const [accessToken, setAccessToken] = useState("");

  const loadStatus = async () => {
    try {
      const response = await fetch("/api/dashboard/overview", {
        cache: "no-store",
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error ?? "Could not load integrations.");
      }

      setData(result);
    } catch (error) {
      toast({
        title: "Could not load integrations",
        description:
          error instanceof Error ? error.message : "Please try again.",
        tone: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadStatus();
  }, []);

  const storeId = data?.store?.id;
  const isShopifyStore =
    data?.store?.platform?.toLowerCase() === "shopify";

  const connection = data?.shopify;
  const isConfigured = Boolean(connection?.configured);
  const isConnected = Boolean(connection?.connected);

  const filtered = integrations.filter((item) =>
    `${item.name} ${item.category}`
      .toLowerCase()
      .includes(query.toLowerCase())
  );

  const connectShopify = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    if (!storeId || !isShopifyStore) {
      toast({
        title: "Shopify store unavailable",
        description: "Your active store must be a Shopify store.",
        tone: "error",
      });
      return;
    }

    setSaving(true);

    try {
      const response = await fetch("/api/integrations/connect", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          store_id: storeId,
          credentials: {
            shop_domain: shopDomain,
            access_token: accessToken,
          },
        }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error ?? "Could not save Shopify credentials.");
      }

      setAccessToken("");
      await loadStatus();

      toast({
        title: "Shopify credentials saved",
        description: "Your connection is configured and ready to sync.",
        tone: "success",
      });
    } catch (error) {
      toast({
        title: "Connection failed",
        description:
          error instanceof Error ? error.message : "Please try again.",
        tone: "error",
      });
    } finally {
      setSaving(false);
    }
  };

  const syncShopify = async () => {
    if (!storeId) return;

    setSyncing(true);

    try {
      const response = await fetch("/api/integrations/sync", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ store_id: storeId }),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.error ?? "Shopify synchronisation failed.");
      }

      await loadStatus();

      toast({
        title: "Shopify synchronisation completed",
        description:
          `${result.products_synced ?? 0} products, ` +
          `${result.orders_synced ?? 0} orders and ` +
          `${result.customers_synced ?? 0} customers synchronised.`,
        tone: "success",
      });
    } catch (error) {
      await loadStatus();

      toast({
        title: "Synchronisation failed",
        description:
          error instanceof Error ? error.message : "Please try again.",
        tone: "error",
      });
    } finally {
      setSyncing(false);
    }
  };

  const statusLabel = connection?.syncing
    ? "Synchronising"
    : isConnected
      ? "Connected"
      : isConfigured
        ? "Ready to sync"
        : connection?.status === "error"
          ? "Connection error"
          : "Not connected";

  return (
    <div className="space-y-6">
      <Reveal className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow text-muted">Operations / Connections</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em]">
            Integrations
          </h1>
          <p className="mt-2 text-xs text-muted">
            Connect the tools that make up your commerce business.
          </p>
        </div>

        <div className="flex items-center gap-2 rounded-xl border border-line bg-white px-3">
          <Search size={13} className="text-muted" />
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Find an integration"
            className="h-10 w-48 bg-transparent text-[10px] outline-none"
          />
        </div>
      </Reveal>

      {loading ? (
        <div className="rounded-2xl border border-line bg-white p-6 text-xs text-muted">
          Loading your integrations...
        </div>
      ) : !storeId ? (
        <div className="rounded-2xl border border-line bg-white p-6">
          <p className="text-sm font-semibold">No active store available</p>
          <p className="mt-2 text-xs text-muted">
            {data?.status === "no_business"
              ? "Create a business workspace first."
              : data?.status === "no_store"
                ? "Add a store to your business before connecting integrations."
                : data?.status === "workspace_selection_required" ||
                    data?.status === "store_selection_required"
                  ? "Select a single business and store before managing integrations."
                  : data?.error ?? "Your store information is not available."}
          </p>
        </div>
      ) : (
        <>
          <div className="rounded-2xl border border-line bg-white p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold">
                  {data?.store?.name ?? "Your store"}
                </p>
                <p className="mt-1 text-[10px] text-muted">
                  {isShopifyStore
                    ? "Shopify store"
                    : "The active store is not configured as Shopify."}
                </p>
              </div>

              <span className="rounded-full bg-soft px-3 py-1.5 text-[9px] font-semibold">
                {statusLabel}
              </span>
            </div>

            {isShopifyStore && (
              <>
                <div className="mt-5 grid gap-3 sm:grid-cols-2">
                  <div>
                    <p className="text-[9px] uppercase tracking-wider text-muted">
                      Last successful sync
                    </p>
                    <p className="mt-1 text-xs font-medium">
                      {connection?.last_synced_at
                        ? new Date(connection.last_synced_at).toLocaleString()
                        : "Never"}
                    </p>
                  </div>
                  <div>
                    <p className="text-[9px] uppercase tracking-wider text-muted">
                      Connection status
                    </p>
                    <p className="mt-1 text-xs font-medium">
                      {statusLabel}
                    </p>
                  </div>
                </div>

                {connection?.last_error && (
                  <p className="mt-4 rounded-xl bg-red-50 p-3 text-xs text-red-700">
                    {connection.last_error}
                  </p>
                )}

                <div className="mt-5 flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => void syncShopify()}
                    disabled={!isConfigured || syncing || saving}
                    className="rounded-xl bg-ink px-4 py-2.5 text-[10px] font-semibold text-white disabled:cursor-not-allowed disabled:opacity-40"
                  >
                    {syncing ? "Synchronising..." : "Sync Shopify"}
                  </button>

                  <button
                    type="button"
                    onClick={() => void loadStatus()}
                    disabled={syncing || saving}
                    className="rounded-xl border border-line px-4 py-2.5 text-[10px] font-semibold disabled:opacity-40"
                  >
                    Refresh status
                  </button>
                </div>
              </>
            )}
          </div>

          {isShopifyStore && (
            <div className="rounded-2xl border border-line bg-white p-5">
              <h2 className="text-sm font-semibold">
                {isConfigured ? "Update Shopify credentials" : "Connect Shopify"}
              </h2>
              <p className="mt-2 text-[10px] leading-5 text-muted">
                Enter your Shopify store domain and Admin API access token.
                Credentials are sent to the backend for encrypted storage.
              </p>

              <form onSubmit={connectShopify} className="mt-5 space-y-4">
                <div>
                  <label className="mb-2 block text-[10px] font-medium">
                    Shopify store domain
                  </label>
                  <input
                    required
                    value={shopDomain}
                    onChange={(event) => setShopDomain(event.target.value)}
                    placeholder="your-store.myshopify.com"
                    autoComplete="url"
                    className="h-11 w-full rounded-xl border border-line px-3 text-xs outline-none focus:border-ink"
                  />
                </div>

                <div>
                  <label className="mb-2 block text-[10px] font-medium">
                    Admin API access token
                  </label>
                  <input
                    required
                    type="password"
                    value={accessToken}
                    onChange={(event) => setAccessToken(event.target.value)}
                    placeholder="Enter your Shopify access token"
                    autoComplete="new-password"
                    className="h-11 w-full rounded-xl border border-line px-3 text-xs outline-none focus:border-ink"
                  />
                </div>

                <button
                  type="submit"
                  disabled={saving || syncing}
                  className="rounded-xl bg-ink px-4 py-2.5 text-[10px] font-semibold text-white disabled:opacity-40"
                >
                  {saving ? "Saving securely..." : "Save Shopify connection"}
                </button>
              </form>
            </div>
          )}
        </>
      )}

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {filtered
          .filter((item) => item.name !== "Shopify")
          .map((item, index) => (
            <Reveal key={item.name} delay={index * 0.025}>
              <article className="rounded-2xl border border-line bg-white p-5">
                <div className="flex items-start justify-between">
                  <span className="grid h-11 w-11 place-items-center rounded-xl border border-line text-sm font-semibold">
                    {item.initials}
                  </span>
                  <span className="rounded-full bg-soft px-2.5 py-1 text-[8px] font-semibold text-muted">
                    {item.status === "coming_soon"
                      ? "Coming soon"
                      : "Available"}
                  </span>
                </div>
                <p className="mt-4 text-sm font-semibold">{item.name}</p>
                <p className="mt-1 text-[9px] uppercase tracking-wider text-muted">
                  {item.category}
                </p>
                <p className="mt-3 min-h-8 text-[10px] leading-5 text-muted">
                  {item.description}
                </p>
                <p className="mt-5 text-[10px] text-muted">
                  {item.status === "coming_soon"
                    ? "This integration is not available yet."
                    : "Connection setup is not enabled for this provider yet."}
                </p>
              </article>
            </Reveal>
          ))}
      </div>
    </div>
  );
}

function BillingSection({
  plans,
  mode,
}: {
  plans: Plan[];
  mode: "demo" | "live";
}) {
  const toast = useToast();
  const { planKey } = useEntitlements();
  const currentPlan =
    plans.find((plan) => plan.key === planKey) ?? plans[0];

  const [busy, setBusy] = useState<string | null>(null);
  const [billingInterval, setBillingInterval] = useState<
    "monthly" | "yearly"
  >("monthly");

  const startCheckout = async (selectedPlanKey: string) => {
    if (mode !== "demo") {
      toast({
        title: "Checkout is not available yet",
        description:
          "Live subscription management has not been connected.",
        tone: "error",
      });
      return;
    }

    setBusy(selectedPlanKey);

    try {
      const response = await fetch("/api/billing/checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          planKey: selectedPlanKey,
          interval: billingInterval,
        }),
      });

      const data = (await response.json()) as {
        error?: string;
        message?: string;
      };

      if (!response.ok) {
        throw new Error(data.error ?? "Could not start checkout.");
      }

      toast({
        title: "Billing is ready for your next step",
        description: data.message ?? "Checkout is being prepared.",
        tone: "success",
      });
    } catch (error) {
      toast({
        title: "Could not start checkout",
        description:
          error instanceof Error ? error.message : "Please try again.",
        tone: "error",
      });
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="space-y-7">
      <Reveal className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow text-muted">Workspace / Billing</p>
          <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em]">
            Your plan
          </h1>
          <p className="mt-2 text-xs text-muted">
            Pricing and feature access are managed centrally in Agency Grid.
          </p>
        </div>

        <span className="rounded-full border border-line bg-white px-3 py-2 text-[9px] text-muted">
          Stripe checkout Â· coming soon
        </span>
      </Reveal>

      <Reveal className="rounded-2xl border border-line bg-white p-5 sm:p-6">
        <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
          <div>
            <p className="eyebrow text-muted">
              {mode === "demo" ? "Demo subscription" : "Subscription status"}
            </p>

            <div className="mt-2 flex items-baseline gap-2">
              <h2 className="text-2xl font-semibold tracking-[-.06em]">
                {mode === "demo"
                  ? currentPlan?.name ?? "Starter"
                  : "Not connected"}
              </h2>

              {mode === "demo" && (
                <span className="rounded-full bg-soft px-2.5 py-1 text-[8px] font-semibold text-muted">
                  Sample data
                </span>
              )}
            </div>

            <p className="mt-2 text-[10px] text-muted">
              {mode === "demo"
                ? "This is an example subscription for the demo workspace."
                : "Live subscription details and renewal information are not connected yet."}
            </p>
          </div>

          {mode === "demo" && (
            <div className="text-left sm:text-right">
              <p className="text-2xl font-semibold tracking-[-.06em]">
                $
                {billingInterval === "yearly"
                  ? Math.round((currentPlan?.priceYearly ?? 0) / 12)
                  : currentPlan?.priceMonthly ?? 0}
                <span className="text-xs font-normal text-muted">
                  {" "}
                  / month
                </span>
              </p>
              <p className="mt-1 text-[9px] text-muted">
                Illustrative demo pricing
              </p>
            </div>
          )}
        </div>
      </Reveal>

      <div>
        <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="eyebrow text-muted">Choose what's next</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-[-.06em]">
              Plans that move with you.
            </h2>
          </div>

          <div
            className="flex items-center rounded-full border border-line bg-white p-1"
            role="group"
            aria-label="Billing interval"
          >
            <button
              onClick={() => setBillingInterval("monthly")}
              aria-pressed={billingInterval === "monthly"}
              className={cn(
                "rounded-full px-3 py-2 text-[9px] font-semibold",
                billingInterval === "monthly"
                  ? "bg-ink text-white"
                  : "text-muted hover:text-ink"
              )}
            >
              Monthly
            </button>

            <button
              onClick={() => setBillingInterval("yearly")}
              aria-pressed={billingInterval === "yearly"}
              className={cn(
                "rounded-full px-3 py-2 text-[9px] font-semibold",
                billingInterval === "yearly"
                  ? "bg-ink text-white"
                  : "text-muted hover:text-ink"
              )}
            >
              Yearly Â· save 17%
            </button>
          </div>
        </div>

        <div className="grid gap-4 lg:grid-cols-3">
          {[...plans]
            .sort((a, b) => a.sortOrder - b.sortOrder)
            .map((plan) => {
              const price =
                billingInterval === "yearly"
                  ? Math.round(plan.priceYearly / 12)
                  : plan.priceMonthly;

              return (
                <article
                  key={plan.key}
                  className={cn(
                    "relative flex flex-col rounded-2xl border p-5",
                    plan.isPopular
                      ? "border-ink bg-ink text-white"
                      : "border-line bg-white"
                  )}
                >
                  <span className="text-[9px] uppercase tracking-[.15em] opacity-60">
                    {plan.key}
                  </span>

                  <h3 className="mt-3 text-xl font-semibold">
                    {plan.name}
                  </h3>

                  <p className="mt-4 text-3xl font-semibold tracking-[-.06em]">
                    ${price}
                    <span className="text-xs font-normal opacity-55">
                      {" "}
                      / mo
                    </span>
                  </p>

                  <p
                    className={cn(
                      "mt-2 text-[9px]",
                      plan.isPopular ? "text-white/50" : "text-muted"
                    )}
                  >
                    {plan.featureKeys.length} included capabilities Â·{" "}
                    {plan.limits.max_stores < 0
                      ? "unlimited"
                      : plan.limits.max_stores}{" "}
                    stores
                  </p>

                  <button
                    disabled={busy === plan.key || mode === "live"}
                    onClick={() => void startCheckout(plan.key)}
                    className={cn(
                      "mt-5 inline-flex items-center justify-center gap-2 rounded-full px-4 py-3 text-[10px] font-semibold transition disabled:cursor-not-allowed disabled:opacity-50",
                      plan.isPopular
                        ? "bg-white text-ink hover:bg-white/85"
                        : "bg-ink text-white hover:bg-[#333]"
                    )}
                  >
                    {mode === "live"
                      ? "Coming soon"
                      : busy === plan.key
                        ? "Preparingâ€¦"
                        : "Choose this plan"}
                    <ArrowUpRight size={12} />
                  </button>

                  <ul className="mt-5 space-y-2 border-t border-current/10 pt-4">
                    {plan.featureKeys.slice(0, 4).map((key) => {
                      const featureName = key
                        .split("_")
                        .map(
                          (part) =>
                            part[0]?.toUpperCase() + part.slice(1)
                        )
                        .join(" ");

                      return (
                        <li
                          key={key}
                          className={cn(
                            "flex items-center gap-2 text-[9px]",
                            plan.isPopular
                              ? "text-white/70"
                              : "text-muted"
                          )}
                        >
                          <Check size={11} />
                          {featureName}
                        </li>
                      );
                    })}
                  </ul>
                </article>
              );
            })}
        </div>
      </div>

      <p className="text-center text-[9px] text-muted">
        Need a tailored plan?{" "}
        <a
          href={`mailto:${brand.supportEmail}`}
          className="font-semibold text-ink underline underline-offset-4"
        >
          Talk to our team.
        </a>
      </p>
    </div>
  );
}

function AssistantWorkspace() {
  const toast = useToast();
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState<number | null>(null);

  const [messages, setMessages] = useState<
    { role: "assistant" | "user"; text: string }[]
  >([
    {
      role: "assistant",
      text: "Welcome to Agency Grid. Ask me about your business performance, products, customers, or connected store data.",
    },
  ]);

  const send = async (event: FormEvent) => {
    event.preventDefault();

    if (!text.trim() || loading) {
      return;
    }

    const prompt = text.trim();
    setText("");
    setLoading(true);

    setMessages((current) => [
      ...current,
      { role: "user", text: prompt },
    ]);

    try {
      const response = await fetch("/api/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: prompt,
          ...(conversationId !== null
            ? { conversation_id: conversationId }
            : {}),
        }),
      });

      const data = (await response.json()) as {
        answer?: string;
        error?: string;
        conversation_id?: number;
      };

      if (!response.ok) {
        throw new Error(data.error ?? "Could not answer that yet.");
      }

      if (
        Number.isInteger(data.conversation_id) &&
        Number(data.conversation_id) > 0
      ) {
        setConversationId(Number(data.conversation_id));
      }

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          text:
            data.answer?.trim() ||
            "I couldn't generate an answer from the available business data.",
        },
      ]);
    } catch (error) {
      toast({
        title: "Assistant unavailable",
        description:
          error instanceof Error ? error.message : "Please try again.",
        tone: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <Reveal>
        <p className="eyebrow text-muted">AI / Business assistant</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em]">
          A better question starts here.
        </h1>
        <p className="mt-2 max-w-xl text-xs leading-5 text-muted">
          Explore your business in natural language. Answers are grounded in
          your connected store context.
        </p>
      </Reveal>

      <FeatureGate feature="ai_business_assistant" className="border-line">
        <div className="grid min-h-[600px] overflow-hidden lg:grid-cols-[1fr_300px]">
          <div className="flex min-h-[560px] flex-col border-b border-line lg:border-b-0 lg:border-r">
            <div className="flex items-center justify-between border-b border-line px-5 py-4">
              <div className="flex items-center gap-3">
                <span className="grid h-9 w-9 place-items-center rounded-xl bg-ink text-white">
                  <Sparkles size={15} />
                </span>

                <span>
                  <span className="block text-xs font-semibold">
                    Ask Agency Grid
                  </span>
                  <span className="mt-1 block text-[9px] text-muted">
                    Live business context
                  </span>
                </span>
              </div>

              <button className="grid h-8 w-8 place-items-center rounded-lg hover:bg-soft">
                <MoreHorizontal size={15} />
              </button>
            </div>

            <div className="flex-1 space-y-4 overflow-y-auto p-5">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={cn(
                    "flex gap-2.5",
                    message.role === "user" && "justify-end"
                  )}
                >
                  {message.role === "assistant" && (
                    <span className="mt-1 grid h-7 w-7 shrink-0 place-items-center rounded-lg border border-line">
                      <Sparkles size={13} />
                    </span>
                  )}

                  <p
                    className={cn(
                      "max-w-[80%] rounded-2xl px-4 py-3 text-[11px] leading-5",
                      message.role === "user"
                        ? "rounded-br-sm bg-ink text-white"
                        : "rounded-bl-sm bg-soft"
                    )}
                  >
                    {message.text}
                  </p>
                </div>
              ))}

              {loading && (
                <div className="ml-9 flex gap-1 py-3">
                  {[0, 1, 2].map((index) => (
                    <motion.i
                      key={index}
                      className="h-1.5 w-1.5 rounded-full bg-[#777]"
                      animate={{ y: [0, -4, 0] }}
                      transition={{
                        duration: 0.7,
                        delay: index * 0.12,
                        repeat: Infinity,
                      }}
                    />
                  ))}
                </div>
              )}
            </div>

            <form
              onSubmit={(event) => void send(event)}
              className="m-4 flex items-center gap-2 rounded-xl border border-line p-1.5 pl-3"
            >
              <input
                value={text}
                onChange={(event) => setText(event.target.value)}
                placeholder="Ask a question about your business..."
                className="h-10 min-w-0 flex-1 bg-transparent text-[11px] outline-none"
                maxLength={8000}
                disabled={loading}
              />

              <button
                disabled={loading || !text.trim()}
                aria-label="Send message"
                className="grid h-10 w-10 place-items-center rounded-lg bg-ink text-white transition hover:bg-[#333] disabled:opacity-50"
              >
                <ArrowUpRight size={15} />
              </button>
            </form>
          </div>

          <aside className="bg-[#fbfbfa] p-5">
            <p className="eyebrow text-muted">Try asking</p>

            <div className="mt-3 space-y-2">
              {[
                "What changed in my profit this week?",
                "Which products need a restock?",
                "How are returning customers trending?",
                "Where is my marketing working hardest?",
              ].map((prompt) => (
                <button
                  key={prompt}
                  onClick={() => setText(prompt)}
                  disabled={loading}
                  className="flex w-full items-center justify-between gap-2 rounded-xl border border-line bg-white p-3 text-left text-[9px] leading-4 transition hover:border-ink disabled:opacity-50"
                >
                  <span>{prompt}</span>
                  <ArrowUpRight size={11} className="shrink-0" />
                </button>
              ))}
            </div>

            <div className="mt-8 rounded-xl border border-line bg-white p-4">
              <span className="grid h-8 w-8 place-items-center rounded-lg bg-soft">
                <LockKeyhole size={14} />
              </span>
              <p className="mt-3 text-[10px] font-semibold">
                Private by design
              </p>
              <p className="mt-1 text-[9px] leading-4 text-muted">
                Your questions and business context stay within your workspace.
              </p>
            </div>
          </aside>
        </div>
      </FeatureGate>
    </div>
  );
}
function TeamContent() {
  return (
    <div className="grid gap-4 lg:grid-cols-[1.15fr_.85fr]">
      <section className="rounded-2xl border border-line bg-white p-5 sm:p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xs font-semibold">
              People in your workspace
            </h2>
            <p className="mt-1 text-[10px] text-muted">
              Manage who can see and use your data.
            </p>
          </div>

          <button className="inline-flex items-center gap-2 rounded-full bg-ink px-3 py-2 text-[9px] font-semibold text-white">
            <Plus size={12} />
            Invite member
          </button>
        </div>

        <div className="mt-5 flex items-center gap-3 border-t border-line py-4">
          <span className="grid h-9 w-9 place-items-center rounded-full bg-soft text-[10px] font-semibold">
            AM
          </span>

          <span className="flex-1">
            <span className="block text-[10px] font-semibold">
              Alex Morgan
            </span>
            <span className="mt-1 block text-[9px] text-muted">
              alex@northstarsupply.com
            </span>
          </span>

          <span className="rounded-full bg-soft px-2.5 py-1 text-[8px] font-semibold">
            Owner
          </span>

          <MoreHorizontal size={14} className="text-muted" />
        </div>

        <div className="border-t border-dashed border-line py-8 text-center">
          <span className="mx-auto grid h-10 w-10 place-items-center rounded-full bg-soft">
            <Users size={16} />
          </span>
          <p className="mt-3 text-[10px] font-semibold">
            Your team starts with you
          </p>
          <p className="mt-1 text-[9px] text-muted">
            Invite teammates when you're ready to collaborate.
          </p>
        </div>
      </section>

      <section className="rounded-2xl border border-line bg-white p-5 sm:p-6">
        <span className="grid h-9 w-9 place-items-center rounded-xl bg-soft">
          <LockKeyhole size={15} />
        </span>

        <h2 className="mt-4 text-sm font-semibold">
          Roles & permissions
        </h2>

        <p className="mt-2 text-[10px] leading-5 text-muted">
          Give everyone just the right level of access to your Agency Grid
          workspace.
        </p>

        <div className="mt-5 space-y-3">
          {[
            "Owner Â· Full access",
            "Analyst Â· View insights",
            "Operator Â· Manage store operations",
          ].map((role) => (
            <div key={role} className="border-t border-line pt-3 text-[9px]">
              {role}
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function SettingsContent() {
  const toast = useToast();

  return (
    <div className="grid gap-4 lg:grid-cols-[220px_1fr]">
      <nav className="rounded-2xl border border-line bg-white p-2">
        {[
          "Workspace",
          "Profile",
          "Notifications",
          "Security",
          "Data & privacy",
        ].map((item, index) => (
          <button
            key={item}
            className={cn(
              "w-full rounded-xl px-3 py-2.5 text-left text-[10px] transition hover:bg-soft",
              index === 0 && "bg-soft font-semibold"
            )}
          >
            {item}
          </button>
        ))}
      </nav>

      <div className="space-y-4">
        <section className="rounded-2xl border border-line bg-white p-5 sm:p-6">
          <div className="flex items-center gap-3">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-soft">
              <Store size={15} />
            </span>

            <div>
              <h2 className="text-xs font-semibold">Workspace profile</h2>
              <p className="mt-1 text-[9px] text-muted">
                Your workspace identity and timezone.
              </p>
            </div>
          </div>

          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            <label className="text-[9px] font-semibold">
              Workspace name
              <input
                defaultValue="Northstar Supply"
                className="mt-2 h-10 w-full rounded-lg border border-line px-3 text-[10px] font-normal outline-none focus:border-ink"
              />
            </label>

            <label className="text-[9px] font-semibold">
              Timezone
              <select
                defaultValue="America/New_York"
                className="mt-2 h-10 w-full rounded-lg border border-line px-3 text-[10px] font-normal outline-none focus:border-ink"
              >
                <option value="America/New_York">Eastern Time (ET)</option>
                <option value="America/Los_Angeles">Pacific Time (PT)</option>
                <option value="Europe/London">London (GMT)</option>
              </select>
            </label>
          </div>

          <button
            onClick={() =>
              toast({
                title: "Workspace preferences saved",
                description: "Your local preview settings have been updated.",
                tone: "success",
              })
            }
            className="mt-5 rounded-full bg-ink px-4 py-2.5 text-[9px] font-semibold text-white"
          >
            Save changes
          </button>
        </section>

        <section className="rounded-2xl border border-line bg-white p-5 sm:p-6">
          <div className="flex items-center gap-3">
            <span className="grid h-9 w-9 place-items-center rounded-xl bg-soft">
              <Bell size={15} />
            </span>

            <div>
              <h2 className="text-xs font-semibold">Notifications</h2>
              <p className="mt-1 text-[9px] text-muted">
                Choose what Agency Grid brings to your attention.
              </p>
            </div>
          </div>

          {[
            "Weekly business snapshot",
            "Inventory alerts",
            "Important performance changes",
          ].map((item, index) => (
            <label
              key={item}
              className="flex items-center justify-between border-t border-line py-3 text-[10px]"
            >
              <span>{item}</span>
              <input
                type="checkbox"
                defaultChecked={index !== 2}
                className="h-4 w-4 accent-black"
              />
            </label>
          ))}
        </section>
      </div>
    </div>
  );
}

function StoresContent() {
  return (
    <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
      <article className="rounded-2xl border border-line bg-white p-5">
        <div className="flex items-start justify-between">
          <span className="grid h-11 w-11 place-items-center rounded-xl bg-ink text-xs font-semibold text-white">
            NS
          </span>
          <span className="rounded-full bg-[#f1f5f1] px-2.5 py-1 text-[8px] font-semibold text-positive">
            Connected
          </span>
        </div>

        <h2 className="mt-4 text-sm font-semibold">Northstar Supply</h2>
        <p className="mt-1 text-[9px] text-muted">
          Shopify Â· Synced 2 min ago
        </p>

        <div className="mt-5 grid grid-cols-2 gap-3 border-t border-line pt-4">
          <div>
            <p className="text-lg font-semibold tracking-[-.05em]">$84.2k</p>
            <p className="mt-1 text-[8px] text-muted">Revenue this month</p>
          </div>
          <div>
            <p className="text-lg font-semibold tracking-[-.05em]">1,842</p>
            <p className="mt-1 text-[8px] text-muted">Orders this month</p>
          </div>
        </div>
      </article>

      <button className="flex min-h-[210px] flex-col items-center justify-center rounded-2xl border border-dashed border-[#d3d3cf] bg-white p-5 text-center transition hover:border-ink hover:bg-soft">
        <span className="grid h-10 w-10 place-items-center rounded-full border border-line">
          <Plus size={16} />
        </span>
        <span className="mt-3 text-xs font-semibold">
          Connect another store
        </span>
        <span className="mt-1 max-w-[180px] text-[9px] leading-4 text-muted">
          Bring a new channel into your workspace.
        </span>
      </button>
    </div>
  );
}

function AlertsContent() {
  return (
    <div className="rounded-2xl border border-line bg-white">
      <div className="flex items-center justify-between border-b border-line p-5">
        <div>
          <h2 className="text-xs font-semibold">Your recent alerts</h2>
          <p className="mt-1 text-[9px] text-muted">
            Signals selected for your business.
          </p>
        </div>

        <button className="inline-flex items-center gap-2 rounded-lg border border-line px-3 py-2 text-[9px] font-semibold">
          <Settings2 size={12} />
          Manage rules
        </button>
      </div>

      {[
        [
          "Everyday Tote is moving quickly",
          "Only 6 days of inventory at the current sales velocity.",
          "Inventory",
          "18 min ago",
        ],
        [
          "Revenue is ahead of your weekly pace",
          "You're 12.8% above last week, led by returning customers.",
          "Performance",
          "1 hour ago",
        ],
        [
          "Meta Ads efficiency improved",
          "Blended ROAS moved up to 3.8Ã— this week.",
          "Marketing",
          "4 hours ago",
        ],
      ].map((row, index) => (
        <div
          key={row[0]}
          className="flex flex-col gap-3 border-b border-[#efefed] p-5 last:border-0 sm:flex-row sm:items-center"
        >
          <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-soft">
            {index === 0 ? (
              <Package size={15} />
            ) : index === 1 ? (
              <Activity size={15} />
            ) : (
              <ArrowUpRight size={15} />
            )}
          </span>

          <div className="min-w-0 flex-1">
            <p className="text-[10px] font-semibold">{row[0]}</p>
            <p className="mt-1 text-[9px] leading-4 text-muted">{row[1]}</p>
          </div>

          <div className="flex items-center gap-3 sm:flex-col sm:items-end">
            <span className="rounded-full bg-soft px-2.5 py-1 text-[8px]">
              {row[2]}
            </span>
            <span className="text-[8px] text-muted">{row[3]}</span>
          </div>
        </div>
      ))}
    </div>
  );
}

function RoadmapSection() {
  const upcoming = features.filter(
    (feature) => feature.status === "coming_soon"
  );

  return (
    <div className="space-y-6">
      <Reveal>
        <p className="eyebrow text-muted">AI / Product roadmap</p>
        <h1 className="mt-3 text-3xl font-semibold tracking-[-.065em] sm:text-[38px]">
          What's coming.
        </h1>
        <p className="mt-2 max-w-xl text-xs leading-5 text-muted">
          A thoughtful look at what we're building next. Choose "Notify me" on
          anything you'd like to hear about first.
        </p>
      </Reveal>

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {upcoming.map((feature) => (
          <FeatureGate
            key={feature.key}
            feature={feature.key}
            className="min-h-[225px]"
            preview={
              <article className="min-h-[225px] p-5">
                <span className="grid h-9 w-9 place-items-center rounded-xl bg-soft">
                  <WandSparkles size={15} />
                </span>

                <p className="mt-5 text-sm font-semibold tracking-tight">
                  {feature.name}
                </p>
                <p className="mt-2 max-w-[240px] text-[10px] leading-5 text-muted">
                  {feature.description}
                </p>
                <span className="mt-5 inline-flex rounded-full border border-line px-2.5 py-1 text-[8px] font-medium text-muted">
                  On the roadmap
                </span>
              </article>
            }
          >
            <article className="min-h-[225px] p-5">
              <p className="text-sm font-semibold">{feature.name}</p>
              <p className="mt-2 text-[10px] text-muted">
                {feature.description}
              </p>
            </article>
          </FeatureGate>
        ))}
      </div>
    </div>
  );
}

function NotFoundSection() {
  return (
    <div className="grid min-h-[60vh] place-items-center">
      <div className="text-center">
        <span className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-white">
          <CircleHelp size={20} />
        </span>

        <h1 className="mt-4 text-2xl font-semibold tracking-[-.06em]">
          This view isn't on the grid.
        </h1>

        <p className="mt-2 text-xs text-muted">
          Try another workspace destination.
        </p>

        <Link
          href="/dashboard"
          className="mt-5 inline-flex items-center gap-2 text-xs font-semibold"
        >
          Back to overview
          <ArrowRight size={13} />
        </Link>
      </div>
    </div>
  );
}



