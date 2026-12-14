import Link from "next/link";
import { and, count, desc, eq, ne, sum } from "drizzle-orm";
import { notFound, redirect } from "next/navigation";
import {
  Activity,
  ArrowRight,
  BarChart3,
  BrainCircuit,
  Boxes,
  CircleDollarSign,
  ClipboardList,
  CreditCard,
  Globe2,
  PackageSearch,
  PlugZap,
  ShoppingBag,
  UsersRound,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { AssistantChat } from "@/components/dashboard/assistant-chat";
import { FinanceManager } from "@/components/dashboard/finance-manager";
import { InventoryManager } from "@/components/dashboard/inventory-manager";
import { ReportCenter } from "@/components/dashboard/report-center";
import { SettingsForm } from "@/components/dashboard/settings-form";
import { TeamManagement } from "@/components/dashboard/team-management";
import { db } from "@/db";
import { integrationConnections, orders } from "@/db/schema";
import { getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";

export const dynamic = "force-dynamic";

function EmptyModule({ icon: Icon, eyebrow, title, description, href, action }: { icon: LucideIcon; eyebrow: string; title: string; description: string; href: string; action: string }) {
  return <section>
    <div className="dashboard-page-heading"><p className="dashboard-eyebrow">{eyebrow}</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">{title}</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">{description}</p></div>
    <div className="dashboard-panel mt-7 flex min-h-[330px] flex-col items-center justify-center px-7 py-10 text-center"><span className="grid h-14 w-14 place-items-center rounded-2xl border border-cyan-300/15 bg-cyan-300/[.05] text-cyan-200"><Icon size={23}/></span><h2 className="font-display mt-5 text-xl font-semibold text-white">No connected records to show</h2><p className="mt-2 max-w-md text-xs leading-6 text-slate-400">This view does not contain synthetic business results. Connect a source or add actual workspace records to populate it.</p><Link href={href} className="button-secondary mt-5">{action}<ArrowRight size={14}/></Link></div>
  </section>;
}

function formatCurrency(value: number | null, currency: string | null) {
  if (value === null || !currency) return "—";
  try { return new Intl.NumberFormat(undefined, { style: "currency", currency, maximumFractionDigits: 0 }).format(value); } catch { return "—"; }
}

async function AnalyticsModule({ workspaceId, currencyCode }: { workspaceId: string; currencyCode: string | null }) {
  const conditions = [eq(orders.workspaceId, workspaceId), eq(orders.isEstimate, false), ne(orders.status, "cancelled")];
  if (currencyCode) conditions.push(eq(orders.currencyCode, currencyCode));
  const [result] = await db.select({ orderCount: count(), revenue: sum(orders.total) }).from(orders).where(and(...conditions));
  const orderCount = Number(result?.orderCount ?? 0);
  if (!orderCount) return <EmptyModule icon={BarChart3} eyebrow="ANALYTICS" title="Analytics" description="Explore actual performance by date and data source." href="/dashboard/integrations" action="Review data connections"/>;
  return <section><div className="dashboard-page-heading"><p className="dashboard-eyebrow">ANALYTICS</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Analytics</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">A direct summary of current actual order records. Use Overview for selectable date ranges and comparisons.</p></div><div className="mt-7 grid gap-3 sm:grid-cols-2"><article className="dashboard-stat-card"><p className="dashboard-card-label">ACTUAL ORDERS</p><p className="dashboard-stat-value">{orderCount.toLocaleString()}</p><p className="dashboard-card-note">Non-estimated, non-cancelled order records</p></article><article className="dashboard-stat-card"><p className="dashboard-card-label">RECORDED ORDER REVENUE</p><p className="dashboard-stat-value">{formatCurrency(currencyCode ? Number(result?.revenue ?? 0) : null, currencyCode)}</p><p className="dashboard-card-note">Currency-matched actual order totals only</p></article></div><div className="dashboard-panel mt-4 p-5"><p className="dashboard-card-label">INTERPRETATION</p><p className="mt-2 text-xs leading-6 text-slate-400">These totals describe stored order rows only. Conversion rate, acquisition cost, channel attribution, and profitability require additional verified inputs and are not inferred here.</p><Link href="/dashboard" className="mt-4 inline-flex items-center gap-1 text-[10px] text-cyan-200">Open performance overview <ArrowRight size={12}/></Link></div></section>;
}

async function OrdersModule({ workspaceId, currencyCode }: { workspaceId: string; currencyCode: string | null }) {
  const records = await db.select({ id: orders.id, externalId: orders.externalId, status: orders.status, total: orders.total, currencyCode: orders.currencyCode, source: orders.source, isEstimate: orders.isEstimate, orderedAt: orders.orderedAt })
    .from(orders).where(and(eq(orders.workspaceId, workspaceId), eq(orders.isEstimate, false))).orderBy(desc(orders.orderedAt)).limit(100);
  if (records.length === 0) return <EmptyModule icon={ShoppingBag} eyebrow="COMMERCE" title="Orders" description="Orders are shown only after they are recorded or synchronized from a verified store connection." href="/dashboard/integrations" action="Review integrations"/>;
  return <section><div className="dashboard-page-heading"><p className="dashboard-eyebrow">COMMERCE</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Orders</h1><p className="mt-2 text-sm text-slate-400">Actual workspace order records. Customer details are intentionally not exposed in this list.</p></div><div className="dashboard-table-panel mt-7 overflow-x-auto"><table className="w-full min-w-[600px] border-collapse text-left"><thead><tr className="dashboard-table-head"><th>Order reference</th><th>Date</th><th>Status</th><th>Source</th><th className="text-right">Recorded total</th></tr></thead><tbody>{records.map((order) => <tr key={order.id} className="dashboard-table-row"><td className="text-xs text-slate-300">{order.externalId || order.id.slice(0, 8)}</td><td className="text-xs text-slate-400">{new Date(order.orderedAt).toLocaleDateString()}</td><td><span className="rounded-md border border-white/[.08] px-2 py-1 text-[9px] capitalize text-slate-400">{order.status}</span></td><td className="text-xs capitalize text-slate-500">{order.source}</td><td className="text-right text-xs text-slate-200">{formatCurrency(Number(order.total), order.currencyCode || currencyCode)}</td></tr>)}</tbody></table><p className="border-t border-white/[.07] px-4 py-3 text-[10px] text-slate-500">Showing the latest {records.length} actual orders. Import and order-detail workflows need a connected source.</p></div></section>;
}

async function IntegrationsModule({ workspaceId }: { workspaceId: string }) {
  const connections = await db.select({ provider: integrationConnections.provider, status: integrationConnections.status, connectedAt: integrationConnections.connectedAt, lastSyncAt: integrationConnections.lastSyncAt })
    .from(integrationConnections).where(eq(integrationConnections.workspaceId, workspaceId));
  const shopifyConfigured = Boolean(process.env.SHOPIFY_CLIENT_ID && process.env.SHOPIFY_CLIENT_SECRET && process.env.SHOPIFY_APP_URL && process.env.SHOPIFY_TOKEN_ENCRYPTION_KEY);
  const stripeConfigured = Boolean(process.env.STRIPE_SECRET_KEY && process.env.STRIPE_WEBHOOK_SECRET && process.env.NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY);
  const aiConfigured = Boolean(process.env.AI_API_KEY && process.env.AI_BASE_URL && process.env.AI_MODEL);
  const integrationList = [
    { id: "shopify", title: "Shopify", icon: ShoppingBag, setup: shopifyConfigured, detail: shopifyConfigured ? "Configuration present. OAuth, secure token storage, and synchronization remain to be completed." : "No store is connected. Set the Shopify app credentials and encryption key before OAuth can be enabled.", required: "SHOPIFY_CLIENT_ID · SHOPIFY_CLIENT_SECRET · SHOPIFY_TOKEN_ENCRYPTION_KEY" },
    { id: "stripe", title: "Stripe billing", icon: CreditCard, setup: stripeConfigured, detail: stripeConfigured ? "Test credentials are present. Price IDs, checkout, webhook, and entitlement verification must be validated before activation." : "Billing is not connected. Prices are placeholders and no checkout is available.", required: "STRIPE_SECRET_KEY · STRIPE_WEBHOOK_SECRET · confirmed price IDs" },
    { id: "ai", title: "AI provider", icon: BrainCircuit, setup: aiConfigured, detail: aiConfigured ? "Provider settings are present. Responses are generated server-side from workspace-scoped records." : "No model is configured. The assistant will not generate a response or invent insight.", required: "AI_API_KEY · AI_BASE_URL · AI_MODEL" },
  ];
  return <section><div className="dashboard-page-heading"><p className="dashboard-eyebrow">DATA CONNECTIONS</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Integrations</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Connection state is shown only when a provider record exists. Credentials are never displayed in the browser.</p></div>
    <div className="mt-7 grid gap-4 xl:grid-cols-2">{integrationList.map(({id,title,icon:Icon,setup,detail,required})=>{const record=connections.find((connection)=>connection.provider===id);return <article key={id} className="dashboard-panel p-5 sm:p-6"><div className="flex items-start justify-between gap-4"><div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl border border-white/[.08] bg-white/[.025] text-cyan-200"><Icon size={18}/></span><div><h2 className="font-display text-base font-semibold text-white">{title}</h2><p className="mt-1 text-[10px] text-slate-500">{record ? `Recorded status: ${record.status}` : "No verified connection"}</p></div></div><span className={`integration-status ${record?.status === "connected" ? "integration-status-connected" : ""}`}><i/>{record?.status === "connected" ? "Connection record" : "Setup required"}</span></div><p className="mt-4 text-xs leading-6 text-slate-400">{detail}</p><details className="integration-requirements mt-4"><summary>Setup requirements</summary><p>{required}</p></details>{record?.lastSyncAt && <p className="mt-3 text-[9px] text-slate-500">Last recorded sync: {new Date(record.lastSyncAt).toLocaleString()}</p>}</article>;})}</div>
    <div className="dashboard-inline-warning mt-5"><PlugZap size={17}/><p>Do not paste access tokens or service-role keys into workspace forms. Shopify OAuth/sync and Stripe checkout are not active in this repository baseline; adding credentials alone does not create a connection.</p></div>
    <Link href="/dashboard/settings" className="mt-4 inline-flex items-center gap-1 text-[10px] text-cyan-200">Manage workspace settings <ArrowRight size={12}/></Link>
  </section>;
}

export default async function DashboardSectionPage({ params }: { params: Promise<{ section: string }> }) {
  const { section } = await params;
  const user = await getVerifiedUser();
  if (!user) redirect("/signin?status=session-required");
  const workspace = await resolveWorkspaceMembership(user.id);
  if (!workspace) redirect("/onboarding?status=workspace-required");

  switch (section) {
    case "inventory": return <InventoryManager currencyCode={workspace.currencyCode} title="Inventory"/>;
    case "products": return <InventoryManager currencyCode={workspace.currencyCode} title="Products"/>;
    case "finance": return <FinanceManager currencyCode={workspace.currencyCode}/>;
    case "analytics": return <AnalyticsModule workspaceId={workspace.id} currencyCode={workspace.currencyCode}/>;
    case "orders": return <OrdersModule workspaceId={workspace.id} currencyCode={workspace.currencyCode}/>;
    case "customers": return <EmptyModule icon={UsersRound} eyebrow="COMMERCE" title="Customers" description="Customer-level views require a configured commerce source and its verified customer dataset." href="/dashboard/integrations" action="Review data connections"/>;
    case "ai": return <section><div className="dashboard-page-heading"><p className="dashboard-eyebrow">AI BUSINESS INTELLIGENCE</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">AI Assistant</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Ask questions about the actual records this workspace can access. The assistant names missing inputs instead of estimating them.</p></div><div className="mt-6"><AssistantChat configured={Boolean(process.env.AI_API_KEY && process.env.AI_BASE_URL && process.env.AI_MODEL)}/></div></section>;
    case "recommendations": return <EmptyModule icon={BrainCircuit} eyebrow="AI BUSINESS INTELLIGENCE" title="AI recommendations" description="Recommendations are unavailable until a provider is configured and the workspace contains suitable actual records. No opportunity is invented." href="/dashboard/ai" action="Open AI assistant"/>;
    case "forecasting": return <EmptyModule icon={Activity} eyebrow="PLANNING" title="Forecasting" description="Forecasts require complete, time-series source data and an explicitly configured forecast method. No future values are generated from missing history." href="/dashboard/analytics" action="Review actual analytics"/>;
    case "reports": return <ReportCenter/>;
    case "integrations": return <IntegrationsModule workspaceId={workspace.id}/>;
    case "team": return <TeamManagement workspaceType={workspace.type}/>;
    case "settings": return <SettingsForm/>;
    default: notFound();
  }
}
