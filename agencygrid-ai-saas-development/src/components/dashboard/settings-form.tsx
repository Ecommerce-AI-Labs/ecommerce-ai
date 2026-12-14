"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import { ArrowRight, CreditCard, LoaderCircle, LockKeyhole, Save, ShieldCheck } from "lucide-react";

type Settings = { profile: { fullName: string; email: string; countryCode: string | null } | null; workspace: { id: string; name: string; type: string; countryCode: string | null; currencyCode: string | null } | null; subscription: { planId: string | null; status: string; currentPeriodEnd: string | null } | null; connections: { provider: string; status: string; connectedAt: string | null; lastSyncAt: string | null }[]; role: string };

export function SettingsForm() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [busy, setBusy] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    fetch("/api/settings").then(async (response) => { const data = await response.json() as Settings & { error?: string }; if (!response.ok) throw new Error(data.error ?? "Settings could not be loaded."); return data; })
      .then((data) => { if (active) setSettings(data); }).catch((caught: unknown) => { if (active) setError(caught instanceof Error ? caught.message : "Settings could not be loaded."); }).finally(() => { if (active) setBusy(false); });
    return () => { active = false; };
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true); setError(null); setNotice(null);
    const values = Object.fromEntries(new FormData(event.currentTarget).entries());
    try {
      const response = await fetch("/api/settings", { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(values) });
      const data = await response.json().catch(() => ({})) as { error?: string };
      if (!response.ok) throw new Error(data.error ?? "Settings could not be saved.");
      setNotice("Workspace settings saved.");
    } catch (caught) { setError(caught instanceof Error ? caught.message : "Settings could not be saved."); }
    finally { setSaving(false); }
  }

  return <section>
    <div className="dashboard-page-heading"><p className="dashboard-eyebrow">WORKSPACE PREFERENCES</p><h1 className="font-display mt-2 text-3xl font-semibold tracking-tight text-white sm:text-[34px]">Settings</h1><p className="mt-2 max-w-xl text-sm leading-6 text-slate-400">Manage your profile and workspace details. Credentials and service tokens are never shown here.</p></div>
    {busy && <div className="dashboard-panel mt-6 flex min-h-40 items-center justify-center gap-2 text-xs text-slate-400"><LoaderCircle size={15} className="animate-spin"/>Loading settings…</div>}
    {error && !settings && <div className="dashboard-inline-error mt-6" role="alert">{error}</div>}
    {settings && <div className="mt-7 grid gap-4 xl:grid-cols-[1.2fr_.8fr]">
      <form onSubmit={submit} className="dashboard-panel p-5 sm:p-6"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-cyan-300/[.07] text-cyan-200"><ShieldCheck size={17}/></span><div><p className="dashboard-card-label">PROFILE & BUSINESS</p><h2 className="font-display mt-1 text-base font-semibold text-white">Workspace identity</h2></div></div>
        <div className="mt-5 grid gap-4 sm:grid-cols-2"><label className="dashboard-field"><span>Full name</span><input name="fullName" required minLength={2} maxLength={120} defaultValue={settings.profile?.fullName ?? ""}/></label><label className="dashboard-field"><span>Account email</span><input value={settings.profile?.email ?? ""} readOnly disabled/><small>Managed through your authentication provider.</small></label><label className="dashboard-field sm:col-span-2"><span>Business or agency name</span><input name="workspaceName" required minLength={2} maxLength={120} defaultValue={settings.workspace?.name ?? ""}/></label><label className="dashboard-field"><span>Country code</span><input name="countryCode" maxLength={2} placeholder="US" defaultValue={settings.workspace?.countryCode ?? ""}/></label><label className="dashboard-field"><span>Workspace currency</span><input name="currencyCode" maxLength={3} placeholder="USD" defaultValue={settings.workspace?.currencyCode ?? ""}/><small>Financial totals are not combined across different currencies.</small></label></div>
        {error && <p className="dashboard-inline-error mt-4" role="alert">{error}</p>}{notice && <p className="auth-message-success mt-4 rounded-lg border px-3 py-2 text-xs" role="status">{notice}</p>}
        <div className="mt-5 flex justify-end border-t border-white/[.08] pt-4"><button type="submit" disabled={saving || busy} className="button-primary">{saving ? <><LoaderCircle size={14} className="animate-spin"/> Saving…</> : <><Save size={14}/> Save settings</>}</button></div>
      </form>
      <div className="space-y-4">
        <section className="dashboard-panel p-5"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-violet-300/[.07] text-violet-200"><CreditCard size={17}/></span><div><p className="dashboard-card-label">SUBSCRIPTION</p><h2 className="font-display mt-1 text-base font-semibold text-white">Billing status</h2></div></div><div className="mt-5 flex items-center justify-between gap-4 rounded-lg border border-white/[.08] bg-white/[.018] px-3 py-3"><div><p className="text-xs text-slate-200">{settings.subscription?.planId ?? "No active plan"}</p><p className="mt-1 text-[10px] capitalize text-slate-500">{settings.subscription?.status ?? "Billing not configured"}</p></div><span className="rounded-md border border-amber-300/15 px-2 py-1 text-[8px] text-amber-200">{settings.subscription ? "Provider record" : "Setup required"}</span></div><p className="mt-3 text-[10px] leading-5 text-slate-500">Plans and prices are placeholders. Stripe checkout and billing history need confirmed price IDs, test keys, and webhook setup.</p><Link href="/dashboard/integrations" className="mt-3 inline-flex items-center gap-1 text-[10px] text-cyan-200">Review integrations <ArrowRight size={12}/></Link></section>
        <section className="dashboard-panel p-5"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-lg bg-emerald-300/[.07] text-emerald-200"><LockKeyhole size={17}/></span><div><p className="dashboard-card-label">SECURITY</p><h2 className="font-display mt-1 text-base font-semibold text-white">Account access</h2></div></div><p className="mt-4 text-[10px] leading-5 text-slate-500">Password recovery and sign-in are handled by Supabase Auth. Session cookies are refreshed by the Next.js proxy. Use account recovery to change your password.</p><Link href="/forgot-password" className="mt-3 inline-flex items-center gap-1 text-[10px] text-cyan-200">Reset password <ArrowRight size={12}/></Link></section>
      </div>
    </div>}
  </section>;
}
