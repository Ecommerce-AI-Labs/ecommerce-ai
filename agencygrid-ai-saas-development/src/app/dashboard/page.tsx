import Link from "next/link";
import { and, asc, count, desc, eq, gte, isNull, lt, ne, sql, sum } from "drizzle-orm";
import { ArrowDownRight, ArrowRight, ArrowUpRight, Boxes, BrainCircuit, CircleDollarSign, MousePointerClick, PackageSearch, ShoppingBag, Sparkles, UsersRound } from "lucide-react";
import { db } from "@/db";
import { inventoryMovements, orders, products } from "@/db/schema";
import { getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";

export const dynamic = "force-dynamic";

type Period = "7d" | "30d" | "90d" | "365d" | "all";
const periodDays: Record<Exclude<Period, "all">, number> = { "7d": 7, "30d": 30, "90d": 90, "365d": 365 };

function formatCurrency(value: number | null, currencyCode: string | null) {
  if (value === null || !currencyCode) return "—";
  try { return new Intl.NumberFormat(undefined, { style: "currency", currency: currencyCode, maximumFractionDigits: 0 }).format(value); }
  catch { return "—"; }
}

function deltaPercent(current: number | null, previous: number | null) {
  if (current === null || previous === null || previous === 0) return null;
  return ((current - previous) / Math.abs(previous)) * 100;
}

function PeriodFilter({ period }: { period: Period }) {
  return <form method="get" action="/dashboard" className="flex items-center gap-2"><label className="sr-only" htmlFor="overview-period">Date range</label><select id="overview-period" name="period" defaultValue={period} className="dashboard-filter rounded-lg px-3 py-2 text-xs text-slate-300"><option value="7d">Last 7 days</option><option value="30d">Last 30 days</option><option value="90d">Last 90 days</option><option value="365d">Last 12 months</option><option value="all">All time</option></select><button type="submit" className="button-secondary button-compact">Apply</button></form>;
}

function MetricCard({ label, value, note, icon: Icon, comparison }: { label: string; value: string; note: string; icon: typeof ShoppingBag; comparison?: number | null }) {
  return <article className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">{label}</span><Icon size={17} className="text-cyan-300" /></div><p className="dashboard-stat-value">{value}</p><div className="mt-2 flex min-h-4 items-center justify-between gap-2"><p className="dashboard-card-note">{note}</p>{comparison !== undefined && comparison !== null && <span className={`inline-flex items-center gap-1 text-[10px] font-medium ${comparison >= 0 ? "text-emerald-300" : "text-rose-300"}`}>{comparison >= 0 ? <ArrowUpRight size={11} /> : <ArrowDownRight size={11} />}{Math.abs(comparison).toFixed(1)}%</span>}</div></article>;
}

function RevenueChart({ points, currencyCode }: { points: { day: string; revenue: number }[]; currencyCode: string | null }) {
  if (!currencyCode) return <div className="chart-empty"><CircleDollarSign size={21} /><p>Set a workspace currency before comparing order totals.</p></div>;
  if (points.length === 0) return <div className="chart-empty"><ShoppingBag size={21} /><p>No actual order records in this period. Connect a store or import real sales data.</p></div>;
  const width = 760;
  const height = 210;
  const values = points.map((point) => point.revenue);
  const max = Math.max(...values, 1);
  const min = Math.min(...values, 0);
  const range = max - min || 1;
  const coords = values.map((value, index) => ({
    x: points.length === 1 ? width / 2 : 14 + (index / (values.length - 1)) * (width - 28),
    y: height - 18 - ((value - min) / range) * (height - 44),
  }));
  const line = coords.map((point, index) => `${index === 0 ? "M" : "L"}${point.x.toFixed(1)},${point.y.toFixed(1)}`).join(" ");
  const area = `${line} L${coords[coords.length - 1]?.x ?? width},${height} L${coords[0]?.x ?? 0},${height} Z`;
  return <div className="chart-wrap"><svg viewBox={`0 0 ${width} ${height}`} className="revenue-chart" role="img" aria-label={`Actual order revenue chart with ${points.length} date buckets`}>
    {[0, 1, 2, 3].map((lineIndex) => <line key={lineIndex} x1="0" x2={width} y1={35 + lineIndex * 48} y2={35 + lineIndex * 48} stroke="rgba(148,163,184,.11)" strokeDasharray="4 7" />)}
    <defs><linearGradient id="revenueFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#5ce4d4" stopOpacity=".28" /><stop offset="1" stopColor="#5ce4d4" stopOpacity="0" /></linearGradient></defs>
    <path d={area} fill="url(#revenueFill)" /><path d={line} fill="none" stroke="#69e4d7" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
    {coords.length < 16 && coords.map((point, index) => <circle key={index} cx={point.x} cy={point.y} r="3.5" fill="#11232d" stroke="#8bf2e5" strokeWidth="2" />)}
  </svg><div className="flex items-center justify-between px-1 text-[10px] text-slate-500"><span>{points[0]?.day}</span><span>{points[Math.floor((points.length - 1) / 2)]?.day}</span><span>{points[points.length - 1]?.day}</span></div></div>;
}

export default async function DashboardOverview({ searchParams }: { searchParams: Promise<{ period?: string }> }) {
  const user = await getVerifiedUser();
  const workspace = user ? await resolveWorkspaceMembership(user.id) : null;
  if (!workspace) return null;

  const params = await searchParams;
  const allowedPeriods: Period[] = ["7d", "30d", "90d", "365d", "all"];
  const period = allowedPeriods.includes(params.period as Period) ? params.period as Period : "30d";
  const now = new Date();
  const days = period === "all" ? null : periodDays[period];
  const currentStart = days ? new Date(now.getTime() - days * 86_400_000) : null;
  const previousStart = days && currentStart ? new Date(currentStart.getTime() - days * 86_400_000) : null;

  const currentConditions = [eq(orders.workspaceId, workspace.id), eq(orders.isEstimate, false), ne(orders.status, "cancelled")];
  if (currentStart) currentConditions.push(gte(orders.orderedAt, currentStart));
  if (workspace.currencyCode) currentConditions.push(eq(orders.currencyCode, workspace.currencyCode));

  const currentPromise = db.select({ orderCount: count(), revenue: sum(orders.total) }).from(orders).where(and(...currentConditions));
  const previousConditions = [eq(orders.workspaceId, workspace.id), eq(orders.isEstimate, false), ne(orders.status, "cancelled")];
  if (previousStart && currentStart) {
    previousConditions.push(gte(orders.orderedAt, previousStart));
    previousConditions.push(lt(orders.orderedAt, currentStart));
  } else previousConditions.push(sql`false`);
  if (workspace.currencyCode) previousConditions.push(eq(orders.currencyCode, workspace.currencyCode));
  const previousPromise = db.select({ orderCount: count(), revenue: sum(orders.total) }).from(orders).where(and(...previousConditions));
  const productConditions = [eq(products.workspaceId, workspace.id), isNull(products.archivedAt), eq(products.trackInventory, true)];
  const inventoryPromise = db.select({
    products: count(),
    uncosted: sql<number>`count(*) filter (where ${products.unitCost} is null)`,
    lowStock: sql<number>`count(*) filter (where ${products.quantity} > 0 and ${products.quantity} <= ${products.lowStockThreshold})`,
    outOfStock: sql<number>`count(*) filter (where ${products.quantity} = 0)`,
    valuation: sum(sql`${products.quantity} * ${products.unitCost}`),
  }).from(products).where(and(...productConditions));
  const movementsPromise = db.select({ id: inventoryMovements.id, name: products.name, delta: inventoryMovements.quantityDelta, reason: inventoryMovements.reason, createdAt: inventoryMovements.createdAt }).from(inventoryMovements)
    .innerJoin(products, eq(inventoryMovements.productId, products.id)).where(eq(inventoryMovements.workspaceId, workspace.id)).orderBy(desc(inventoryMovements.createdAt)).limit(5);
  const [currentRows, previousRows, inventoryRows, recentMovements] = await Promise.all([currentPromise, previousPromise, inventoryPromise, movementsPromise]);
  const current = currentRows[0];
  const previous = previousRows[0];
  const inventory = inventoryRows[0];
  const orderCount = Number(current?.orderCount ?? 0);
  const revenue = workspace.currencyCode && orderCount ? Number(current?.revenue ?? 0) : null;
  const previousRevenue = workspace.currencyCode && Number(previous?.orderCount ?? 0) ? Number(previous?.revenue ?? 0) : null;
  const aov = revenue !== null && orderCount > 0 ? revenue / orderCount : null;
  const productCount = Number(inventory?.products ?? 0);
  const uncostedCount = Number(inventory?.uncosted ?? 0);
  const stockValue = workspace.currencyCode && productCount > 0 && uncostedCount === 0 ? Number(inventory?.valuation ?? 0) : null;
  const lowCount = Number(inventory?.lowStock ?? 0);
  const outCount = Number(inventory?.outOfStock ?? 0);

  const chartConditions = [...currentConditions];
  const bucket = sql<string>`to_char(date_trunc('day', ${orders.orderedAt}), 'YYYY-MM-DD')`;
  const chartRows = workspace.currencyCode ? await db.select({ day: bucket, revenue: sum(orders.total) }).from(orders).where(and(...chartConditions)).groupBy(bucket).orderBy(asc(bucket)).limit(120) : [];
  const chartPoints = chartRows.map((row) => ({ day: row.day, revenue: Number(row.revenue ?? 0) }));

  return (
    <div className="overview-page">
      <div className="dashboard-page-heading flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <div><p className="dashboard-eyebrow">YOUR COMMAND CENTRE</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Good to see you here.</h1><p className="mt-2 text-sm text-slate-400">A grounded view of the records in <span className="text-slate-300">{workspace.name}</span>.</p></div>
        <PeriodFilter period={period} />
      </div>

      <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Recorded revenue" value={formatCurrency(revenue, workspace.currencyCode)} note={orderCount ? `${orderCount.toLocaleString()} actual orders` : workspace.currencyCode ? "No actual order records in this period" : "Set a workspace currency first"} icon={CircleDollarSign} comparison={deltaPercent(revenue, previousRevenue)} />
        <MetricCard label="Actual orders" value={orderCount.toLocaleString()} note="Cancelled and estimated orders excluded" icon={ShoppingBag} comparison={deltaPercent(orderCount, Number(previous?.orderCount ?? 0) || null)} />
        <MetricCard label="Average order value" value={formatCurrency(aov, workspace.currencyCode)} note="Recorded revenue ÷ actual orders" icon={ArrowUpRight} />
        <MetricCard label="Inventory valuation" value={formatCurrency(stockValue, workspace.currencyCode)} note={productCount === 0 ? "No tracked products recorded" : !workspace.currencyCode ? "Set a workspace currency" : uncostedCount ? `${uncostedCount} products need unit cost` : "Costed, tracked products only"} icon={Boxes} />
      </div>

      <div className="mt-3 grid gap-3 sm:grid-cols-3">
        <article className="dashboard-missing-card"><span className="grid h-8 w-8 place-items-center rounded-lg bg-amber-400/[.08] text-amber-200"><ArrowDownRight size={16} /></span><div><p className="text-sm font-medium text-slate-200">Gross profit</p><p className="mt-1 text-xs leading-5 text-slate-500">Unavailable until actual order line items and product costs are recorded for the same period.</p></div></article>
        <article className="dashboard-missing-card"><span className="grid h-8 w-8 place-items-center rounded-lg bg-violet-400/[.08] text-violet-200"><MousePointerClick size={16} /></span><div><p className="text-sm font-medium text-slate-200">Conversion rate</p><p className="mt-1 text-xs leading-5 text-slate-500">Needs verified store sessions or visitor counts; no conversion rate is estimated.</p></div></article>
        <article className="dashboard-missing-card"><span className="grid h-8 w-8 place-items-center rounded-lg bg-sky-400/[.08] text-sky-200"><UsersRound size={16} /></span><div><p className="text-sm font-medium text-slate-200">Customer acquisition cost</p><p className="mt-1 text-xs leading-5 text-slate-500">Needs ad spend and attributed new-customer counts from connected sources.</p></div></article>
      </div>

      <div className="mt-6 grid gap-4 xl:grid-cols-[1.45fr_.85fr]">
        <section className="dashboard-panel p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3"><div><p className="dashboard-card-label">SALES PERFORMANCE</p><h2 className="font-display mt-2 text-lg font-semibold text-white">Recorded revenue trend</h2><p className="mt-1 text-xs text-slate-500">Actual order totals, {period === "all" ? "all time" : `last ${days} days`}{workspace.currencyCode ? ` · ${workspace.currencyCode}` : ""}</p></div><span className="real-data-badge"><span /> Actual data</span></div>
          <div className="mt-5"><RevenueChart points={chartPoints} currencyCode={workspace.currencyCode} /></div>
        </section>
        <section className="dashboard-panel flex flex-col p-5 sm:p-6">
          <div className="flex items-start justify-between"><div><p className="dashboard-card-label">INVENTORY HEALTH</p><h2 className="font-display mt-2 text-lg font-semibold text-white">Stock signals</h2></div><Link href="/dashboard/inventory" aria-label="Open inventory" className="text-slate-500 transition hover:text-cyan-200"><ArrowRight size={17} /></Link></div>
          <div className="mt-5 grid grid-cols-2 gap-3"><div className="stock-summary-card"><p className="text-xs text-slate-500">Low stock</p><p className="mt-2 text-2xl font-semibold tabular-nums text-amber-200">{lowCount}</p></div><div className="stock-summary-card"><p className="text-xs text-slate-500">Out of stock</p><p className="mt-2 text-2xl font-semibold tabular-nums text-rose-200">{outCount}</p></div></div>
          <p className="mt-4 text-xs leading-5 text-slate-500">{productCount ? `${productCount.toLocaleString()} tracked product${productCount === 1 ? "" : "s"} in the current workspace.` : "No tracked catalogue records yet."}</p>
          <Link href="/dashboard/inventory" className="button-secondary mt-auto w-full justify-center">Review inventory <ArrowRight size={14} /></Link>
        </section>
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-[1fr_.85fr]">
        <section className="dashboard-panel p-5 sm:p-6">
          <div className="flex items-start justify-between"><div><p className="dashboard-card-label">RECENT ACTIVITY</p><h2 className="font-display mt-2 text-lg font-semibold text-white">Recorded stock movements</h2></div><Link href="/dashboard/inventory" className="text-xs text-cyan-300 hover:text-white">View inventory <ArrowRight size={13} className="ml-1 inline" /></Link></div>
          {recentMovements.length === 0 ? <div className="mt-6 flex items-center gap-3 rounded-xl border border-dashed border-white/10 px-4 py-5"><span className="grid h-9 w-9 place-items-center rounded-lg bg-white/[.04] text-slate-400"><PackageSearch size={17} /></span><div><p className="text-sm text-slate-300">No activity recorded yet</p><p className="mt-1 text-xs text-slate-500">Stock adjustments will appear here when saved.</p></div></div> : <ul className="mt-4 divide-y divide-white/[.06]">{recentMovements.map((movement) => <li key={movement.id} className="flex items-center justify-between gap-4 py-3"><div className="min-w-0"><p className="truncate text-sm text-slate-200">{movement.name}</p><p className="mt-1 truncate text-xs text-slate-500">{movement.reason || "Stock movement"} · {new Date(movement.createdAt).toLocaleDateString()}</p></div><span className={`shrink-0 text-sm font-semibold ${movement.delta > 0 ? "text-emerald-300" : "text-amber-300"}`}>{movement.delta > 0 ? "+" : ""}{movement.delta}</span></li>)}</ul>}
        </section>
        <section className="dashboard-panel ai-insight-panel p-5 sm:p-6">
          <div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl border border-cyan-300/15 bg-cyan-300/[.06] text-cyan-200"><BrainCircuit size={19} /></span><div><p className="dashboard-card-label">AI BUSINESS INTELLIGENCE</p><h2 className="font-display mt-1 text-lg font-semibold text-white">Insight, grounded in data.</h2></div></div>
          <p className="mt-4 text-sm leading-6 text-slate-400">AI analysis is only useful when it can reference your actual records. The assistant will identify available inputs before drawing conclusions.</p>
          <div className="mt-4 rounded-xl border border-white/[.07] bg-slate-950/30 p-3.5"><p className="flex items-center gap-2 text-xs font-medium text-slate-300"><Sparkles size={14} className="text-cyan-300" /> Current data availability</p><p className="mt-2 text-xs leading-5 text-slate-500">{orderCount > 0 || productCount > 0 ? `${orderCount} actual orders · ${productCount} tracked products` : "No order or product records available yet."} AI responses need a configured model key.</p></div>
          <Link href="/dashboard/ai" className="button-secondary mt-4 w-full justify-center">Open AI assistant <ArrowRight size={14} /></Link>
        </section>
      </div>
      <p className="mt-5 text-[10px] leading-5 text-slate-600">Metrics use actual, non-estimated records from this workspace. Revenue and AOV exclude orders in currencies that do not match the workspace currency. Percent comparisons are shown only where a previous period has a non-zero baseline.</p>
    </div>
  );
}
