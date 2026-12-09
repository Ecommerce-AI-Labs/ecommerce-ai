"use client";

import { useMemo, useState } from "react";
import {
  ArrowDownRight,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Check,
  ChevronDown,
  CircleHelp,
  Download,
  Filter,
  MoreHorizontal,
  Package,
  Plus,
  RefreshCw,
  Search,
  ShoppingBag,
  UsersRound,
} from "lucide-react";
import { ChannelDonut, ExpenseChart, ProductBarChart, RevenueChart } from "@/components/charts";
import { Button, PageHeading, Panel, ProgressBar, SearchField, SelectField, StatusPill, TabList, Trend } from "@/components/ui";
import { campaigns, channels, customerSegments, dashboardMetrics, formatCurrency, formatNumber, pageMeta, products, rangeOptions, type PageId, type RangeOption } from "@/lib/mock-data";
import type { WorkspaceProps } from "@/components/views/dashboard-view";

type AnalyticsPageId = Extract<PageId, "revenue" | "products" | "customers" | "financial" | "marketing" | "sales" | "behavior">;

function ModuleHeading({ page, range, currency, onRangeChange, onToast, actions }: { page: AnalyticsPageId; range: RangeOption; currency: string; onRangeChange: (range: RangeOption) => void; onToast: (message: string) => void; actions?: React.ReactNode }) {
  const meta = pageMeta[page];
  return <PageHeading eyebrow={meta.eyebrow} title={meta.title} description={meta.description} actions={<>{actions}<SelectField value={range} aria-label="Date range" onChange={(event) => onRangeChange(event.target.value as RangeOption)}>{rangeOptions.map((item) => <option key={item}>{item}</option>)}</SelectField><Button size="sm" icon={<Download size={14} />} onClick={() => onToast(`${meta.title} export prepared in ${currency}`)}>Export</Button></>} />;
}

function SummaryStat({ label, value, change, positive = true, note }: { label: string; value: string; change?: string; positive?: boolean; note?: string }) {
  return <div className="summary-stat"><span className="summary-stat-label">{label}</span><strong>{value}</strong><div className="summary-stat-foot">{change ? <Trend value={change} positive={positive} /> : <span className="summary-stat-note">{note}</span>}{change && note && <span className="summary-stat-note">{note}</span>}</div></div>;
}

function RevenueWorkspace({ props }: { props: WorkspaceProps }) {
  const [tab, setTab] = useState("Revenue");
  const { range, currency, onRangeChange, onToast, onNavigate } = props;
  const tabs = ["Revenue", "Net profit", "Growth"];
  return <div className="workspace-stack">
    <ModuleHeading page="revenue" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} />
    <div className="summary-stat-grid four"><SummaryStat label="Total revenue" value={formatCurrency(284592, currency, true)} change="12.8%" positive note="vs previous period" /><SummaryStat label="Gross profit" value={formatCurrency(151889, currency, true)} change="14.2%" positive note="53.4% gross margin" /><SummaryStat label="Net profit" value={formatCurrency(68412, currency, true)} change="9.4%" positive note="24.1% net margin" /><SummaryStat label="Revenue growth" value="12.8%" change="2.6 pp" positive note="year over year" /></div>
    <div className="analytics-grid-two">
      <Panel className="chart-panel" title="Revenue & profitability" subtitle="A daily view of top-line and take-home performance" action={<TabList tabs={tabs} value={tab} onChange={setTab} />}>
        <div className="chart-panel-summary"><strong>{tab === "Net profit" ? formatCurrency(68412, currency, true) : tab === "Growth" ? "12.8%" : formatCurrency(284592, currency, true)}</strong><Trend value={tab === "Net profit" ? "9.4%" : "12.8%"} positive label="vs prior period" /></div>
        <div className="chart-legend"><span><i className="legend-dot legend-blue" /> {tab === "Net profit" ? "Net profit" : "Revenue"}</span><span><i className="legend-dot legend-green" /> Gross profit</span></div>
        <RevenueChart currency={currency} mode={tab === "Net profit" ? "profit" : "combined"} period={range} height={282} />
      </Panel>
      <Panel title="Revenue mix" subtitle="Across channels and store locations" action={<button type="button" className="panel-more" aria-label="Revenue mix details" onClick={() => onNavigate("stores")}><ArrowRight size={16} /></button>}>
        <ChannelDonut compact />
        <div className="revenue-mix-footer"><span>Online store leads by</span><strong>60.8%</strong><span>of total revenue</span></div>
      </Panel>
    </div>
    <Panel title="Revenue by product" subtitle="Top products ranked by net sales" action={<button type="button" className="inline-link" onClick={() => onNavigate("products")}>Open product analytics <ArrowRight size={13} /></button>}>
      <ProductBarChart data={products.slice(0, 5)} currency={currency} height={258} />
    </Panel>
    <div className="analytics-grid-two">
      <Panel title="Store contribution" subtitle="Net revenue by storefront">
        <div className="contribution-list">{channels.map((channel) => <div className="contribution-row" key={channel.name}><div className="contribution-top"><span><i className="legend-dot" style={{ backgroundColor: channel.color }} />{channel.name}</span><strong>{formatCurrency(channel.revenue, currency, true)}</strong></div><ProgressBar value={channel.share} color={channel.color} /><div className="contribution-caption"><span>{channel.orders.toLocaleString()} orders</span><span>{channel.share}% of sales</span></div></div>)}</div>
      </Panel>
      <Panel title="Profitability breakdown" subtitle="Where $1 of revenue goes">
        <div className="profit-waterfall">{[{ label: "Revenue", amount: "$1.00", percent: 100, color: "#7385e8" }, { label: "Cost of goods", amount: "$0.47", percent: 47, color: "#a9a5ca" }, { label: "Gross profit", amount: "$0.53", percent: 53, color: "#74a387" }, { label: "Operating costs", amount: "$0.29", percent: 29, color: "#d4a16e" }, { label: "Net profit", amount: "$0.24", percent: 24, color: "#557b69" }].map((item) => <div className="waterfall-row" key={item.label}><span>{item.label}</span><div className="waterfall-track"><span style={{ width: `${item.percent}%`, background: item.color }} /></div><strong>{item.amount}</strong></div>)}</div>
      </Panel>
    </div>
  </div>;
}

function ProductWorkspace({ props }: { props: WorkspaceProps }) {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All categories");
  const [sort, setSort] = useState("Revenue: high to low");
  const { range, currency, onRangeChange, onToast } = props;
  const categories = ["All categories", ...Array.from(new Set(products.map((product) => product.category)))];
  const filteredProducts = useMemo(() => {
    const result = products.filter((product) => `${product.name} ${product.sku}`.toLowerCase().includes(search.toLowerCase()) && (category === "All categories" || product.category === category));
    return result.sort((a, b) => sort === "Revenue: high to low" ? b.revenue - a.revenue : sort === "Margin: high to low" ? b.margin - a.margin : b.units - a.units);
  }, [category, search, sort]);
  return <div className="workspace-stack">
    <ModuleHeading page="products" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button variant="primary" size="sm" icon={<Plus size={14} />} onClick={() => onToast("Product creation form opened — connect a store to publish new products")}>Add product</Button>} />
    <div className="summary-stat-grid four"><SummaryStat label="Products sold" value="2,308" change="10.4%" positive note="across 184 SKUs" /><SummaryStat label="Product revenue" value={formatCurrency(162670, currency, true)} change="15.6%" positive note="net of refunds" /><SummaryStat label="Avg. gross margin" value="51.8%" change="1.8 pp" positive note="vs previous period" /><SummaryStat label="Needs attention" value="3 products" note="2 low stock · 1 out of stock" /></div>
    <div className="analytics-grid-two product-analytics-top">
      <Panel title="Revenue leaders" subtitle="Sales by product · selected period"><ProductBarChart data={products.slice(0, 5)} currency={currency} height={248} /></Panel>
      <Panel title="Margin leaders" subtitle="Gross margin by product"><ProductBarChart data={products.slice().sort((a, b) => b.margin - a.margin).slice(0, 5)} dataKey="margin" currency={currency} height={248} /></Panel>
    </div>
    <Panel title="Product catalogue" subtitle={`${filteredProducts.length} products shown`} action={<div className="table-controls"><label className="table-search"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search products or SKU" /></label><SelectField value={category} onChange={(event) => setCategory(event.target.value)} aria-label="Filter by category">{categories.map((item) => <option key={item}>{item}</option>)}</SelectField><SelectField value={sort} onChange={(event) => setSort(event.target.value)} aria-label="Sort products"><option>Revenue: high to low</option><option>Margin: high to low</option><option>Units sold: high to low</option></SelectField></div>}>
      <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Product</th><th>Category</th><th>Revenue</th><th>Units sold</th><th>Gross margin</th><th>Growth</th><th>Stock</th><th /></tr></thead><tbody>{filteredProducts.map((product) => <tr key={product.sku}><td><div className="table-product"><span className="product-swatch" style={{ background: product.color }} /><span><strong>{product.name}</strong><small>{product.sku}</small></span></div></td><td>{product.category}</td><td className="table-strong">{formatCurrency(product.revenue, currency, true)}</td><td>{product.units.toLocaleString()}</td><td>{product.margin}%</td><td><span className={product.change >= 0 ? "positive-text" : "negative-text"}>{product.change > 0 ? "+" : ""}{product.change}%</span></td><td><StatusPill tone={product.status === "Healthy" ? "positive" : product.status === "Low stock" ? "warning" : "danger"} dot>{product.status}</StatusPill></td><td><button className="table-row-more" type="button" aria-label={`View ${product.name}`} onClick={() => onToast(`${product.name} product details opened`)}><MoreHorizontal size={16} /></button></td></tr>)}</tbody></table>{filteredProducts.length === 0 && <div className="table-empty">No products match those filters.</div>}</div>
    </Panel>
  </div>;
}

function CustomerWorkspace({ props }: { props: WorkspaceProps }) {
  const [segment, setSegment] = useState("All customers");
  const { range, currency, onRangeChange, onToast, onNavigate } = props;
  return <div className="workspace-stack">
    <ModuleHeading page="customers" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} />
    <div className="summary-stat-grid five"><SummaryStat label="Total customers" value="2,416" change="11.2%" positive note="lifetime" /><SummaryStat label="New customers" value="934" change="14.6%" positive note="this period" /><SummaryStat label="Returning customers" value="38.6%" change="2.1 pp" positive note="retention rate" /><SummaryStat label="Lifetime value" value={formatCurrency(184.3, currency)} change="6.8%" positive note="average customer" /><SummaryStat label="Acquisition cost" value={formatCurrency(24.8, currency)} change="6.4%" positive note="cost per customer" /></div>
    <div className="analytics-grid-two">
      <Panel title="Customer acquisition" subtitle="New and returning customers over time" action={<TabList tabs={["Customers", "Revenue"]} value={segment === "All customers" ? "Customers" : "Revenue"} onChange={(value) => setSegment(value === "Customers" ? "All customers" : "Revenue")} />}>
        <div className="customer-chart-summary"><strong>{segment === "Revenue" ? formatCurrency(96840, currency, true) : "1,451"}</strong><span>first-time customers <i className="legend-dot legend-blue" /></span><strong className="secondary-chart-number">965</strong><span>returning <i className="legend-dot legend-green" /></span></div>
        <RevenueChart currency={currency} mode={segment === "Revenue" ? "combined" : "orders"} period={range} height={266} />
      </Panel>
      <Panel title="Customer segments" subtitle="Your audience by buying relationship" action={<button type="button" className="panel-more" aria-label="Customer segment help" onClick={() => onToast("Customer segments are based on order history and recency")}><CircleHelp size={16} /></button>}>
        <div className="segment-list">{customerSegments.map((item) => <div className="segment-row" key={item.name}><div className="segment-meta"><span><i className="legend-dot" style={{ background: item.color }} />{item.name}</span><strong>{item.customers}</strong></div><ProgressBar value={item.share} color={item.color} /><div className="segment-sub"><span>{item.share}% of audience</span><span>{formatCurrency(item.spend, currency)} avg. spend</span></div></div>)}</div>
      </Panel>
    </div>
    <div className="analytics-grid-three">
      <Panel title="Repeat purchase" subtitle="By customer cohort"><div className="repeat-stats"><div><span>Second order</span><strong>28.4%</strong><small>within 60 days</small></div><div><span>Third order</span><strong>14.8%</strong><small>within 90 days</small></div><div><span>Avg. frequency</span><strong>2.6×</strong><small>orders per year</small></div></div><button type="button" className="panel-bottom-link" onClick={() => onNavigate("behavior")}>Explore buying behaviour <ArrowRight size={14} /></button></Panel>
      <Panel title="Customer health" subtitle="Retention and churn indicators"><div className="health-indicator"><span className="health-score">78</span><div><strong>Retention is healthy</strong><p>Repeat rate improved 2.1 points this month.</p></div></div><div className="health-progress"><span>At-risk customers</span><ProgressBar value={11.6} color="#d3a16f" /><strong>11.6%</strong></div><div className="health-progress"><span>Churned this month</span><ProgressBar value={4.2} color="#c28b8b" /><strong>4.2%</strong></div></Panel>
      <Panel title="Customer insight" subtitle="An opportunity to retain more buyers"><div className="customer-insight-card"><span className="customer-insight-icon"><UsersRound size={16} /></span><strong>First 30 days matter most</strong><p>Customers who make a second purchase within 30 days have a 2.3× higher 12-month value.</p><button type="button" className="inline-link" onClick={() => onNavigate("behavior")}>Explore customer journeys <ArrowRight size={13} /></button></div></Panel>
    </div>
  </div>;
}

function FinancialWorkspace({ props }: { props: WorkspaceProps }) {
  const { range, currency, onRangeChange, onToast } = props;
  return <div className="workspace-stack">
    <ModuleHeading page="financial" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} />
    <div className="summary-stat-grid five"><SummaryStat label="Net revenue" value={formatCurrency(284592, currency, true)} change="12.8%" positive note="after refunds" /><SummaryStat label="Cost of goods" value={formatCurrency(132703, currency, true)} change="10.3%" positive={false} note="46.6% of revenue" /><SummaryStat label="Gross profit" value={formatCurrency(151889, currency, true)} change="14.2%" positive note="53.4% margin" /><SummaryStat label="Operating expenses" value={formatCurrency(83477, currency, true)} change="8.6%" positive={false} note="29.3% of revenue" /><SummaryStat label="Net profit" value={formatCurrency(68412, currency, true)} change="9.4%" positive note="24.1% margin" /></div>
    <div className="analytics-grid-two">
      <Panel className="chart-panel" title="Financial performance" subtitle="Revenue, operating costs, and net profit" action={<button type="button" className="panel-more" aria-label="Export financial chart" onClick={() => onToast("Financial chart exported")}><Download size={15} /></button>}><div className="chart-legend"><span><i className="legend-dot legend-blue" /> Revenue</span><span><i className="legend-dot legend-green" /> Net profit</span><span><i className="legend-dot legend-amber" /> Orders</span></div><RevenueChart currency={currency} mode="combined" period={range} height={288} /></Panel>
      <Panel title="Expenses by category" subtitle="Operating costs and cost of goods"><ExpenseChart /></Panel>
    </div>
    <Panel title="Profit & loss overview" subtitle="Management view · selected period" action={<Button size="sm" icon={<Download size={14} />} onClick={() => onToast("Profit & loss statement downloaded")}>Download statement</Button>}>
      <div className="financial-statement"><div className="statement-heading"><span>Account</span><span>Prior period</span><span>Change</span><span>This period</span></div>
        {[{ label: "Revenue", prior: "$252,265", change: "+12.8%", current: "$284,592", kind: "strong" }, { label: "Refunds & discounts", prior: "($11,420)", change: "+4.6%", current: "($11,946)", kind: "sub" }, { label: "Net revenue", prior: "$240,845", change: "+13.0%", current: "$272,646", kind: "strong" }, { label: "Cost of goods sold", prior: "($120,318)", change: "−10.3%", current: "($132,703)", kind: "sub" }, { label: "Gross profit", prior: "$120,527", change: "+14.2%", current: "$139,943", kind: "total" }, { label: "Operating expenses", prior: "($76,836)", change: "−8.6%", current: "($83,477)", kind: "sub" }, { label: "Net profit", prior: "$62,542", change: "+9.4%", current: "$68,412", kind: "total" }].map((row) => <div className={`statement-row statement-${row.kind}`} key={row.label}><span>{row.label}</span><span>{row.prior}</span><span className={row.change.startsWith("+") ? "positive-text" : "negative-text"}>{row.change}</span><strong>{row.current}</strong></div>)}
      </div>
      <div className="cash-flow-banner"><span className="cash-icon"><RefreshCw size={16} /></span><div><strong>Operating cash flow</strong><small>Positive cash generation this period</small></div><strong className="cash-flow-value">{formatCurrency(57280, currency, true)}</strong><Trend value="8.2%" positive /></div>
    </Panel>
  </div>;
}

function MarketingWorkspace({ props }: { props: WorkspaceProps }) {
  const [status, setStatus] = useState("All campaigns");
  const [search, setSearch] = useState("");
  const { range, currency, onRangeChange, onToast } = props;
  const shown = campaigns.filter((campaign) => `${campaign.name} ${campaign.channel}`.toLowerCase().includes(search.toLowerCase()) && (status === "All campaigns" || campaign.status === status));
  return <div className="workspace-stack">
    <ModuleHeading page="marketing" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" variant="primary" icon={<Plus size={14} />} onClick={() => onToast("Campaign creation requires a connected ad platform")}>New campaign</Button>} />
    <div className="summary-stat-grid five"><SummaryStat label="Ad spend" value={formatCurrency(30320, currency, true)} change="8.4%" positive={false} note="this period" /><SummaryStat label="Blended ROAS" value="4.82x" change="0.5x" positive note="target 4.0x" /><SummaryStat label="Acquisition cost" value={formatCurrency(24.8, currency)} change="6.4%" positive note="per customer" /><SummaryStat label="Click-through rate" value="2.84%" change="0.3 pp" positive note="across channels" /><SummaryStat label="Attributed revenue" value={formatCurrency(146380, currency, true)} change="16.7%" positive note="51.4% of sales" /></div>
    <div className="analytics-grid-two">
      <Panel title="Campaign revenue" subtitle="Attributed sales across paid media" action={<span className="panel-range-label">Last 30 days <ChevronDown size={12} /></span>}><ProductBarChart data={campaigns.map((campaign) => ({ name: campaign.name, revenue: campaign.revenue, color: campaign.roas > 5 ? "#7385e8" : "#a4afe9" }))} currency={currency} height={236} /></Panel>
      <Panel title="Channel efficiency" subtitle="Return on ad spend by network"><div className="channel-efficiency-list">{[{ name: "Meta Ads", spend: "$17,760", roas: 5.22, color: "#6f83d5" }, { name: "Google Ads", spend: "$8,640", roas: 4.61, color: "#77a07c" }, { name: "TikTok Ads", spend: "$3,920", roas: 3.03, color: "#85828f" }].map((item) => <div className="channel-efficiency-item" key={item.name}><div className="efficiency-heading"><span className="campaign-dot" style={{ background: item.color }} /><strong>{item.name}</strong><span>{item.spend} spend</span><b>{item.roas.toFixed(2)}x</b></div><ProgressBar value={(item.roas / 6) * 100} color={item.color} /><div className="efficiency-foot"><span>ROAS</span><span>{item.roas >= 4 ? "Above target" : "Review target"}</span></div></div>)}</div><div className="attribution-note"><BarChart3 size={14} /><span>Attribution uses a 7-day click / 1-day view model.</span><button type="button" onClick={() => onToast("Attribution settings opened")}>Adjust</button></div></Panel>
    </div>
    <Panel title="Campaign performance" subtitle={`${shown.length} campaigns · paid channel results`} action={<div className="table-controls"><label className="table-search"><Search size={14} /><input placeholder="Search campaigns" value={search} onChange={(event) => setSearch(event.target.value)} /></label><SelectField value={status} onChange={(event) => setStatus(event.target.value)} aria-label="Campaign status"><option>All campaigns</option><option>Scaling</option><option>On track</option><option>Review</option></SelectField></div>}>
      <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Campaign</th><th>Channel</th><th>Spend</th><th>Attributed revenue</th><th>ROAS</th><th>CAC</th><th>Trend</th><th>Status</th></tr></thead><tbody>{shown.map((campaign) => <tr key={campaign.name}><td className="table-strong">{campaign.name}</td><td>{campaign.channel}</td><td>{formatCurrency(campaign.spend, currency, true)}</td><td className="table-strong">{formatCurrency(campaign.revenue, currency, true)}</td><td>{campaign.roas.toFixed(2)}x</td><td>{formatCurrency(campaign.cac, currency)}</td><td><span className={campaign.trend > 0 ? "positive-text" : "negative-text"}>{campaign.trend > 0 ? "+" : ""}{campaign.trend}%</span></td><td><StatusPill tone={campaign.status === "Review" ? "warning" : "positive"} dot>{campaign.status}</StatusPill></td></tr>)}</tbody></table>{shown.length === 0 && <div className="table-empty">No campaigns match those filters.</div>}</div>
    </Panel>
  </div>;
}

const orderData = [
  { id: "#NS-8421", customer: "Olivia Martin", channel: "Online store", date: "May 16, 10:42 AM", amount: 128.4, status: "Completed" },
  { id: "#NS-8420", customer: "Ravi Patel", channel: "Amazon", date: "May 16, 10:18 AM", amount: 86.2, status: "Processing" },
  { id: "#NS-8419", customer: "Emma Chen", channel: "Online store", date: "May 16, 9:54 AM", amount: 214.0, status: "Completed" },
  { id: "#NS-8418", customer: "Noah Williams", channel: "Wholesale", date: "May 16, 9:12 AM", amount: 640, status: "Pending" },
  { id: "#NS-8417", customer: "Sofia Garcia", channel: "Online store", date: "May 16, 8:48 AM", amount: 72.6, status: "Completed" },
  { id: "#NS-8416", customer: "Ethan Brooks", channel: "Social commerce", date: "May 16, 8:31 AM", amount: 94.8, status: "Refunded" },
];

function SalesWorkspace({ props }: { props: WorkspaceProps }) {
  const [filter, setFilter] = useState("All orders");
  const [search, setSearch] = useState("");
  const [sortNewest, setSortNewest] = useState(true);
  const { range, currency, onRangeChange, onToast } = props;
  const displayed = orderData.filter((order) => `${order.id} ${order.customer} ${order.channel}`.toLowerCase().includes(search.toLowerCase()) && (filter === "All orders" || order.status === filter));
  if (!sortNewest) displayed.reverse();
  return <div className="workspace-stack">
    <ModuleHeading page="sales" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} actions={<Button size="sm" icon={<RefreshCw size={14} />} onClick={() => onToast("Sales data refreshed")}>Refresh</Button>} />
    <div className="summary-stat-grid five"><SummaryStat label="Total orders" value="3,284" change="8.6%" positive note="vs previous period" /><SummaryStat label="Completed" value="3,031" change="9.1%" positive note="92.3% of orders" /><SummaryStat label="Pending" value="84" note="Need fulfilment" /><SummaryStat label="Cancelled & refunded" value="169" change="1.2%" positive note="lower is better" /><SummaryStat label="Average order value" value={formatCurrency(86.69, currency)} change="3.9%" positive note="per order" /></div>
    <div className="analytics-grid-two"><Panel title="Order volume" subtitle="Daily order and sales trends" action={<div className="chart-legend compact"><span><i className="legend-dot legend-blue" /> Orders</span><span><i className="legend-dot legend-green" /> Profit</span></div>}><RevenueChart currency={currency} mode="orders" period={range} height={255} /></Panel><Panel title="Sales by channel" subtitle="Orders and average order value">{channels.map((channel) => <div className="sales-channel-row" key={channel.name}><div className="sales-channel-head"><span><i className="legend-dot" style={{ background: channel.color }} />{channel.name}</span><strong>{channel.orders.toLocaleString()}</strong></div><ProgressBar value={(channel.orders / 3284) * 100} color={channel.color} /><div className="sales-channel-foot"><span>{channel.share}% of revenue</span><span>{formatCurrency(channel.revenue / channel.orders, currency)} AOV</span></div></div>)}</Panel></div>
    <Panel title="Recent orders" subtitle={`${displayed.length} orders shown · last synced 12 minutes ago`} action={<div className="table-controls"><label className="table-search"><Search size={14} /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Order, customer or channel" /></label><SelectField value={filter} onChange={(event) => setFilter(event.target.value)} aria-label="Filter orders"><option>All orders</option><option>Completed</option><option>Processing</option><option>Pending</option><option>Refunded</option></SelectField><button className="table-sort-button" type="button" onClick={() => setSortNewest(!sortNewest)}><Filter size={13} />{sortNewest ? "Newest" : "Oldest"}</button></div>}>
      <div className="data-table-wrap"><table className="data-table"><thead><tr><th>Order</th><th>Customer</th><th>Channel</th><th>Date</th><th>Total</th><th>Status</th><th /></tr></thead><tbody>{displayed.map((order) => <tr key={order.id}><td className="table-strong">{order.id}</td><td>{order.customer}</td><td>{order.channel}</td><td>{order.date}</td><td className="table-strong">{formatCurrency(order.amount, currency)}</td><td><StatusPill tone={order.status === "Completed" ? "positive" : order.status === "Refunded" ? "danger" : "warning"} dot>{order.status}</StatusPill></td><td><button className="table-row-more" type="button" aria-label={`Open order ${order.id}`} onClick={() => onToast(`Order ${order.id} details opened`)}><ArrowRight size={15} /></button></td></tr>)}</tbody></table>{displayed.length === 0 && <div className="table-empty">No orders match your search.</div>}</div>
    </Panel>
  </div>;
}

function BehaviorWorkspace({ props }: { props: WorkspaceProps }) {
  const [activeJourney, setActiveJourney] = useState("Purchase journey");
  const { range, currency, onRangeChange, onToast, onNavigate } = props;
  const journey = [{ label: "Product view", users: 24820, percent: 100, color: "#7787d8" }, { label: "Added to cart", users: 3560, percent: 14.3, color: "#8d91cf" }, { label: "Reached checkout", users: 2104, percent: 8.5, color: "#98a0c2" }, { label: "Completed purchase", users: 849, percent: 3.4, color: "#7b9e87" }];
  return <div className="workspace-stack">
    <ModuleHeading page="behavior" range={range} currency={currency} onRangeChange={onRangeChange} onToast={onToast} />
    <div className="summary-stat-grid five"><SummaryStat label="Returning customer rate" value="38.6%" change="2.1 pp" positive note="this period" /><SummaryStat label="Purchase frequency" value="2.6×" change="0.3×" positive note="orders per year" /><SummaryStat label="Cart abandonment" value="64.2%" change="1.8 pp" positive note="lower is better" /><SummaryStat label="Avg. time to purchase" value="4.8 days" change="0.6 days" positive note="from first visit" /><SummaryStat label="Pages per session" value="5.2" change="4.4%" positive note="engagement" /></div>
    <div className="analytics-grid-two">
      <Panel title="Customer journey" subtitle="From first product view to completed order" action={<TabList tabs={["Purchase journey", "Returning buyers"]} value={activeJourney} onChange={setActiveJourney} />}>
        <div className="journey-funnel">{journey.map((step, index) => <div className="journey-step" key={step.label}><div className="journey-meta"><span className="journey-index">0{index + 1}</span><strong>{step.label}</strong><span>{step.users.toLocaleString()} sessions</span><b>{step.percent}%</b></div><div className="journey-bar-track"><span style={{ width: `${step.percent}%`, background: step.color }} /></div>{index < journey.length - 1 && <div className="journey-drop">{((journey[index].users - journey[index + 1].users) / journey[index].users * 100).toFixed(1)}% drop-off <ArrowDownRight size={12} /></div>}</div>)}</div>
      </Panel>
      <Panel title="Product preferences" subtitle="Most frequently purchased categories"><div className="preference-list">{[{ name: "Accessories", orders: 1034, share: 31.5, color: "#7485e8" }, { name: "Travel", orders: 864, share: 26.3, color: "#8da2c7" }, { name: "Stationery", orders: 618, share: 18.8, color: "#c18f87" }, { name: "Workspace", orders: 422, share: 12.8, color: "#82a188" }, { name: "Outdoors & home", orders: 346, share: 10.6, color: "#d3a16e" }].map((item) => <div className="preference-row" key={item.name}><div><span className="preference-dot" style={{ background: item.color }} /><strong>{item.name}</strong></div><div><ProgressBar value={item.share} color={item.color} /></div><span>{item.orders.toLocaleString()}</span><strong>{item.share}%</strong></div>)}</div><button type="button" className="panel-bottom-link" onClick={() => onNavigate("products")}>Explore product preferences <ArrowRight size={14} /></button></Panel>
    </div>
    <div className="analytics-grid-three">
      <Panel title="Buying patterns" subtitle="Weekly purchase activity"><div className="heatmap-grid"><div className="heatmap-labels"><span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span></div><div className="heatmap-days">{Array.from({ length: 35 }, (_, index) => <span key={index} style={{ opacity: [0.13, 0.3, 0.54, 0.72, 0.9][(index * 3 + Math.floor(index / 5)) % 5] }} title={`Activity level ${(index * 3) % 5 + 1}`} />)}</div></div><div className="heatmap-caption"><span>Less activity</span><i /><i /><i /><i /><i /><span>More activity</span></div><p className="behavior-note">Weekend orders are 22% higher, with peak activity around 8–10 PM.</p></Panel>
      <Panel title="Returning customers" subtitle="Repeat purchases by month"><div className="retention-curve"><div className="retention-point"><span className="curve-number">100%</span><span className="curve-dot" /><small>First order</small></div><div className="retention-connector" /><div className="retention-point"><span className="curve-number">38.6%</span><span className="curve-dot" /><small>30 days</small></div><div className="retention-connector" /><div className="retention-point"><span className="curve-number">22.4%</span><span className="curve-dot" /><small>60 days</small></div><div className="retention-connector" /><div className="retention-point"><span className="curve-number">14.8%</span><span className="curve-dot" /><small>90 days</small></div></div><div className="retention-summary"><ArrowUpRight size={14} /> Repeat purchase rate improved 2.1 points over last month</div></Panel>
      <Panel title="Behaviour insight" subtitle="AI observation"><div className="behavior-insight"><span className="behavior-insight-icon"><ShoppingBag size={16} /></span><strong>Bundles lift order value</strong><p>Customers who add a second category to their cart spend 43% more. Consider pairing travel accessories with your best-selling bags.</p><Button size="sm" onClick={() => onToast("Bundle experiment added to your opportunities")}>Create an experiment <ArrowRight size={13} /></Button></div></Panel>
    </div>
  </div>;
}

export function AnalyticsView({ page, ...props }: WorkspaceProps & { page: AnalyticsPageId }) {
  if (page === "revenue") return <RevenueWorkspace props={props} />;
  if (page === "products") return <ProductWorkspace props={props} />;
  if (page === "customers") return <CustomerWorkspace props={props} />;
  if (page === "financial") return <FinancialWorkspace props={props} />;
  if (page === "marketing") return <MarketingWorkspace props={props} />;
  if (page === "sales") return <SalesWorkspace props={props} />;
  return <BehaviorWorkspace props={props} />;
}
