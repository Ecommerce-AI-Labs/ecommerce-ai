"use client";

import { useEffect, useState, type FormEvent } from "react";
import { ArrowDownToLine, ArrowDownRight, ArrowUpRight, CircleDollarSign, LoaderCircle, Plus, Trash2, X } from "lucide-react";

type Transaction = {
  id: string;
  type: "revenue" | "expense";
  category: string;
  description: string | null;
  amount: string;
  currencyCode: string;
  isEstimate: boolean;
  source: string;
  occurredAt: string;
  createdAt: string;
};
type Summary = { revenue: number; expenses: number; recordedNet: number; count: number };
type Period = "7d" | "30d" | "90d" | "365d" | "all";

function formatMoney(amount: number, currencyCode: string | null) {
  if (!currencyCode) return null;
  try { return new Intl.NumberFormat(undefined, { style: "currency", currency: currencyCode, maximumFractionDigits: 2 }).format(amount); } catch { return null; }
}

async function parse<T>(response: Response): Promise<T> {
  const data = await response.json().catch(() => ({})) as T & { error?: string };
  if (!response.ok) throw new Error(data.error ?? "The request could not be completed.");
  return data;
}

function TransactionDialog({ onClose, onSaved }: { onClose: () => void; onSaved: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    const form = new FormData(event.currentTarget);
    const date = new Date(`${String(form.get("date"))}T12:00:00`).toISOString();
    try {
      const response = await fetch("/api/finance", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ type: form.get("type"), category: form.get("category"), description: form.get("description"), amount: Number(form.get("amount")), occurredAt: date }) });
      await parse(response);
      onSaved();
    } catch (caught) { setError(caught instanceof Error ? caught.message : "Record could not be saved."); setBusy(false); }
  }
  return <div className="dashboard-modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}><section className="dashboard-modal w-full max-w-[500px]" role="dialog" aria-modal="true" aria-labelledby="transaction-title"><div className="flex items-start justify-between border-b border-white/10 px-6 py-5"><div><p className="text-[10px] font-semibold tracking-[.2em] text-cyan-300">FINANCIAL RECORD</p><h2 id="transaction-title" className="font-display mt-2 text-xl font-semibold text-white">Add transaction</h2></div><button type="button" onClick={onClose} className="icon-button" aria-label="Close transaction dialog"><X size={18} /></button></div><form onSubmit={submit} className="space-y-4 px-6 py-5"><label className="dashboard-field"><span>Record type</span><select name="type" defaultValue="expense"><option value="revenue">Revenue received</option><option value="expense">Expense paid</option></select></label><label className="dashboard-field"><span>Category</span><input name="category" required maxLength={100} placeholder="Marketing, shipping, sales…" /></label><label className="dashboard-field"><span>Amount</span><input name="amount" type="number" min="0.01" step="0.01" required placeholder="0.00" /></label><label className="dashboard-field"><span>Date recorded</span><input name="date" type="date" required defaultValue={new Date().toISOString().slice(0, 10)} /></label><label className="dashboard-field"><span>Description <small>optional</small></span><input name="description" maxLength={500} placeholder="A short note for your team" /></label>{error && <p role="alert" className="dashboard-inline-error">{error}</p>}<div className="flex justify-end gap-3 border-t border-white/10 pt-4"><button type="button" onClick={onClose} className="button-secondary">Cancel</button><button type="submit" disabled={busy} className="button-primary">{busy ? <><LoaderCircle size={15} className="animate-spin" /> Saving…</> : "Save actual record"}</button></div></form></section></div>;
}

export function FinanceManager({ currencyCode: initialCurrency }: { currencyCode: string | null }) {
  const [items, setItems] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [currencyCode, setCurrencyCode] = useState<string | null>(initialCurrency);
  const [period, setPeriod] = useState<Period>("30d");
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let active = true;
    setBusy(true);
    setError(null);
    fetch(`/api/finance?period=${period}`).then(parse<{ items: Transaction[]; summary: Summary | null; currencyCode: string | null }>).then((data) => {
      if (!active) return;
      setItems(data.items);
      setSummary(data.summary);
      setCurrencyCode(data.currencyCode);
    }).catch((caught: unknown) => { if (active) setError(caught instanceof Error ? caught.message : "Financial data could not be loaded."); }).finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, [period, reloadKey]);

  function downloadCsv() {
    const escape = (value: unknown) => `"${String(value ?? "").replaceAll('"', '""')}"`;
    const lines = [["Date", "Type", "Category", "Description", "Amount", "Currency", "Source"].map(escape).join(","), ...items.map((item) => [item.occurredAt, item.type, item.category, item.description, item.amount, item.currencyCode, item.source].map(escape).join(","))];
    const blob = new Blob([lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a"); anchor.href = url; anchor.download = "agencygrid-financial-records.csv"; anchor.click(); URL.revokeObjectURL(url);
  }

  async function remove(item: Transaction) {
    if (!window.confirm(`Remove this ${item.type} record of ${formatMoney(Number(item.amount), item.currencyCode) ?? item.amount}?`)) return;
    try { await parse(await fetch(`/api/finance/${item.id}`, { method: "DELETE" })); setReloadKey((key) => key + 1); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Record could not be removed."); }
  }

  return <section>
    <div className="dashboard-page-heading flex flex-col justify-between gap-5 sm:flex-row sm:items-end"><div><p className="dashboard-eyebrow">FINANCIAL INTELLIGENCE</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Financial records</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Track recorded income and expenses with transparent, currency-aware totals.</p></div><div className="flex flex-wrap gap-2"><button type="button" onClick={downloadCsv} disabled={!items.length} className="button-secondary"><ArrowDownToLine size={15} /> Export CSV</button><button type="button" onClick={() => setDialogOpen(true)} className="button-primary"><Plus size={16} /> Add record</button></div></div>
    <div className="mt-7 flex flex-wrap items-center justify-between gap-3"><p className="text-xs text-slate-400">All totals exclude records marked as estimates.</p><label className="flex items-center gap-2 text-xs text-slate-500">Period<select className="dashboard-filter rounded-lg px-3 py-2 text-xs text-slate-300" value={period} onChange={(event) => setPeriod(event.target.value as Period)}><option value="7d">Last 7 days</option><option value="30d">Last 30 days</option><option value="90d">Last 90 days</option><option value="365d">Last 12 months</option><option value="all">All time</option></select></label></div>
    {error && <div className="dashboard-inline-error mt-4" role="alert">{error}</div>}
    <div className="mt-4 grid gap-3 md:grid-cols-3"><article className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">RECORDED REVENUE</span><ArrowUpRight size={16} className="text-emerald-300" /></div><p className="dashboard-stat-value">{busy ? "—" : summary ? formatMoney(summary.revenue, currencyCode) ?? "—" : "—"}</p><p className="dashboard-card-note">Actual income transactions in this currency</p></article><article className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">RECORDED EXPENSES</span><ArrowDownRight size={16} className="text-amber-300" /></div><p className="dashboard-stat-value">{busy ? "—" : summary ? formatMoney(summary.expenses, currencyCode) ?? "—" : "—"}</p><p className="dashboard-card-note">Actual expense transactions in this currency</p></article><article className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">RECORDED NET</span><CircleDollarSign size={16} className="text-cyan-300" /></div><p className="dashboard-stat-value">{busy ? "—" : summary ? formatMoney(summary.recordedNet, currencyCode) ?? "—" : "—"}</p><p className="dashboard-card-note">Recorded revenue minus recorded expenses—not full net profit</p></article></div>
    {!currencyCode && <div className="dashboard-inline-warning mt-4"><CircleDollarSign size={17} /><p>Set a workspace currency before recording financial transactions. Mixed currencies are not added together.</p></div>}
    <div className="dashboard-table-panel mt-6"><div className="flex items-center justify-between border-b border-white/[.08] px-5 py-4"><div><p className="dashboard-card-label">TRANSACTION LEDGER</p><h2 className="font-display mt-1 text-base font-semibold text-white">Actual records</h2></div><span className="text-xs text-slate-500">{items.length} loaded</span></div>
      {busy && <div className="flex min-h-48 items-center justify-center gap-2 text-sm text-slate-400"><LoaderCircle size={16} className="animate-spin text-cyan-300" /> Loading financial records…</div>}
      {!busy && !error && !items.length && <div className="flex min-h-64 flex-col items-center justify-center px-6 text-center"><span className="grid h-12 w-12 place-items-center rounded-xl border border-white/[.08] bg-white/[.02] text-slate-400"><CircleDollarSign size={21} /></span><h2 className="font-display mt-4 text-lg font-semibold text-white">No financial records yet</h2><p className="mt-2 max-w-md text-sm leading-6 text-slate-400">Add actual revenue or expense records, or connect a source when one is configured. AgencyGrid will not estimate missing amounts.</p>{currencyCode && <button type="button" onClick={() => setDialogOpen(true)} className="button-primary mt-4"><Plus size={15} /> Add a record</button>}</div>}
      {!busy && items.length > 0 && <div className="overflow-x-auto"><table className="w-full min-w-[680px] border-collapse text-left"><thead><tr className="dashboard-table-head"><th>Date</th><th>Type</th><th>Category & note</th><th>Source</th><th className="text-right">Amount</th><th></th></tr></thead><tbody>{items.map((item) => <tr key={item.id} className="dashboard-table-row"><td className="text-xs text-slate-400">{new Date(item.occurredAt).toLocaleDateString()}</td><td><span className={`transaction-type transaction-${item.type}`}>{item.type}</span></td><td><p className="text-sm text-slate-200">{item.category}</p>{item.description && <p className="mt-1 text-xs text-slate-500">{item.description}</p>}</td><td className="text-xs capitalize text-slate-500">{item.source}{item.isEstimate && <span className="ml-2 text-amber-300">Estimate</span>}</td><td className={`text-right text-sm font-medium tabular-nums ${item.type === "revenue" ? "text-emerald-200" : "text-slate-300"}`}>{item.type === "expense" ? "−" : "+"}{formatMoney(Number(item.amount), item.currencyCode) ?? `${item.currencyCode} ${item.amount}`}</td><td className="text-right"><button type="button" onClick={() => remove(item)} className="icon-button icon-button-danger" aria-label={`Remove ${item.category} record`} title="Remove record"><Trash2 size={14} /></button></td></tr>)}</tbody></table></div>}
    </div>
    <p className="mt-4 text-[10px] leading-5 text-slate-600">Recorded net is calculated as revenue transactions minus expense transactions in the selected period. It is not represented as gross or net profit unless all relevant inputs are recorded and reconciled.</p>
    {dialogOpen && <TransactionDialog onClose={() => setDialogOpen(false)} onSaved={() => { setDialogOpen(false); setReloadKey((key) => key + 1); }} />}
  </section>;
}
