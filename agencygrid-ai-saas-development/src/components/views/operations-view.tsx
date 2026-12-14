"use client";

import { FormEvent, useMemo, useState, type ReactNode } from "react";
import {
  Activity,
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  Boxes,
  CalendarDays,
  Check,
  ChevronDown,
  Download,
  FileBarChart,
  FileText,
  Filter,
  MapPin,
  MoreHorizontal,
  PackageCheck,
  Plus,
  RefreshCw,
  Search,
  Settings2,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Warehouse,
} from "lucide-react";
import { ForecastChart, RevenueChart } from "@/components/charts";
import { Button, Field, Modal, PageHeading, Panel, ProgressBar, SearchField, SelectField, StatusPill, Switch, Trend } from "@/components/ui";
import { formatCurrency, formatNumber, inventory as seedInventory, pageMeta, rangeOptions, storePerformance, type PageId, type RangeOption } from "@/lib/mock-data";
import type { WorkspaceProps } from "@/components/views/dashboard-view";

type OperationsPageId = Extract<PageId, "inventory" | "stores" | "forecasting" | "reports">;

type InventoryItem = (typeof seedInventory)[number];

function OperationsHeading({ page, range, currency, onRangeChange, onToast, actions }: { page: OperationsPageId; range: RangeOption; currency: string; onRangeChange: (range: RangeOption) => void; onToast: (message: string) => void; actions?: ReactNode }) {
  const meta = pageMeta[page];
  return <PageHeading eyebrow={meta.eyebrow} title={meta.title} description={meta.description} actions={<>{actions}<SelectField value={range} aria-label="Date range" onChange={(event) => onRangeChange(event.target.value as RangeOption)}>{rangeOptions.map((item) => <option key={item}>{item}</option>)}</SelectField><Button size="sm" icon={<Download size={14} />} onClick={() => onToast(`${meta.title} export prepared in ${currency}`)}>Export</Button></>} />;
}

function OpsStat({ label, value, delta, good = true, detail }: { label: string; value: string; delta?: string; good?: boolean; detail?: string }) {
  return <div className="summary-stat"><span className="summary-stat-label">{label}</span><strong>{value}</strong><div className="summary-stat-foot">{delta ? <Trend value={delta} positive={good} /> : <span className="summary-stat-note">{detail}</span>}{delta && detail && <span className="summary-stat-note">{detail}</span>}</div></div>;
}

function InventoryWorkspace({ props }: { props: WorkspaceProps }) {
  const [rows, setRows] = useState<InventoryItem[]>(seedInventory);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("All stock");
  const [selected, setSelected] = useState<InventoryItem | null>(null);
  const [adjustment, setAdjustment] = useState("");
  const [adjustmentType, setAdjustmentType] = useState("Add units");
  const [locationFilter, setLocationFilter] = useState("All locations");
  const { range, currency, onRangeChange, onToast } = props;
  const locations = ["All locations", ...Array.from(new Set(rows.map((item) => item.location.split(" · ")[0])))];
  const filtered = useMemo(() => rows.filter((item) => `${item.name} ${item.sku} ${item.supplier}`.toLowerCase().includes(search.toLowerCase()) && (status === "All stock" || (status === "Needs reorder" ? item.status !== "Healthy" : item.status === status)) && (locationFilter === "All locations" || item.location.startsWith(locationFilter))), [rows, search, status, locationFilter]);
  const saveAdjustment = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!selected || !Number.isFinite(Number(adjustment)) || Number(adjustment) <= 0) return;
    const delta = Number(adjustment) * (adjustmentType === "Add units" ? 1 : -1);
    const nextStock = selected.onHand + delta;
    if (nextStock < 0) { onToast("Stock adjustment cannot reduce available inventory below zero"); return; }
    setRows((current) => current.map((item) => item.sku === selected.sku ? { ...item, onHand: nextStock, status: nextStock === 0 ? "Out of stock" : nextStock <= item.reorderAt ? "Low stock" : "Healthy" } : item));
    onToast(`${selected.name}: stock adjusted by ${delta > 0 ? "+" : ""}${delta} units`);
    setSelected(null);
    setAdjustment("");
  };
  return <div className="workspace-stack">
    <OperationsHeading page="inventory" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" variant="primary" icon={<Plus size={14} />} onClick={() => onToast("Product import ready — connect a commerce store to sync your full catalogue")}>Add products</Button>} />
    <div className="summary-stat-grid five"><OpsStat label="Inventory value" value={formatCurrency(187420, currency, true)} delta="8.1%" detail="at cost" /><OpsStat label="Active SKUs" value="184" detail="across 4 locations" /><OpsStat label="Units on hand" value="18,442" delta="2.4%" detail="vs previous period" /><OpsStat label="Low stock" value="3 products" detail="at reorder threshold" /><OpsStat label="Inventory turnover" value="4.8×" delta="0.4×" detail="annualised" /></div>
    <div className="inventory-alert-bar"><span className="alert-bar-icon"><Boxes size={15} /></span><span><strong>3 items need a decision</strong> — 1 product is out of stock and 2 are below their reorder point.</span><button type="button" onClick={() => setStatus("Needs reorder")}>Review at-risk stock <ArrowRight size={13} /></button></div>
    <Panel title="Product stock levels" subtitle={`${filtered.length} SKUs shown · latest movement 12 minutes ago`} action={<div className="table-controls"><label className="table-search"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search product, SKU or supplier" /></label><SelectField value={status} onChange={(event) => setStatus(event.target.value)} aria-label="Filter stock status"><option>All stock</option><option>Needs reorder</option><option>Healthy</option><option>Low stock</option><option>Out of stock</option></SelectField><SelectField value={locationFilter} onChange={(event) => setLocationFilter(event.target.value)} aria-label="Filter by location">{locations.map((item) => <option key={item}>{item}</option>)}</SelectField></div>}>
      <div className="data-table-wrap"><table className="data-table inventory-table"><thead><tr><th>Product</th><th>Location</th><th>On hand</th><th>Reserved</th><th>Reorder at</th><th>Inventory value</th><th>Status</th><th /></tr></thead><tbody>{filtered.map((item) => <tr key={item.sku}><td><div className="table-product"><span className="product-swatch" style={{ background: item.status === "Out of stock" ? "#c38b8b" : item.status === "Low stock" ? "#d7a368" : "#8aa68f" }} /><span><strong>{item.name}</strong><small>{item.sku} · {item.supplier}</small></span></div></td><td><span className="location-cell"><MapPin size={12} />{item.location}</span></td><td><strong>{item.onHand}</strong></td><td>{item.reserved}</td><td>{item.reorderAt}</td><td>{formatCurrency(item.onHand * item.unitCost, currency, true)}</td><td><StatusPill tone={item.status === "Healthy" ? "positive" : item.status === "Low stock" ? "warning" : "danger"} dot>{item.status}</StatusPill></td><td><button className="table-action-button" type="button" onClick={() => { setSelected(item); setAdjustment(""); setAdjustmentType("Add units"); }}>Adjust <ChevronDown size={12} /></button></td></tr>)}</tbody></table>{filtered.length === 0 && <div className="table-empty">No products match those inventory filters.</div>}</div>
      <div className="inventory-table-footer"><span>Showing {filtered.length} of 184 active SKUs · Sample catalogue</span><button type="button" onClick={() => onToast("Full inventory history opened")}>View inventory history <ArrowRight size={13} /></button></div>
    </Panel>
    <div className="analytics-grid-two">
      <Panel title="Replenishment watch" subtitle="Recommended based on recent sales velocity" action={<button type="button" className="inline-link" onClick={() => props.onNavigate("inventory-ai")}>Open inventory intelligence <ArrowRight size={13} /></button>}>
        <div className="reorder-list">{rows.filter((item) => item.status !== "Healthy").slice(0, 3).map((item, index) => <div className="reorder-row" key={item.sku}><span className={`reorder-priority priority-${index === 0 ? "high" : "medium"}`}>{index === 0 ? "URGENT" : "WATCH"}</span><div><strong>{item.name}</strong><small>{item.onHand} units left · reorder at {item.reorderAt}</small></div><div className="reorder-qty"><strong>{Math.max(item.reorderAt * 2 - item.onHand, item.reorderAt)} units</strong><small>suggested order</small></div><button type="button" aria-label={`Review reorder for ${item.name}`} onClick={() => { setSelected(item); setAdjustment(String(Math.max(item.reorderAt * 2 - item.onHand, item.reorderAt))); setAdjustmentType("Add units"); }}><ArrowRight size={14} /></button></div>)}</div>
      </Panel>
      <Panel title="Stock movement" subtitle="Units received vs. shipped · last 30 days"><div className="stock-movement-summary"><div><span>Units received</span><strong>+2,840</strong><em className="positive-text">↑ 6.3%</em></div><div><span>Units shipped</span><strong>−2,412</strong><em>84.9% sell-through</em></div><div className="stock-movement-bars">{[42, 58, 49, 73, 61, 82, 65, 91, 76, 88, 66, 95].map((height, index) => <span key={index} style={{ height: `${height}%` }} />)}</div><div className="movement-labels"><span>Apr 17</span><span>May 16</span></div></div></Panel>
    </div>
    <Modal open={Boolean(selected)} title="Adjust stock level" description={selected ? `${selected.name} · ${selected.sku} · ${selected.location}` : "Review stock adjustment"} onClose={() => setSelected(null)} footer={<><Button onClick={() => setSelected(null)}>Cancel</Button><Button variant="primary" onClick={() => document.getElementById("stock-adjustment-form")?.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }))}>Save adjustment</Button></>}>
      {selected && <form id="stock-adjustment-form" className="modal-form" onSubmit={saveAdjustment}><div className="stock-adjust-current"><span>Current available stock</span><strong>{selected.onHand} <small>units</small></strong><StatusPill tone={selected.status === "Healthy" ? "positive" : selected.status === "Low stock" ? "warning" : "danger"} dot>{selected.status}</StatusPill></div><Field label="Adjustment type"><SelectField value={adjustmentType} onChange={(event) => setAdjustmentType(event.target.value)}><option>Add units</option><option>Remove units</option></SelectField></Field><Field label="Quantity" hint="Enter a whole number greater than zero."><input className="text-input" type="number" min="1" step="1" required value={adjustment} onChange={(event) => setAdjustment(event.target.value)} placeholder="e.g. 24" /></Field><Field label="Reason"><SelectField defaultValue="Purchase order received"><option>Purchase order received</option><option>Cycle count correction</option><option>Damaged or lost units</option><option>Return to stock</option></SelectField></Field><div className="confirmation-note"><ShieldCheck size={15} /> This adjustment updates the local sample workspace only. Review before syncing to a connected store.</div><button type="submit" hidden>Submit</button></form>}
    </Modal>
  </div>;
}

function StoresWorkspace({ props }: { props: WorkspaceProps }) {
  const [view, setView] = useState("Combined overview");
  const { range, currency, onRangeChange, onToast, onStoreChange } = props;
  return <div className="workspace-stack">
    <OperationsHeading page="stores" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" icon={<Plus size={14} />} onClick={() => onToast("Connect a commerce platform to add another store")}>Add a store</Button>} />
    <div className="store-overview-toolbar"><div className="store-view-tabs"><button type="button" className={view === "Combined overview" ? "active" : ""} onClick={() => setView("Combined overview")}>Combined overview</button><button type="button" className={view === "Store comparison" ? "active" : ""} onClick={() => setView("Store comparison")}>Store comparison</button></div><span className="connected-store-note"><span className="live-dot" /> 4 sample storefronts · No live connections</span></div>
    <div className="summary-stat-grid four"><OpsStat label="Combined revenue" value={formatCurrency(284592, currency, true)} delta="12.8%" detail="all stores" /><OpsStat label="Combined orders" value="3,284" delta="8.6%" detail="all channels" /><OpsStat label="Best store margin" value="31.2%" detail="Northstar Wholesale" /><OpsStat label="Fastest growing" value="+14.2%" detail="Northstar Supply" /></div>
    <div className="store-card-grid">{storePerformance.map((store) => <article className="store-card" key={store.name}><div className="store-card-top"><span className={`store-card-icon store-${store.color}`}><Warehouse size={17} /></span><button type="button" aria-label={`${store.name} options`} onClick={() => onToast(`${store.name} settings opened`)}><MoreHorizontal size={18} /></button></div><div className="store-card-title"><strong>{store.name}</strong><StatusPill tone="neutral">Sample</StatusPill></div><p>{store.platform} · {store.location}</p><div className="store-card-revenue"><span>Revenue</span><strong>{formatCurrency(store.revenue, currency, true)}</strong><Trend value={`${store.growth}%`} positive={store.growth >= 0} /></div><div className="store-card-divider" /><div className="store-card-bottom"><div><span>Orders</span><strong>{store.orders.toLocaleString()}</strong></div><div><span>Profit margin</span><strong>{store.margin}%</strong></div><div><span>Contribution</span><strong>{store.share}%</strong></div></div><button className="store-card-link" type="button" onClick={() => { setView(store.name); onStoreChange(store.name); onToast(`${store.name} selected`); }}>View store dashboard <ArrowRight size={13} /></button></article>)}</div>
    <div className="analytics-grid-two"><Panel title={view === "Combined overview" || view === "Store comparison" ? "Store revenue comparison" : `${view} · performance`} subtitle="Revenue share and growth by storefront" action={<button className="panel-more" type="button" aria-label="Store comparison details" onClick={() => setView("Store comparison")}><ArrowRight size={15} /></button>}><div className="store-comparison-list">{storePerformance.map((item, index) => <div className="store-comparison-row" key={item.name}><span className="store-comparison-rank">0{index + 1}</span><span className={`store-mini-avatar store-${item.color}`}>{item.name.split(" ")[1]?.[0] ?? "N"}</span><div className="store-comparison-info"><strong>{item.name}</strong><small>{item.location} · {item.platform}</small></div><div className="store-comparison-bar"><ProgressBar value={item.share} color={index === 0 ? "#7385e8" : index === 1 ? "#9a88c7" : index === 2 ? "#d39e68" : "#7fa18a"} /></div><strong className="store-comparison-revenue">{formatCurrency(item.revenue, currency, true)}</strong><Trend value={`${item.growth}%`} positive={item.growth >= 0} /></div>)}</div></Panel><Panel title="Store data coverage" subtitle="A transparent view of sample source status"><div className="store-coverage-list">{storePerformance.map((item) => <div key={item.name}><span className="coverage-check"><Check size={12} /></span><span><strong>{item.name}</strong><small>Example business data · not synced</small></span><StatusPill tone="neutral">Not connected</StatusPill></div>)}</div><button type="button" className="panel-bottom-link" onClick={() => props.onNavigate("integrations")}>Manage platform integrations <ArrowRight size={14} /></button></Panel></div>
  </div>;
}

function ForecastWorkspace({ props }: { props: WorkspaceProps }) {
  const [scenario, setScenario] = useState("Expected");
  const [showConfidence, setShowConfidence] = useState(true);
  const [forecastMetric, setForecastMetric] = useState("Revenue");
  const { range, currency, onRangeChange, onToast } = props;
  return <div className="workspace-stack">
    <OperationsHeading page="forecasting" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" icon={<RefreshCw size={14} />} onClick={() => onToast("Forecast refreshed with current sample assumptions")}>Refresh forecast</Button>} />
    <div className="forecast-intro"><span className="forecast-icon"><Sparkles size={16} /></span><div><strong>Forecast updated May 16, 2025</strong><p>Based on 18 months of sample sales history, seasonality, and recent business trends.</p></div><div className="forecast-confidence"><span>Model confidence</span><strong>84%</strong><ProgressBar value={84} color="#73a184" /></div></div>
    <div className="summary-stat-grid four"><OpsStat label="Next 30 days revenue" value={formatCurrency(302000, currency, true)} delta="6.1%" detail="expected scenario" /><OpsStat label="Next 30 days profit" value={formatCurrency(72600, currency, true)} delta="5.4%" detail="expected scenario" /><OpsStat label="Projected orders" value="3,462" delta="5.4%" detail="next 30 days" /><OpsStat label="Forecast confidence" value="84%" detail="moderate-high confidence" /></div>
    <Panel className="forecast-panel" title={`${forecastMetric} forecast`} subtitle="Historical performance and 4-month projection" action={<div className="forecast-controls"><SelectField value={forecastMetric} onChange={(event) => setForecastMetric(event.target.value)} aria-label="Forecast metric"><option>Revenue</option><option>Net profit</option><option>Orders</option><option>Operating expenses</option></SelectField><button className={`confidence-toggle ${showConfidence ? "active" : ""}`} type="button" onClick={() => setShowConfidence(!showConfidence)}><span className="confidence-toggle-dot" /> Confidence range</button></div>}>
      <div className="forecast-legend"><span><i className="legend-dot legend-blue" /> Actual</span><span><i className="legend-dot legend-blue legend-dashed" /> Expected forecast</span>{showConfidence && <span><i className="legend-swatch-confidence" /> 80% confidence range</span>}<div className="scenario-toggle">{["Conservative", "Expected", "Optimistic"].map((item) => <button key={item} type="button" className={scenario === item ? "active" : ""} onClick={() => setScenario(item)}>{item}</button>)}</div></div>
      <ForecastChart currency={currency} height={302} />
      <div className="forecast-chart-caption"><span><CalendarDays size={13} /> Actual through May 2025 · Forecast June–September 2025</span><span>Seasonality-adjusted · {scenario} scenario</span></div>
    </Panel>
    <div className="scenario-card-grid">{[{ title: "Conservative", revenue: "$326k", profit: "$72k", margin: "22.1%", description: "Slower demand, current ad spend", tag: "−8% vs expected" }, { title: "Expected", revenue: "$358k", profit: "$89k", margin: "24.9%", description: "Current trajectory and seasonality", tag: "Most likely", recommended: true }, { title: "Optimistic", revenue: "$392k", profit: "$104k", margin: "26.5%", description: "Higher conversion and modest scaling", tag: "+9% vs expected" }].map((item) => <button key={item.title} type="button" className={`scenario-card ${item.recommended ? "recommended" : ""}`} onClick={() => { setScenario(item.title); onToast(`${item.title} forecast scenario selected`); }}><div className="scenario-card-heading"><strong>{item.title}</strong>{item.recommended && <StatusPill tone="info">Base case</StatusPill>}</div><p>{item.description}</p><div className="scenario-projections"><span><small>Revenue</small><strong>{item.revenue}</strong></span><span><small>Net profit</small><strong>{item.profit}</strong></span><span><small>Margin</small><strong>{item.margin}</strong></span></div><div className="scenario-card-footer"><span>{item.tag}</span><ArrowRight size={14} /></div></button>)}</div>
    <div className="analytics-grid-two"><Panel title="Demand outlook" subtitle="Units required · next 60 days"><div className="forecast-demand-list">{[{ name: "Field Notes — Set of 3", stock: 416, demand: 288, coverage: 43, color: "#7c91c8" }, { name: "Everyday Carry Backpack", stock: 142, demand: 226, coverage: 19, color: "#7ea187" }, { name: "Merino Travel Set", stock: 38, demand: 184, coverage: 8, color: "#d5a06c" }].map((item) => <div key={item.name} className="forecast-demand-row"><span className="product-swatch" style={{ background: item.color }} /><strong>{item.name}</strong><span>{item.stock} in stock</span><span>{item.demand} forecast</span><StatusPill tone={item.coverage < 14 ? "warning" : "positive"}>{item.coverage}d cover</StatusPill></div>)}</div></Panel><Panel title="Forecast assumptions" subtitle="Adjust the inputs behind this projection"><div className="assumption-list"><div><span>Historical sales window</span><strong>18 months</strong></div><div><span>Seasonality</span><StatusPill tone="positive">Included</StatusPill></div><div><span>Advertising spend</span><strong>Current pace</strong></div><div><span>Operating costs</span><strong>+3.0% / month</strong></div><div><span>Sample source coverage</span><StatusPill tone="neutral">No live connections</StatusPill></div></div><Button className="assumption-button" icon={<Settings2 size={14} />} onClick={() => onToast("Forecast assumptions editor opened")}>Edit assumptions</Button></Panel></div>
  </div>;
}

const reportSeeds = [
  { title: "Daily sales summary", category: "Sales", period: "May 16, 2025", updated: "12 min ago", format: "PDF" },
  { title: "Weekly business performance", category: "Performance", period: "May 12–18, 2025", updated: "1 hour ago", format: "PDF" },
  { title: "Monthly financial overview", category: "Finance", period: "April 2025", updated: "Yesterday", format: "PDF" },
  { title: "Paid marketing efficiency", category: "Marketing", period: "May 1–15, 2025", updated: "Yesterday", format: "CSV" },
  { title: "Top product performance", category: "Products", period: "Q1 2025", updated: "May 14", format: "PDF" },
  { title: "Customer retention cohort", category: "Customers", period: "Q1 2025", updated: "May 12", format: "PDF" },
];

function ReportsWorkspace({ props }: { props: WorkspaceProps }) {
  const [reports, setReports] = useState(reportSeeds);
  const [category, setCategory] = useState("All reports");
  const [search, setSearch] = useState("");
  const [period, setPeriod] = useState("Last 30 days");
  const [preview, setPreview] = useState<(typeof reportSeeds)[number] | null>(null);
  const { range, currency, onRangeChange, onToast } = props;
  const visibleReports = reports.filter((report) => `${report.title} ${report.category}`.toLowerCase().includes(search.toLowerCase()) && (category === "All reports" || report.category === category));
  const generate = () => { const item = { title: `${period} business performance report`, category: "Performance", period, updated: "Just now", format: "PDF" }; setReports((current) => [item, ...current]); setPreview(item); onToast("Report generated and ready to review"); };
  return <div className="workspace-stack">
    <OperationsHeading page="reports" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" variant="primary" icon={<Plus size={14} />} onClick={generate}>Generate report</Button>} />
    <div className="report-builder-banner"><span className="report-builder-icon"><FileBarChart size={18} /></span><div><strong>Make the next decision with confidence</strong><p>Choose a reporting period and build a shareable view across your key business areas.</p></div><div className="report-builder-actions"><SelectField value={period} onChange={(event) => setPeriod(event.target.value)} aria-label="Report period"><option>Today</option><option>Last 7 days</option><option>Last 30 days</option><option>Last 90 days</option><option>This month</option><option>Previous month</option><option>Q1 2025</option></SelectField><Button variant="primary" size="sm" icon={<Plus size={14} />} onClick={generate}>Create report</Button></div></div>
    <div className="report-type-grid">{[{ title: "Financial overview", icon: "◒", count: "8 reports", category: "Finance" }, { title: "Marketing performance", icon: "↗", count: "6 reports", category: "Marketing" }, { title: "Product performance", icon: "□", count: "12 reports", category: "Products" }, { title: "Customer insights", icon: "◎", count: "4 reports", category: "Customers" }].map((item) => <button type="button" className="report-type-card" key={item.title} onClick={() => { setCategory(item.category); setSearch(""); }}><span className="report-type-symbol">{item.icon}</span><strong>{item.title}</strong><small>{item.count}</small><ArrowRight size={14} /></button>)}</div>
    <Panel title="Recent reports" subtitle={`${visibleReports.length} reports · generated for Northstar Supply`} action={<div className="table-controls"><label className="table-search"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search reports" /></label><SelectField value={category} onChange={(event) => setCategory(event.target.value)} aria-label="Filter reports"><option>All reports</option><option>Finance</option><option>Marketing</option><option>Products</option><option>Customers</option><option>Sales</option><option>Performance</option></SelectField></div>}>
      <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Report</th><th>Category</th><th>Reporting period</th><th>Last generated</th><th>Format</th><th /></tr></thead><tbody>{visibleReports.map((report, index) => <tr key={`${report.title}-${index}`}><td><div className="report-name-cell"><span className="report-file-icon"><FileText size={15} /></span><strong>{report.title}</strong></div></td><td><StatusPill tone="neutral">{report.category}</StatusPill></td><td>{report.period}</td><td>{report.updated}</td><td>{report.format}</td><td><div className="report-row-actions"><button type="button" onClick={() => setPreview(report)}>Preview</button><button className="table-row-more" type="button" aria-label={`Download ${report.title}`} onClick={() => onToast(`${report.title} downloaded`)}><Download size={15} /></button></div></td></tr>)}</tbody></table>{visibleReports.length === 0 && <div className="table-empty">No reports match your filters.</div>}</div>
    </Panel>
    <div className="report-schedule-note"><span><CalendarDays size={15} /></span><div><strong>Make reporting a habit</strong><p>Schedule weekly or monthly reports to keep your team aligned.</p></div><Button size="sm" onClick={() => onToast("Report schedule configuration opened")}>Set up a schedule</Button></div>
    <Modal open={Boolean(preview)} title={preview?.title ?? "Report preview"} description={preview ? `${preview.category} report · ${preview.period}` : "Review report details"} onClose={() => setPreview(null)} wide footer={<><Button onClick={() => setPreview(null)}>Close preview</Button><Button variant="primary" icon={<Download size={14} />} onClick={() => { onToast(`${preview?.title ?? "Report"} exported as ${preview?.format ?? "PDF"}`); setPreview(null); }}>Export report</Button></>}>
      {preview && <div className="report-preview"><div className="preview-brand"><span className="preview-logo">N</span><div><strong>NORTHSTAR SUPPLY</strong><small>BUSINESS INTELLIGENCE · {preview.period.toUpperCase()}</small></div><StatusPill tone="positive">Sample data</StatusPill></div><div className="preview-kpis"><div><span>Revenue</span><strong>{formatCurrency(284592, currency, true)}</strong><em>↑ 12.8%</em></div><div><span>Net profit</span><strong>{formatCurrency(68412, currency, true)}</strong><em>↑ 9.4%</em></div><div><span>Orders</span><strong>3,284</strong><em>↑ 8.6%</em></div><div><span>Net margin</span><strong>24.1%</strong><em>↑ 1.4 pp</em></div></div><div className="preview-chart"><span>Revenue trend</span><RevenueChart currency={currency} mode="revenue" height={180} /></div><div className="preview-summary"><strong>Executive summary</strong><p>Revenue and net profit are trending positively versus the prior period. Growth is led by the online store, with strong demand for Everyday Carry Backpack and Field Notes. Three inventory risks and one paid campaign warrant review.</p></div></div>}
    </Modal>
  </div>;
}

export function OperationsView({ page, ...props }: WorkspaceProps & { page: OperationsPageId }) {
  if (page === "inventory") return <InventoryWorkspace props={props} />;
  if (page === "stores") return <StoresWorkspace props={props} />;
  if (page === "forecasting") return <ForecastWorkspace props={props} />;
  return <ReportsWorkspace props={props} />;
}
