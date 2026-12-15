"use client";

import { useCallback, useEffect, useState } from "react";
import { AlertCircle, RefreshCw, TrendingUp, Wallet, PackageCheck } from "lucide-react";

type Business = { id: number; name: string };
type StoreItem = { id: number; name: string; platform: string };
type CurrencyResult = {
  orders: number; units_sold: number; merchandise_sales_before_refunds: number;
  recorded_line_item_discounts: number; cost_of_goods_sold: number | null;
  gross_profit_before_refunds: number | null; gross_margin_percentage: number | null;
  cost_data_complete: boolean; costed_line_items: number; uncosted_line_items: number;
};
type Profitability = { period_days: number; by_currency: Record<string, CurrencyResult>; limitations: string[] };

async function api(path: string) {
  const response = await fetch(`/api/agency/${path}`, { cache: "no-store" });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || data.error || "Could not load profitability data");
  return data;
}
function money(value: number, currency: string) {
  try { return new Intl.NumberFormat(undefined, { style: "currency", currency, maximumFractionDigits: 2 }).format(value); }
  catch { return `${currency} ${value.toLocaleString()}`; }
}

export function ProfitabilityIntelligence() {
  const [businesses, setBusinesses] = useState<Business[]>([]);
  const [businessId, setBusinessId] = useState<number | null>(null);
  const [stores, setStores] = useState<StoreItem[]>([]);
  const [storeId, setStoreId] = useState<number | null>(null);
  const [days, setDays] = useState(30);
  const [data, setData] = useState<Profitability | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    api("businesses").then((result) => {
      if (!active) return;
      const items = result.businesses || [];
      setBusinesses(items);
      setBusinessId(items[0]?.id ?? null);
      if (!items.length) setLoading(false);
    }).catch((e) => { if (active) { setError(e.message); setLoading(false); } });
    return () => { active = false; };
  }, []);

  useEffect(() => {
    if (!businessId) return;
    let active = true;
    setStoreId(null); setData(null); setLoading(true); setError("");
    api(`businesses/${businessId}/stores`).then((result) => {
      if (!active) return;
      const items = (result.stores || []).filter((s: StoreItem) => s.platform.toLowerCase() === "shopify");
      setStores(items); setStoreId(items[0]?.id ?? null);
      if (!items.length) { setLoading(false); setError("No Shopify store is connected to this business yet."); }
    }).catch((e) => { if (active) { setError(e.message); setLoading(false); } });
    return () => { active = false; };
  }, [businessId]);

  const load = useCallback(async () => {
    if (!storeId) return;
    setLoading(true); setError("");
    try { setData(await api(`analytics/stores/${storeId}/profitability?days=${days}`)); }
    catch (e) { setError(e instanceof Error ? e.message : "Unable to load profitability"); }
    finally { setLoading(false); }
  }, [storeId, days]);
  useEffect(() => { if (storeId) load(); }, [storeId, days, load]);

  const currencies = Object.entries(data?.by_currency || {});
  return <div className="space-y-6">
    <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
      <div><p className="text-[10px] font-semibold uppercase tracking-[.16em] text-muted">Commerce intelligence</p><h1 className="mt-2 text-3xl font-semibold tracking-[-.06em]">Revenue & profitability</h1><p className="mt-2 text-xs text-muted">Merchandise sales, recorded discounts and cost coverage from synced Shopify data.</p></div>
      <div className="flex flex-wrap gap-2">
        <select aria-label="Business" value={businessId ?? ""} onChange={(e) => setBusinessId(Number(e.target.value))} className="rounded-xl border border-line bg-white px-3 py-2.5 text-xs">{businesses.map((b) => <option key={b.id} value={b.id}>{b.name}</option>)}</select>
        <select aria-label="Store" value={storeId ?? ""} onChange={(e) => setStoreId(Number(e.target.value))} className="rounded-xl border border-line bg-white px-3 py-2.5 text-xs">{stores.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}</select>
        <select aria-label="Date range" value={days} onChange={(e) => setDays(Number(e.target.value))} className="rounded-xl border border-line bg-white px-3 py-2.5 text-xs"><option value={7}>Last 7 days</option><option value={30}>Last 30 days</option><option value={90}>Last 90 days</option></select>
        <button onClick={load} disabled={!storeId || loading} className="inline-flex items-center gap-2 rounded-xl bg-ink px-3 py-2.5 text-xs font-semibold text-white disabled:opacity-50"><RefreshCw size={13}/> Refresh</button>
      </div>
    </div>
    {error && <div className="flex items-center gap-2 rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900"><AlertCircle size={15}/>{error}</div>}
    {loading && <div className="rounded-2xl border border-line bg-white p-8 text-sm text-muted">Calculating profitability from synced order and product-cost records…</div>}
    {!loading && data && <>
      {currencies.length === 0 ? <div className="rounded-2xl border border-line bg-white p-8 text-sm text-muted">No Shopify orders found in this period.</div> : currencies.map(([currency, v]) => <section key={currency} className="space-y-4">
        <div className="flex items-center justify-between"><h2 className="text-sm font-semibold">{currency} performance</h2><span className="text-[10px] text-muted">Last {data.period_days} days</span></div>
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <Metric icon={<Wallet size={15}/>} label="Merchandise sales · before refunds" value={money(v.merchandise_sales_before_refunds, currency)} />
          <Metric icon={<PackageCheck size={15}/>} label="Cost of goods sold" value={v.cost_of_goods_sold === null ? "Incomplete" : money(v.cost_of_goods_sold, currency)} detail={`${v.costed_line_items} costed · ${v.uncosted_line_items} missing`} />
          <Metric icon={<TrendingUp size={15}/>} label="Gross profit · before refunds" value={v.gross_profit_before_refunds === null ? "Unavailable" : money(v.gross_profit_before_refunds, currency)} detail={v.gross_margin_percentage === null ? "Requires complete unit costs" : `${v.gross_margin_percentage}% gross margin`} />
          <Metric icon={<Wallet size={15}/>} label="Recorded discounts" value={money(v.recorded_line_item_discounts, currency)} detail={`${v.orders} orders · ${v.units_sold} units`} />
        </div>
        {!v.cost_data_complete && <p className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-[10px] leading-5 text-amber-900">Gross profit is withheld because at least one sold line item has no recorded unit cost. Add variant costs in Shopify and sync again to complete this calculation.</p>}
      </section>)}
      <section className="rounded-2xl border border-line bg-white p-5"><h2 className="text-sm font-semibold">Calculation scope & limitations</h2><ul className="mt-3 list-disc space-y-2 pl-4 text-[10px] leading-5 text-muted">{data.limitations.map((item) => <li key={item}>{item}</li>)}</ul></section>
    </>}
  </div>;
}
function Metric({ icon, label, value, detail }: { icon: React.ReactNode; label: string; value: string; detail?: string }) { return <article className="rounded-2xl border border-line bg-white p-4"><div className="flex items-center gap-2 text-muted">{icon}<span className="text-[10px]">{label}</span></div><p className="mt-3 text-xl font-semibold tracking-tight">{value}</p>{detail && <p className="mt-1 text-[9px] text-muted">{detail}</p>}</article>; }
