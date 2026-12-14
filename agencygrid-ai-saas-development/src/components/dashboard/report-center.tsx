"use client";

import { useState } from "react";
import { ArrowDownToLine, FileChartColumnIncreasing, FileSpreadsheet, LoaderCircle, Printer } from "lucide-react";

type Product = { name: string; sku: string | null; category: string | null; quantity: number; lowStockThreshold: number; unitCost: string | null; unitPrice: string | null };
type Transaction = { occurredAt: string; type: string; category: string; description: string | null; amount: string; currencyCode: string; source: string; isEstimate: boolean };

function escapeCsv(value: unknown) { return `"${String(value ?? "").replaceAll('"', '""')}"`; }

export function ReportCenter() {
  const [busy, setBusy] = useState<"finance" | "inventory" | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function download(type: "finance" | "inventory") {
    setBusy(type); setError(null);
    try {
      const response = await fetch(type === "finance" ? "/api/finance?period=all" : "/api/products");
      const data = await response.json().catch(() => ({})) as { items?: Transaction[] | Product[]; error?: string };
      if (!response.ok) throw new Error(data.error ?? "Report records could not be loaded.");
      const items = data.items ?? [];
      let lines: string[];
      if (type === "finance") {
        const rows = items as Transaction[];
        lines = [["Date", "Type", "Category", "Description", "Amount", "Currency", "Source", "Estimate"].map(escapeCsv).join(","), ...rows.map((item) => [item.occurredAt, item.type, item.category, item.description, item.amount, item.currencyCode, item.source, item.isEstimate].map(escapeCsv).join(","))];
      } else {
        const rows = items as Product[];
        lines = [["Name", "SKU", "Category", "Quantity", "Low stock threshold", "Unit cost", "Unit price"].map(escapeCsv).join(","), ...rows.map((item) => [item.name, item.sku, item.category, item.quantity, item.lowStockThreshold, item.unitCost, item.unitPrice].map(escapeCsv).join(","))];
      }
      const blob = new Blob([lines.join("\r\n")], { type: "text/csv;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a"); anchor.href = url; anchor.download = `agencygrid-${type}-report.csv`; anchor.click(); URL.revokeObjectURL(url);
      if (items.length === 0) setError("Export completed with headers only because no matching records exist.");
    } catch (caught) { setError(caught instanceof Error ? caught.message : "The report could not be generated."); }
    finally { setBusy(null); }
  }

  return <section>
    <div className="dashboard-page-heading"><p className="dashboard-eyebrow">REPORTING</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Reports</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Export actual workspace records as CSV, or print a report view to PDF.</p></div>
    <div className="mt-7 grid gap-4 xl:grid-cols-3">
      <article className="dashboard-panel flex min-h-56 flex-col p-5"><span className="grid h-10 w-10 place-items-center rounded-xl border border-cyan-300/15 bg-cyan-300/[.06] text-cyan-200"><FileSpreadsheet size={18}/></span><h2 className="font-display mt-4 text-lg font-semibold text-white">Financial records</h2><p className="mt-2 flex-1 text-xs leading-5 text-slate-400">Actual income and expense transactions stored in this workspace. Currency filters are respected by the API.</p><button type="button" onClick={() => download("finance")} disabled={busy !== null} className="button-secondary mt-5 w-full justify-center">{busy === "finance" ? <><LoaderCircle size={14} className="animate-spin"/> Preparing…</> : <><ArrowDownToLine size={14}/> Download CSV</>}</button></article>
      <article className="dashboard-panel flex min-h-56 flex-col p-5"><span className="grid h-10 w-10 place-items-center rounded-xl border border-emerald-300/15 bg-emerald-300/[.06] text-emerald-200"><FileChartColumnIncreasing size={18}/></span><h2 className="font-display mt-4 text-lg font-semibold text-white">Inventory snapshot</h2><p className="mt-2 flex-1 text-xs leading-5 text-slate-400">Current product, stock threshold, and cost records. Products without costs remain clearly blank.</p><button type="button" onClick={() => download("inventory")} disabled={busy !== null} className="button-secondary mt-5 w-full justify-center">{busy === "inventory" ? <><LoaderCircle size={14} className="animate-spin"/> Preparing…</> : <><ArrowDownToLine size={14}/> Download CSV</>}</button></article>
      <article className="dashboard-panel flex min-h-56 flex-col p-5"><span className="grid h-10 w-10 place-items-center rounded-xl border border-violet-300/15 bg-violet-300/[.06] text-violet-200"><Printer size={18}/></span><h2 className="font-display mt-4 text-lg font-semibold text-white">Print to PDF</h2><p className="mt-2 flex-1 text-xs leading-5 text-slate-400">Use your browser’s print dialog to save the current report view as a PDF. No external PDF service is configured.</p><button type="button" onClick={() => window.print()} className="button-secondary mt-5 w-full justify-center"><Printer size={14}/> Print current view</button></article>
    </div>
    {error && <p className="dashboard-inline-warning mt-4" role="status">{error}</p>}
    <div className="dashboard-panel mt-5 flex items-start gap-3 p-4"><span className="mt-0.5 text-cyan-200"><FileChartColumnIncreasing size={17}/></span><p className="text-[10px] leading-5 text-slate-400">Exports contain records the current authenticated workspace can access. They are generated at request time and are not saved as a separate report object. Client/agency comparisons and scheduled PDF delivery are not enabled in this build.</p></div>
  </section>;
}
