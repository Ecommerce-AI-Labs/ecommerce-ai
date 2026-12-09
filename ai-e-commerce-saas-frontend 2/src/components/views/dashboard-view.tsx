"use client";

import { useState } from "react";
import {
  ArrowRight,
  ArrowUpRight,
  Box,
  CalendarDays,
  Clock3,
  Download,
  MoreHorizontal,
  RefreshCw,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { ChannelDonut, RevenueChart } from "@/components/charts";
import { Button, KpiCard, PageHeading, Panel, SelectField, StatusPill, Trend } from "@/components/ui";
import {
  campaigns,
  channels,
  dashboardMetrics,
  formatCurrency,
  insightItems,
  pageMeta,
  products,
  rangeOptions,
  storePerformance,
  type PageId,
  type RangeOption,
} from "@/lib/mock-data";

export type WorkspaceProps = {
  range: RangeOption;
  currency: string;
  store: string;
  onRangeChange: (range: RangeOption) => void;
  onCurrencyChange: (currency: string) => void;
  onStoreChange: (store: string) => void;
  onNavigate: (page: PageId) => void;
  onToast: (message: string) => void;
};

const rangeMultiplier: Record<RangeOption, number> = {
  Today: 0.09,
  "Last 7 days": 0.31,
  "Last 30 days": 1,
  "Last 90 days": 2.74,
  "This month": 0.68,
  "Previous month": 0.91,
  "Custom range": 1,
};

function metricValue(raw: number, format: string, currency: string, multiplier: number) {
  const amount = raw * multiplier;
  if (format === "currency" || format === "currency-small") return formatCurrency(amount, currency, format === "currency");
  if (format === "number") return new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(amount);
  if (format === "percent") return `${amount.toFixed(2)}%`;
  if (format === "multiple") return `${amount.toFixed(2)}x`;
  return String(amount);
}

export function DashboardView({ range, currency, store, onRangeChange, onCurrencyChange, onStoreChange, onNavigate, onToast }: WorkspaceProps) {
  const [chartMode, setChartMode] = useState<"revenue" | "profit" | "orders" | "combined">("revenue");
  const [menuOpen, setMenuOpen] = useState(false);
  const multiplier = rangeMultiplier[range];

  return (
    <div className="workspace-stack">
      <PageHeading
        eyebrow={pageMeta.dashboard.eyebrow}
        title="Good morning, Olivia"
        description={`Here’s what’s happening across ${store === "All stores" ? "your business" : store} right now.`}
        actions={
          <>
            <SelectField value={range} onChange={(event) => onRangeChange(event.target.value as RangeOption)} aria-label="Date range">
              {rangeOptions.map((option) => <option key={option}>{option}</option>)}
            </SelectField>
            {range === "Custom range" && <input aria-label="Start date" type="date" className="date-input" defaultValue="2025-05-01" onChange={() => onToast("Custom date range updated")} />}
            <SelectField value={currency} onChange={(event) => onCurrencyChange(event.target.value)} aria-label="Reporting currency" className="currency-select">
              <option value="USD">USD $</option><option value="EUR">EUR €</option><option value="GBP">GBP £</option><option value="CAD">CAD $</option>
            </SelectField>
            <Button size="sm" icon={<Download size={14} />} onClick={() => onToast("Your overview export is ready")}>Export</Button>
          </>
        }
      />

      <div className="dashboard-context-row">
        <div className="context-note"><span className="live-dot" /> Data refreshed 12 minutes ago <span className="context-dot">·</span> Reporting in {currency}</div>
        <button className="text-action" type="button" onClick={() => onToast("Business data is up to date")}><RefreshCw size={13} /> Refresh data</button>
      </div>

      <div className="kpi-grid">
        {dashboardMetrics.map((metric) => {
          const positive = metric.id === "cac" ? metric.positive : metric.positive;
          return (
            <KpiCard
              key={metric.id}
              label={metric.label}
              value={metricValue(metric.raw, metric.format, currency, multiplier)}
              change={`${metric.change > 0 ? "+" : ""}${metric.change}${metric.id === "conversion" || metric.id === "margin" ? " pp" : metric.id === "roas" ? "x" : "%"}`}
              positive={positive}
              previous={metric.previous}
              series={metric.series}
            />
          );
        })}
      </div>

      <div className="dashboard-grid-main">
        <Panel
          className="chart-panel"
          title="Revenue performance"
          subtitle={`${range} · compared with previous period`}
          action={<button className="panel-more" type="button" aria-label="Chart options" onClick={() => setMenuOpen(!menuOpen)}><MoreHorizontal size={19} /></button>}
        >
          <div className="chart-panel-summary">
            <strong>{formatCurrency(284592 * multiplier, currency, true)}</strong>
            <Trend value="12.8%" positive label="vs. prior period" />
            {menuOpen && <div className="chart-more-menu"><button type="button" onClick={() => { onToast("Chart data downloaded as CSV"); setMenuOpen(false); }}>Download CSV</button><button type="button" onClick={() => { onToast("Chart added to your saved reports"); setMenuOpen(false); }}>Save to report</button></div>}
          </div>
          <div className="chart-mode-row">
            <div className="chart-legend">
              <span><i className="legend-dot legend-blue" /> Revenue</span><span><i className="legend-dot legend-green" /> Net profit</span><span><i className="legend-dot legend-amber" /> Orders</span>
            </div>
            <div className="segmented-control" role="tablist" aria-label="Chart metric">
              {(["revenue", "profit", "orders", "combined"] as const).map((mode) => <button key={mode} type="button" aria-selected={chartMode === mode} className={chartMode === mode ? "active" : ""} onClick={() => setChartMode(mode)}>{mode === "combined" ? "All" : mode[0].toUpperCase() + mode.slice(1)}</button>)}
            </div>
          </div>
          <RevenueChart currency={currency} mode={chartMode} period={range} height={250} />
          <div className="chart-footnote"><span><CalendarDays size={13} /> May 5 — May 16, 2025</span><span>Updated 12 min ago</span></div>
        </Panel>

        <Panel
          className="insights-panel"
          title="Today’s business brief"
          subtitle="Priority insights from your data"
          action={<span className="ai-mark"><Sparkles size={13} /> AI</span>}
        >
          <div className="insight-list">
            {insightItems.slice(0, 3).map((insight) => (
              <article className={`insight-item insight-${insight.type}`} key={insight.id}>
                <div className="insight-icon">{insight.type === "warning" ? <Box size={15} /> : insight.type === "success" ? <TrendingUp size={15} /> : <Sparkles size={15} />}</div>
                <div className="insight-copy">
                  <div className="insight-meta"><span>{insight.label}</span><span>{insight.impact}</span></div>
                  <strong>{insight.title}</strong>
                  <p>{insight.detail}</p>
                  <button className="insight-link" type="button" onClick={() => onNavigate(insight.page)}>{insight.action}<ArrowRight size={13} /></button>
                </div>
              </article>
            ))}
          </div>
          <button className="panel-bottom-link" type="button" onClick={() => onNavigate("business-manager")}>View full business analysis <ArrowRight size={14} /></button>
        </Panel>
      </div>

      <div className="dashboard-grid-lower">
        <Panel className="channel-panel" title="Revenue by channel" subtitle="Where your customers check out" action={<button className="inline-link" type="button" onClick={() => onNavigate("sales")}>View sales <ArrowRight size={13} /></button>}>
          <ChannelDonut compact />
        </Panel>

        <Panel className="product-panel" title="Top products" subtitle="By revenue · this period" action={<button className="inline-link" type="button" onClick={() => onNavigate("products")}>All products <ArrowRight size={13} /></button>}>
          <div className="top-product-list">
            {products.slice(0, 4).map((product, index) => (
              <div className="top-product-row" key={product.sku}>
                <span className="product-rank">0{index + 1}</span>
                <span className="product-swatch" style={{ backgroundColor: product.color }} />
                <div className="top-product-info"><strong>{product.name}</strong><span>{product.units} units sold</span></div>
                <div className="top-product-value"><strong>{formatCurrency(product.revenue, currency, true)}</strong><span className={product.change >= 0 ? "positive-text" : "negative-text"}>{product.change > 0 ? "+" : ""}{product.change}%</span></div>
              </div>
            ))}
          </div>
        </Panel>

        <Panel className="store-panel" title="Store performance" subtitle="Revenue contribution" action={<button className="inline-link" type="button" onClick={() => onNavigate("stores")}>Compare stores <ArrowRight size={13} /></button>}>
          <div className="store-mini-list">
            {storePerformance.slice(0, 3).map((item) => (
              <div className="store-mini-row" key={item.name}>
                <span className={`store-mini-avatar store-${item.color}`}>{item.name.split(" ")[1]?.[0] ?? "N"}</span>
                <div className="store-mini-info"><strong>{item.name}</strong><span>{item.share}% of total revenue</span></div>
                <div className="store-mini-value"><strong>{formatCurrency(item.revenue, currency, true)}</strong><Trend value={`${item.growth}%`} positive={item.growth >= 0} /></div>
              </div>
            ))}
          </div>
          <button className="all-stores-row" type="button" onClick={() => onStoreChange("All stores")}><span>All locations</span><strong>{formatCurrency(284592, currency, true)}</strong><ArrowUpRight size={14} /></button>
        </Panel>
      </div>

      <div className="dashboard-grid-bottom">
        <Panel title="Marketing snapshot" subtitle="Paid channels · May to date" action={<button className="inline-link" type="button" onClick={() => onNavigate("marketing")}>Campaign analytics <ArrowRight size={13} /></button>}>
          <div className="campaign-mini-table">
            <div className="table-header campaign-table-row"><span>Campaign</span><span>Spend</span><span>Revenue</span><span>ROAS</span></div>
            {campaigns.slice(0, 3).map((campaign) => <div className="campaign-table-row" key={campaign.name}><div className="campaign-cell"><span className="campaign-indicator" /><div><strong>{campaign.name}</strong><small>{campaign.channel}</small></div></div><span>{formatCurrency(campaign.spend, currency, true)}</span><strong>{formatCurrency(campaign.revenue, currency, true)}</strong><StatusPill tone={campaign.roas >= 4 ? "positive" : "warning"}>{campaign.roas.toFixed(2)}x</StatusPill></div>)}
          </div>
        </Panel>
        <Panel title="Customer pulse" subtitle="Acquisition and retention" action={<button className="inline-link" type="button" onClick={() => onNavigate("customers")}>Customer insights <ArrowRight size={13} /></button>}>
          <div className="customer-pulse-grid">
            <div><span className="pulse-label">New customers</span><strong>934</strong><Trend value="11.2%" positive /></div>
            <div><span className="pulse-label">Returning rate</span><strong>38.6%</strong><Trend value="2.1 pp" positive /></div>
          </div>
          <div className="retention-note"><span className="retention-icon"><Clock3 size={15} /></span><p><strong>Healthy repeat behaviour.</strong> Returning customers spend 1.8× more per order than first-time buyers.</p></div>
        </Panel>
      </div>

      <div className="dashboard-endnote"><span className="live-dot" /> Sample workspace data · Connected sources are configured in Integrations <button type="button" onClick={() => onNavigate("integrations")}>Manage sources <ArrowRight size={12} /></button></div>
    </div>
  );
}
