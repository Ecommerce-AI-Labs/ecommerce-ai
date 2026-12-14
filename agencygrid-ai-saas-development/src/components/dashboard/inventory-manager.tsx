"use client";

import { useEffect, useMemo, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  Archive,
  ArrowDownToLine,
  ArrowUpRight,
  Boxes,
  History,
  LoaderCircle,
  PackagePlus,
  Pencil,
  Plus,
  Search,
  X,
} from "lucide-react";

type Product = {
  id: string;
  workspaceId: string;
  name: string;
  sku: string | null;
  category: string | null;
  description: string | null;
  unitCost: string | null;
  unitPrice: string | null;
  quantity: number;
  lowStockThreshold: number;
  trackInventory: boolean;
  archivedAt: string | null;
  createdAt: string;
  updatedAt: string;
};

type Movement = {
  id: string;
  type: string;
  quantityDelta: number;
  reason: string | null;
  createdAt: string;
};

function csvEscape(value: unknown) {
  const text = String(value ?? "");
  return `"${text.replaceAll('"', '""')}"`;
}

function money(value: number, currencyCode: string | null) {
  if (!currencyCode) return null;
  try {
    return new Intl.NumberFormat(undefined, { style: "currency", currency: currencyCode, maximumFractionDigits: 0 }).format(value);
  } catch {
    return null;
  }
}

async function readResponse<T>(response: Response): Promise<T> {
  const payload = await response.json().catch(() => ({})) as T & { error?: string };
  if (!response.ok) throw new Error(payload.error ?? "The request could not be completed.");
  return payload;
}

function ProductDialog({
  product,
  onClose,
  onSaved,
}: {
  product: Product | null;
  onClose: () => void;
  onSaved: () => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    const form = new FormData(event.currentTarget);
    const values = {
      name: String(form.get("name") ?? "").trim(),
      sku: String(form.get("sku") ?? "").trim() || null,
      category: String(form.get("category") ?? "").trim() || null,
      description: String(form.get("description") ?? "").trim() || null,
      unitCost: String(form.get("unitCost") ?? "").trim() || null,
      unitPrice: String(form.get("unitPrice") ?? "").trim() || null,
      lowStockThreshold: Number(form.get("lowStockThreshold")),
      trackInventory: form.get("trackInventory") === "on",
      ...(product ? {} : { quantity: Number(form.get("quantity")) }),
    };

    try {
      const endpoint = product ? `/api/products/${product.id}` : "/api/products";
      const response = await fetch(endpoint, {
        method: product ? "PATCH" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
      });
      await readResponse(response);
      onSaved();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Product could not be saved.");
      setBusy(false);
    }
  }

  return (
    <div className="dashboard-modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="dashboard-modal w-full max-w-[620px]" role="dialog" aria-modal="true" aria-labelledby="product-dialog-title">
        <div className="flex items-start justify-between gap-4 border-b border-white/10 px-6 py-5 sm:px-7">
          <div><p className="text-[10px] font-semibold tracking-[.2em] text-cyan-300">CATALOGUE</p><h2 id="product-dialog-title" className="font-display mt-2 text-xl font-semibold text-white">{product ? "Edit product" : "Add product"}</h2></div>
          <button type="button" onClick={onClose} className="icon-button" aria-label="Close product dialog"><X size={18} /></button>
        </div>
        <form onSubmit={save} className="max-h-[75vh] space-y-4 overflow-y-auto px-6 py-5 sm:px-7">
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="dashboard-field sm:col-span-2"><span>Product name</span><input name="name" required maxLength={160} defaultValue={product?.name ?? ""} placeholder="Everyday carry bag" autoFocus /></label>
            <label className="dashboard-field"><span>SKU <small>optional</small></span><input name="sku" maxLength={100} defaultValue={product?.sku ?? ""} placeholder="AG-001" /></label>
            <label className="dashboard-field"><span>Category <small>optional</small></span><input name="category" maxLength={100} defaultValue={product?.category ?? ""} placeholder="Accessories" /></label>
            <label className="dashboard-field"><span>Unit cost <small>needed for valuation</small></span><input name="unitCost" type="number" min="0" step="0.01" defaultValue={product?.unitCost ?? ""} placeholder="0.00" /></label>
            <label className="dashboard-field"><span>Unit price <small>optional</small></span><input name="unitPrice" type="number" min="0" step="0.01" defaultValue={product?.unitPrice ?? ""} placeholder="0.00" /></label>
            {!product && <label className="dashboard-field"><span>Opening stock</span><input name="quantity" type="number" min="0" step="1" defaultValue="0" required /></label>}
            <label className="dashboard-field"><span>Low-stock alert at</span><input name="lowStockThreshold" type="number" min="0" step="1" defaultValue={product?.lowStockThreshold ?? 5} required /></label>
            <label className="flex items-center gap-2.5 self-end pb-3 text-sm text-slate-300"><input name="trackInventory" type="checkbox" defaultChecked={product?.trackInventory ?? true} className="accent-cyan-300" />Track stock quantity</label>
            <label className="dashboard-field sm:col-span-2"><span>Description <small>optional</small></span><textarea name="description" rows={3} maxLength={2000} defaultValue={product?.description ?? ""} placeholder="Notes for your team" /></label>
          </div>
          {error && <p className="dashboard-inline-error" role="alert">{error}</p>}
          <div className="flex justify-end gap-3 border-t border-white/10 pt-4">
            <button type="button" className="button-secondary" onClick={onClose}>Cancel</button>
            <button type="submit" className="button-primary" disabled={busy}>{busy ? <><LoaderCircle size={15} className="animate-spin" /> Saving…</> : product ? "Save changes" : "Add product"}</button>
          </div>
        </form>
      </section>
    </div>
  );
}

function StockDialog({ product, onClose, onSaved }: { product: Product; onClose: () => void; onSaved: () => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function adjust(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    const form = new FormData(event.currentTarget);
    try {
      const response = await fetch(`/api/products/${product.id}/movements`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ quantityDelta: Number(form.get("quantityDelta")), reason: String(form.get("reason") ?? "").trim() }),
      });
      await readResponse(response);
      onSaved();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Adjustment could not be saved.");
      setBusy(false);
    }
  }

  return (
    <div className="dashboard-modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="dashboard-modal w-full max-w-[460px]" role="dialog" aria-modal="true" aria-labelledby="stock-dialog-title">
        <div className="flex items-start justify-between gap-4 border-b border-white/10 px-6 py-5"><div><p className="text-[10px] font-semibold tracking-[.2em] text-cyan-300">STOCK MOVEMENT</p><h2 id="stock-dialog-title" className="font-display mt-2 text-xl font-semibold text-white">Adjust quantity</h2></div><button type="button" onClick={onClose} className="icon-button" aria-label="Close stock adjustment"><X size={18} /></button></div>
        <form onSubmit={adjust} className="space-y-4 px-6 py-5">
          <div className="rounded-xl border border-white/10 bg-white/[.025] p-4"><p className="text-sm font-medium text-white">{product.name}</p><p className="mt-1 text-xs text-slate-400">Current stock: <span className="font-semibold text-slate-200">{product.quantity}</span></p></div>
          <label className="dashboard-field"><span>Quantity change</span><input name="quantityDelta" type="number" step="1" required placeholder="e.g. 12 or -3" /><small>Use a positive number to receive stock, or negative to remove it.</small></label>
          <label className="dashboard-field"><span>Reason</span><input name="reason" required minLength={2} maxLength={240} placeholder="Restock, damaged, cycle count…" /></label>
          {error && <p className="dashboard-inline-error" role="alert">{error}</p>}
          <div className="flex justify-end gap-3 border-t border-white/10 pt-4"><button type="button" className="button-secondary" onClick={onClose}>Cancel</button><button type="submit" className="button-primary" disabled={busy}>{busy ? <><LoaderCircle size={15} className="animate-spin" /> Saving…</> : "Record movement"}</button></div>
        </form>
      </section>
    </div>
  );
}

function HistoryDialog({ product, onClose }: { product: Product; onClose: () => void }) {
  const [movements, setMovements] = useState<Movement[]>([]);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetch(`/api/products/${product.id}/movements`).then(readResponse<{ movements: Movement[] }>).then((data) => {
      if (active) setMovements(data.movements);
    }).catch((caught: unknown) => {
      if (active) setError(caught instanceof Error ? caught.message : "History could not be loaded.");
    }).finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, [product.id]);

  return (
    <div className="dashboard-modal-backdrop" onMouseDown={(event) => event.target === event.currentTarget && onClose()}>
      <section className="dashboard-modal w-full max-w-[540px]" role="dialog" aria-modal="true" aria-labelledby="history-title">
        <div className="flex items-start justify-between gap-4 border-b border-white/10 px-6 py-5"><div><p className="text-[10px] font-semibold tracking-[.2em] text-cyan-300">INVENTORY AUDIT TRAIL</p><h2 id="history-title" className="font-display mt-2 text-xl font-semibold text-white">{product.name}</h2></div><button type="button" onClick={onClose} className="icon-button" aria-label="Close history"><X size={18} /></button></div>
        <div className="max-h-[60vh] overflow-y-auto px-6 py-4">
          {busy && <p className="flex items-center gap-2 py-6 text-sm text-slate-400"><LoaderCircle size={16} className="animate-spin" /> Loading movements…</p>}
          {error && <p className="dashboard-inline-error" role="alert">{error}</p>}
          {!busy && !error && movements.length === 0 && <p className="py-7 text-center text-sm text-slate-400">No stock movements have been recorded for this item.</p>}
          {!busy && movements.length > 0 && <ol className="divide-y divide-white/[.07]">{movements.map((movement) => <li key={movement.id} className="flex items-center justify-between gap-4 py-3"><div><p className="text-sm text-slate-200">{movement.reason || movement.type}</p><time className="mt-1 block text-xs text-slate-500" dateTime={movement.createdAt}>{new Date(movement.createdAt).toLocaleString()}</time></div><span className={`text-sm font-semibold tabular-nums ${movement.quantityDelta > 0 ? "text-emerald-300" : "text-amber-300"}`}>{movement.quantityDelta > 0 ? "+" : ""}{movement.quantityDelta}</span></li>)}</ol>}
        </div>
      </section>
    </div>
  );
}

export function InventoryManager({ currencyCode, title = "Inventory" }: { currencyCode: string | null; title?: string }) {
  const [items, setItems] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [stockFilter, setStockFilter] = useState("all");
  const [reloadKey, setReloadKey] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [dialog, setDialog] = useState<{ kind: "product"; product: Product | null } | { kind: "stock"; product: Product } | { kind: "history"; product: Product } | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    const timer = window.setTimeout(() => {
      const params = new URLSearchParams();
      if (search.trim()) params.set("q", search.trim());
      if (stockFilter !== "all") params.set("stock", stockFilter);
      fetch(`/api/products${params.size ? `?${params}` : ""}`)
        .then(readResponse<{ items: Product[] }>)
        .then((data) => { if (active) setItems(data.items); })
        .catch((caught: unknown) => { if (active) setError(caught instanceof Error ? caught.message : "Inventory could not be loaded."); })
        .finally(() => { if (active) setLoading(false); });
    }, search ? 180 : 0);
    return () => { active = false; window.clearTimeout(timer); };
  }, [search, stockFilter, reloadKey]);

  const alertCounts = useMemo(() => ({
    low: items.filter((product) => product.quantity > 0 && product.quantity <= product.lowStockThreshold).length,
    out: items.filter((product) => product.quantity === 0).length,
  }), [items]);
  const valuation = useMemo(() => {
    if (!currencyCode || items.length === 0 || items.length >= 250 || items.some((product) => product.unitCost === null)) return null;
    return items.reduce((sum, product) => sum + product.quantity * Number(product.unitCost), 0);
  }, [items, currencyCode]);

  function saved() {
    setDialog(null);
    setReloadKey((key) => key + 1);
  }

  async function archive(product: Product) {
    if (!window.confirm(`Archive “${product.name}”? Its movement history will be retained.`)) return;
    try {
      const response = await fetch(`/api/products/${product.id}`, { method: "DELETE" });
      await readResponse(response);
      setReloadKey((key) => key + 1);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Product could not be archived.");
    }
  }

  function downloadCsv() {
    const header = ["Name", "SKU", "Category", "Quantity", "Low stock threshold", "Unit cost", "Unit price"];
    const rows = items.map((product) => [product.name, product.sku, product.category, product.quantity, product.lowStockThreshold, product.unitCost, product.unitPrice].map(csvEscape).join(","));
    const blob = new Blob([[header.map(csvEscape).join(","), ...rows].join("\r\n")], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "agencygrid-inventory.csv";
    anchor.click();
    URL.revokeObjectURL(url);
  }

  return (
    <section>
      <div className="dashboard-page-heading flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <div><p className="dashboard-eyebrow">CATALOGUE & STOCK</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">{title}</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Products, stock levels, and the movement history behind every adjustment.</p></div>
        <div className="flex flex-wrap gap-2"><button type="button" onClick={downloadCsv} disabled={items.length === 0} className="button-secondary"><ArrowDownToLine size={15} /> Export CSV</button><button type="button" onClick={() => setDialog({ kind: "product", product: null })} className="button-primary"><Plus size={16} /> Add product</button></div>
      </div>

      <div className="mt-8 grid gap-3 sm:grid-cols-3">
        <div className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">{search || stockFilter !== "all" ? "Matching products" : "Loaded products"}</span><Boxes size={17} className="text-cyan-300" /></div><p className="dashboard-stat-value">{loading ? "—" : items.length}{items.length === 250 && <span className="ml-2 text-xs font-normal text-slate-500">250 shown</span>}</p><p className="dashboard-card-note">Real catalogue records in this view</p></div>
        <div className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">Low-stock alerts</span><AlertTriangle size={17} className="text-amber-300" /></div><p className="dashboard-stat-value">{loading ? "—" : alertCounts.low + alertCounts.out}</p><p className="dashboard-card-note">{alertCounts.out} out of stock · {alertCounts.low} below threshold</p></div>
        <div className="dashboard-stat-card"><div className="flex items-center justify-between"><span className="dashboard-card-label">Stock valuation</span><ArrowUpRight size={17} className="text-slate-500" /></div><p className="dashboard-stat-value">{valuation === null ? "—" : money(valuation, currencyCode) ?? "—"}</p><p className="dashboard-card-note">{valuation === null ? "Set currency and unit costs to calculate" : "Based on visible, costed products"}</p></div>
      </div>

      <div className="dashboard-table-panel mt-6">
        <div className="flex flex-col gap-3 border-b border-white/[.08] p-4 sm:flex-row sm:items-center sm:justify-between sm:p-5">
          <div className="relative w-full sm:max-w-[380px]"><Search size={16} className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search name, SKU or category…" aria-label="Search products" className="dashboard-search w-full rounded-xl py-2.5 pl-10 pr-4 text-sm text-slate-200 outline-none placeholder:text-slate-500" /></div>
          <label className="relative flex items-center gap-2 text-xs text-slate-400"><span className="hidden sm:inline">Stock status</span><select value={stockFilter} onChange={(event) => setStockFilter(event.target.value)} aria-label="Filter by stock status" className="dashboard-filter rounded-lg py-2 pl-3 pr-8 text-sm text-slate-200 outline-none"><option value="all">All stock</option><option value="low">Low stock</option><option value="out">Out of stock</option><option value="healthy">Healthy stock</option></select></label>
        </div>

        {error && <div className="m-4 dashboard-inline-error" role="alert">{error}</div>}
        {loading && <div className="flex min-h-64 items-center justify-center gap-3 text-sm text-slate-400"><LoaderCircle size={17} className="animate-spin text-cyan-300" /> Loading actual inventory…</div>}
        {!loading && !error && items.length === 0 && (
          <div className="flex min-h-[320px] flex-col items-center justify-center px-6 py-12 text-center">
            <span className="grid h-14 w-14 place-items-center rounded-2xl border border-cyan-300/15 bg-cyan-300/[.06] text-cyan-200"><PackagePlus size={23} /></span>
            <h2 className="font-display mt-5 text-xl font-semibold text-white">{search || stockFilter !== "all" ? "No matching products" : "Your catalogue starts here"}</h2>
            <p className="mt-2 max-w-md text-sm leading-6 text-slate-400">{search || stockFilter !== "all" ? "Try a different search or stock filter." : "No product records are connected yet. Add a product or connect a commerce platform to bring real catalogue data into this workspace."}</p>
            {!search && stockFilter === "all" && <button type="button" onClick={() => setDialog({ kind: "product", product: null })} className="button-primary mt-5"><Plus size={15} /> Add your first product</button>}
          </div>
        )}
        {!loading && !error && items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[780px] border-collapse text-left">
              <thead><tr className="dashboard-table-head"><th>Product</th><th>SKU / category</th><th>Unit cost</th><th>Unit price</th><th>Stock</th><th className="text-right">Actions</th></tr></thead>
              <tbody>{items.map((product) => {
                const stockState = product.quantity === 0 ? "out" : product.quantity <= product.lowStockThreshold ? "low" : "healthy";
                return <tr key={product.id} className="dashboard-table-row"><td><div className="flex items-center gap-3"><span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl border border-white/[.07] bg-white/[.03] text-slate-300"><PackagePlus size={15} /></span><div><p className="text-sm font-medium text-slate-100">{product.name}</p><p className="mt-1 max-w-[220px] truncate text-xs text-slate-500">{product.description || "No description"}</p></div></div></td><td><p className="text-xs text-slate-300">{product.sku || "—"}</p><p className="mt-1 text-xs text-slate-500">{product.category || "Uncategorized"}</p></td><td className="text-sm text-slate-300">{product.unitCost === null ? "—" : money(Number(product.unitCost), currencyCode) ?? product.unitCost}</td><td className="text-sm text-slate-300">{product.unitPrice === null ? "—" : money(Number(product.unitPrice), currencyCode) ?? product.unitPrice}</td><td><span className={`stock-pill stock-${stockState}`}><span className="stock-dot" />{stockState === "out" ? "Out of stock" : stockState === "low" ? `${product.quantity} · Low` : `${product.quantity} · In stock`}</span><p className="mt-1.5 pl-1 text-[10px] text-slate-500">Alert at {product.lowStockThreshold}</p></td><td><div className="flex justify-end gap-1"><button type="button" onClick={() => setDialog({ kind: "history", product })} className="icon-button" aria-label={`View ${product.name} stock history`} title="Stock history"><History size={15} /></button><button type="button" onClick={() => setDialog({ kind: "stock", product })} className="icon-button" aria-label={`Adjust ${product.name} stock`} title="Adjust stock"><ArrowUpRight size={15} /></button><button type="button" onClick={() => setDialog({ kind: "product", product })} className="icon-button" aria-label={`Edit ${product.name}`} title="Edit"><Pencil size={15} /></button><button type="button" onClick={() => archive(product)} className="icon-button icon-button-danger" aria-label={`Archive ${product.name}`} title="Archive"><Archive size={15} /></button></div></td></tr>;
              })}</tbody>
            </table>
            <div className="flex items-center justify-between border-t border-white/[.08] px-5 py-3 text-[11px] text-slate-500"><span>Showing {items.length} actual catalogue record{items.length === 1 ? "" : "s"}{items.length === 250 ? " · refine search for more" : ""}</span><span className="inline-flex items-center gap-1.5"><span className="h-1.5 w-1.5 rounded-full bg-emerald-300" /> Workspace scoped</span></div>
          </div>
        )}
      </div>
      <p className="mt-4 flex items-center gap-2 text-[11px] leading-5 text-slate-500"><History size={13} /> Opening stock and every adjustment are recorded in movement history. Archiving a product preserves its audit trail.</p>

      {dialog?.kind === "product" && <ProductDialog product={dialog.product} onClose={() => setDialog(null)} onSaved={saved} />}
      {dialog?.kind === "stock" && <StockDialog product={dialog.product} onClose={() => setDialog(null)} onSaved={saved} />}
      {dialog?.kind === "history" && <HistoryDialog product={dialog.product} onClose={() => setDialog(null)} />}
    </section>
  );
}
