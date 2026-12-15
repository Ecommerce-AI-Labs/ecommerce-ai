"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { Download, Eye, FileBarChart2, RefreshCw, Search, X, ChevronLeft, ChevronRight, Clock3, CheckCircle2, AlertCircle, LoaderCircle } from "lucide-react";

type Business = { id: number; name: string; currency?: string };
type Report = { id: number; business_id: number; status: string; title: string; report_type: string; created_at: string; completed_at: string | null };
type ReportDetail = Report & { result: unknown; parameters?: Record<string, unknown> };
const PAGE_SIZE = 10;
const reportLabels: Record<string, string> = { business_summary: "Business summary", sales_performance: "Sales performance", inventory_snapshot: "Inventory snapshot", customer_insights: "Customer insights", sales_summary: "Sales summary" };

async function api(path: string) {
  const response = await fetch(`/api/agency/${path}`, { cache: "no-store" });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.error || `Request failed (${response.status})`);
  return data;
}

export default function ReportHistoryPage() {
  const [businesses, setBusinesses] = useState<Business[]>([]);
  const [businessId, setBusinessId] = useState("");
  const [reports, setReports] = useState<Report[]>([]);
  const [total, setTotal] = useState(0);
  const [offset, setOffset] = useState(0);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState<ReportDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");

  const loadBusinesses = useCallback(async () => {
    try {
      const data = await api("businesses");
      setBusinesses(data.businesses || []);
      if (data.businesses?.length) setBusinessId(String(data.businesses[0].id));
    } catch (e) { setError(e instanceof Error ? e.message : "Could not load businesses"); }
    finally { setLoading(false); }
  }, []);

  const loadReports = useCallback(async (id: string, pageOffset: number) => {
    if (!id) return;
    setLoading(true); setError("");
    try {
      const data = await api(`reports?business_id=${encodeURIComponent(id)}&limit=${PAGE_SIZE}&offset=${pageOffset}`);
      setReports(data.reports || []); setTotal(data.total || 0);
    } catch (e) { setError(e instanceof Error ? e.message : "Could not load report history"); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { void loadBusinesses(); }, [loadBusinesses]);
  useEffect(() => { void loadReports(businessId, offset); }, [businessId, offset, loadReports]);

  const visibleReports = useMemo(() => reports.filter(r => (filter === "all" || r.status === filter) && `${r.title} ${r.report_type}`.toLowerCase().includes(search.toLowerCase())), [reports, filter, search]);

  async function openReport(report: Report) {
    setSelected(null); setDetailLoading(true); setError("");
    try { setSelected(await api(`reports/${report.id}`)); }
    catch (e) { setError(e instanceof Error ? e.message : "Could not open report"); }
    finally { setDetailLoading(false); }
  }

  function downloadReport(report: ReportDetail) {
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url; anchor.download = `agencygrid-report-${report.id}.json`;
    document.body.appendChild(anchor); anchor.click(); anchor.remove(); URL.revokeObjectURL(url);
  }

  const statusIcon = (status: string) => status === "completed" ? <CheckCircle2 size={15} className="text-emerald-600"/> : status === "failed" ? <AlertCircle size={15} className="text-red-600"/> : <LoaderCircle size={15} className="animate-spin text-amber-600"/>;
  const prettyDate = (value: string | null) => value ? new Date(value).toLocaleString() : "—";

  return <div className="mx-auto max-w-6xl space-y-7">
    <header className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-xs font-semibold uppercase tracking-[.18em] text-muted">Reporting · Archive</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Report history</h1><p className="mt-2 max-w-2xl text-sm text-muted">Review generated reports, inspect their results and export report data.</p></div><button onClick={() => void loadReports(businessId, offset)} disabled={!businessId || loading} className="flex items-center gap-2 rounded-xl border border-line px-4 py-2.5 text-sm disabled:opacity-50"><RefreshCw size={15}/>Refresh</button></header>
    {error && <div role="alert" className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
    <section className="flex flex-wrap items-center gap-3 rounded-2xl border border-line bg-white p-4"><label className="min-w-[220px] flex-1 space-y-1 text-xs font-medium">Business<select value={businessId} onChange={e => { setBusinessId(e.target.value); setOffset(0); }} className="w-full rounded-xl border border-line bg-white p-3 text-sm">{businesses.map(b => <option key={b.id} value={b.id}>{b.name}</option>)}</select></label><label className="min-w-[200px] flex-1 space-y-1 text-xs font-medium">Search reports<span className="flex items-center gap-2 rounded-xl border border-line px-3"><Search size={15} className="text-muted"/><input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search by title or type…" className="w-full py-3 text-sm outline-none"/></span></label><label className="min-w-[140px] space-y-1 text-xs font-medium">Status<select value={filter} onChange={e => setFilter(e.target.value)} className="w-full rounded-xl border border-line bg-white p-3 text-sm"><option value="all">All statuses</option><option value="completed">Completed</option><option value="pending">Pending</option><option value="failed">Failed</option></select></label></section>
    <section className="overflow-hidden rounded-2xl border border-line bg-white"><div className="flex items-center justify-between border-b border-line px-5 py-4"><div><h2 className="font-semibold">Generated reports</h2><p className="mt-1 text-xs text-muted">{total} report{total === 1 ? "" : "s"} in this business</p></div><span className="rounded-lg bg-soft px-3 py-1.5 text-xs font-medium">Page {Math.floor(offset / PAGE_SIZE) + 1}</span></div>
      {loading ? <div className="p-12 text-center text-sm text-muted">Loading report history…</div> : visibleReports.length === 0 ? <div className="p-12 text-center"><FileBarChart2 size={30} className="mx-auto text-muted"/><p className="mt-3 font-semibold">No reports found</p><p className="mt-1 text-sm text-muted">Generated reports for this business will appear here.</p></div> : <div className="divide-y divide-line">{visibleReports.map(report => <article key={report.id} className="flex flex-wrap items-center gap-4 px-5 py-4"><span className="grid h-10 w-10 place-items-center rounded-xl bg-soft"><FileBarChart2 size={18}/></span><div className="min-w-[180px] flex-1"><div className="flex flex-wrap items-center gap-2"><h3 className="text-sm font-semibold">{report.title}</h3><span className="inline-flex items-center gap-1.5 rounded-full bg-soft px-2 py-1 text-[10px] font-medium">{statusIcon(report.status)}{report.status}</span></div><p className="mt-1 text-xs text-muted">{reportLabels[report.report_type] || report.report_type} · Created {prettyDate(report.created_at)}</p><p className="mt-1 text-[11px] text-muted">Completed {prettyDate(report.completed_at)}</p></div><button onClick={() => void openReport(report)} className="flex items-center gap-2 rounded-xl border border-line px-3 py-2 text-xs font-semibold hover:bg-soft"><Eye size={14}/>View report</button></article>)}</div>}
      <footer className="flex items-center justify-between border-t border-line px-5 py-3"><span className="text-xs text-muted">Showing {total ? offset + 1 : 0}–{Math.min(offset + PAGE_SIZE, total)} of {total}</span><div className="flex gap-2"><button aria-label="Previous page" disabled={offset === 0 || loading} onClick={() => setOffset(v => Math.max(0, v - PAGE_SIZE))} className="rounded-lg border border-line p-2 disabled:opacity-40"><ChevronLeft size={16}/></button><button aria-label="Next page" disabled={offset + PAGE_SIZE >= total || loading} onClick={() => setOffset(v => v + PAGE_SIZE)} className="rounded-lg border border-line p-2 disabled:opacity-40"><ChevronRight size={16}/></button></div></footer>
    </section>
    {(detailLoading || selected) && <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4" role="dialog" aria-modal="true" aria-label="Report details"><div className="max-h-[85vh] w-full max-w-3xl overflow-hidden rounded-2xl bg-white shadow-2xl"><div className="flex items-center justify-between border-b border-line p-5"><div><p className="text-xs uppercase tracking-wider text-muted">Report #{selected?.id ?? ""}</p><h2 className="mt-1 text-lg font-semibold">{selected?.title || "Loading report…"}</h2></div><button onClick={() => setSelected(null)} aria-label="Close report" className="rounded-lg p-2 hover:bg-soft"><X size={18}/></button></div>{detailLoading ? <div className="p-12 text-center text-sm text-muted">Loading report contents…</div> : selected && <div className="max-h-[calc(85vh-85px)] space-y-4 overflow-y-auto p-5"><div className="grid gap-3 sm:grid-cols-3"><div className="rounded-xl bg-soft p-3"><p className="text-[10px] text-muted">Status</p><p className="mt-1 text-sm font-semibold">{selected.status}</p></div><div className="rounded-xl bg-soft p-3"><p className="text-[10px] text-muted">Report type</p><p className="mt-1 text-sm font-semibold">{reportLabels[selected.report_type] || selected.report_type}</p></div><div className="rounded-xl bg-soft p-3"><p className="text-[10px] text-muted">Created</p><p className="mt-1 text-sm font-semibold">{prettyDate(selected.created_at)}</p></div></div><div><h3 className="mb-2 text-sm font-semibold">Report output</h3><pre className="max-h-[45vh] overflow-auto rounded-xl bg-[#111827] p-4 text-xs leading-relaxed text-slate-100">{JSON.stringify(selected.result ?? { message: "This report does not have a result payload yet." }, null, 2)}</pre></div>{selected.result && <button onClick={() => downloadReport(selected)} className="flex items-center gap-2 rounded-xl bg-ink px-4 py-2.5 text-sm font-semibold text-white"><Download size={15}/>Download report JSON</button>}</div>}</div></div>}
  </div>;
}
