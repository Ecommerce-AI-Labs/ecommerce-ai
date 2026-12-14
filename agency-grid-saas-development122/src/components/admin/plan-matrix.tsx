"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Check, CircleHelp, LoaderCircle, Save, ShieldCheck } from "lucide-react";
import { Logo } from "@/components/logo";
import { useToast } from "@/components/providers";
import type { Feature, Plan } from "@/lib/data";
import { cn } from "@/lib/utils";

const limitLabels: Record<string, string> = {
  max_stores: "Connected stores",
  max_team_members: "Team members",
  ai_messages_per_month: "AI messages / month",
};
const categories = ["Analytics", "AI", "Operations", "Advanced"] as const;

export function PlanMatrix({ initialPlans, features }: { initialPlans: Plan[]; features: Feature[] }) {
  const [plans, setPlans] = useState([...initialPlans].sort((a, b) => a.sortOrder - b.sortOrder));
  const [saving, setSaving] = useState(false);
  const toast = useToast();
  const grouped = useMemo(() => categories.map((category) => ({ category, items: features.filter((feature) => feature.category === category) })).filter((group) => group.items.length), [features]);
  const updatePlan = (key: string, changes: Partial<Plan>) => setPlans((current) => current.map((plan) => plan.key === key ? { ...plan, ...changes } : plan));
  const toggleFeature = (planKey: string, featureKey: string) => setPlans((current) => current.map((plan) => plan.key !== planKey ? plan : {
    ...plan,
    featureKeys: plan.featureKeys.includes(featureKey) ? plan.featureKeys.filter((key) => key !== featureKey) : [...plan.featureKeys, featureKey],
  }));
  const updateLimit = (planKey: string, limitKey: string, value: number) => setPlans((current) => current.map((plan) => plan.key === planKey ? { ...plan, limits: { ...plan.limits, [limitKey]: value } } : plan));
  const save = async () => {
    setSaving(true);
    try {
      const response = await fetch("/api/admin/plans", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ plans }) });
      const result = await response.json() as { error?: string; persisted?: boolean };
      if (!response.ok) throw new Error(result.error ?? "Could not save changes.");
      toast({ title: "Plan matrix saved", description: result.persisted ? "Your changes are live across Agency Grid." : "Saved in preview mode. Connect Supabase to persist these changes.", tone: "success" });
    } catch (error) {
      toast({ title: "Could not save plan changes", description: error instanceof Error ? error.message : "Please try again.", tone: "error" });
    } finally { setSaving(false); }
  };

  return (
    <main className="min-h-screen bg-[#f8f8f6]">
      <header className="sticky top-0 z-20 border-b border-line bg-white/90 backdrop-blur-xl"><div className="mx-auto flex h-[68px] max-w-[1600px] items-center justify-between px-4 sm:px-7"><div className="flex items-center gap-4"><Link href="/dashboard" aria-label="Agency Grid workspace"><Logo compact /></Link><span className="hidden h-5 w-px bg-line sm:block"/><span className="hidden text-[10px] font-semibold sm:block">Admin workspace</span><span className="rounded-full border border-line bg-soft px-2.5 py-1 text-[8px] font-semibold uppercase tracking-[.12em]">Tier editor</span></div><div className="flex items-center gap-2"><Link href="/dashboard" className="inline-flex items-center gap-2 rounded-full border border-line px-3 py-2 text-[9px] font-semibold transition hover:bg-soft"><ArrowLeft size={12}/>Back to app</Link><button onClick={() => void save()} disabled={saving} className="inline-flex items-center gap-2 rounded-full bg-ink px-4 py-2.5 text-[9px] font-semibold text-white transition hover:bg-[#333] disabled:opacity-60">{saving ? <LoaderCircle size={12} className="animate-spin"/> : <Save size={12}/>} {saving ? "Saving…" : "Save changes"}</button></div></div></header>
      <div className="mx-auto max-w-[1600px] px-4 py-8 sm:px-7 sm:py-10">
        <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-end"><div><p className="eyebrow text-muted">Control centre / Plans</p><h1 className="mt-3 text-4xl font-semibold tracking-[-.07em] sm:text-5xl">Plan architecture.</h1><p className="mt-3 max-w-xl text-xs leading-6 text-muted">Adjust plans, access, and usage limits in one place. Changes publish immediately after saving—no redeploy required.</p></div><div className="flex items-center gap-2 rounded-2xl border border-line bg-white px-4 py-3"><span className="grid h-8 w-8 place-items-center rounded-full bg-soft"><ShieldCheck size={15}/></span><span><span className="block text-[10px] font-semibold">Access protected</span><span className="mt-1 block text-[8px] text-muted">Only workspace admins can edit.</span></span></div></div>
        <div className="mt-7 flex flex-wrap items-center gap-2 rounded-xl border border-line bg-white px-4 py-3 text-[9px] text-muted"><CircleHelp size={13}/><span>Feature assignments sync to pricing and entitlements. A value of</span><strong className="text-ink">−1</strong><span>means unlimited.</span><span className="ml-auto inline-flex items-center gap-1.5"><i className="h-1.5 w-1.5 rounded-full bg-positive"/>Live</span><span className="inline-flex items-center gap-1.5"><i className="h-1.5 w-1.5 rounded-full bg-[#aaa]"/>Coming soon</span></div>

        <section className="mt-5 overflow-hidden rounded-2xl border border-line bg-white shadow-card">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[850px] border-collapse text-left">
              <thead><tr className="border-b border-line bg-[#fbfbfa]"><th className="sticky left-0 z-10 min-w-[300px] bg-[#fbfbfa] p-4 align-top"><span className="eyebrow text-muted">Features & limits</span><p className="mt-2 text-[9px] font-normal text-muted">Toggle access by plan.</p></th>{plans.map((plan) => <th key={plan.key} className="min-w-[175px] border-l border-line p-4 align-top"><div className="flex items-center justify-between"><span className="eyebrow text-muted">Tier 0{plan.sortOrder}</span><button onClick={() => updatePlan(plan.key, { isPopular: !plan.isPopular })} aria-label={`Toggle ${plan.name} as most popular`} className={cn("rounded-full border px-2 py-1 text-[7px] font-semibold uppercase tracking-[.1em] transition",plan.isPopular?"border-ink bg-ink text-white":"border-line text-muted hover:border-ink")}>{plan.isPopular?"Popular":"Set popular"}</button></div><input aria-label={`${plan.name} plan name`} value={plan.name} onChange={(event)=>updatePlan(plan.key,{name:event.target.value})} className="mt-3 w-full border-b border-line bg-transparent pb-2 text-lg font-semibold tracking-[-.05em] outline-none focus:border-ink"/><div className="mt-3 grid grid-cols-2 gap-2"><label className="text-[8px] font-medium text-muted">Monthly price<input type="number" min={0} value={plan.priceMonthly} onChange={(event)=>updatePlan(plan.key,{priceMonthly:Number(event.target.value)})} className="mt-1 h-9 w-full rounded-lg border border-line px-2 text-[10px] font-semibold text-ink outline-none focus:border-ink"/></label><label className="text-[8px] font-medium text-muted">Yearly price<input type="number" min={0} value={plan.priceYearly} onChange={(event)=>updatePlan(plan.key,{priceYearly:Number(event.target.value)})} className="mt-1 h-9 w-full rounded-lg border border-line px-2 text-[10px] font-semibold text-ink outline-none focus:border-ink"/></label></div></th>)}</tr></thead>
              <tbody>
                {grouped.map((group)=> <FragmentGroup key={group.category} category={group.category} features={group.items} plans={plans} toggleFeature={toggleFeature}/>)}
                <tr className="border-y border-line bg-[#f8f8f6]"><td colSpan={plans.length+1} className="px-4 py-3"><span className="eyebrow text-muted">Usage limits</span><span className="ml-3 text-[8px] text-muted">Adjust capacity per workspace.</span></td></tr>
                {Object.entries(limitLabels).map(([limitKey,label])=><tr key={limitKey} className="border-b border-[#efefed] last:border-0"><td className="sticky left-0 z-[1] bg-white px-4 py-3"><span className="text-[10px] font-medium">{label}</span><span className="ml-2 text-[8px] text-muted">{limitKey}</span></td>{plans.map((plan)=><td key={plan.key} className="border-l border-[#efefed] px-4 py-2"><label className="sr-only">{label} for {plan.name}</label><input type="number" value={plan.limits[limitKey] ?? 0} onChange={(event)=>updateLimit(plan.key,limitKey,Number(event.target.value))} className="h-8 w-full max-w-[112px] rounded-lg border border-line px-2 text-[10px] outline-none focus:border-ink"/></td>)}</tr>)}
              </tbody>
            </table>
          </div>
          <div className="flex flex-col gap-3 border-t border-line bg-[#fbfbfa] px-4 py-4 sm:flex-row sm:items-center sm:justify-between"><p className="text-[9px] text-muted">{features.length} capabilities · {plans.length} tiers · {features.filter((feature)=>feature.status==="coming_soon").length} coming soon</p><button onClick={() => void save()} disabled={saving} className="inline-flex items-center justify-center gap-2 rounded-full bg-ink px-5 py-3 text-[9px] font-semibold text-white transition hover:bg-[#333] disabled:opacity-60">{saving ? <LoaderCircle size={12} className="animate-spin"/> : <Check size={12}/>} Save changes</button></div>
        </section>
        <p className="mt-4 text-center text-[8px] leading-5 text-muted">Tip: Starter includes core dashboards, sales, inventory, and alerts. Growth unlocks full analytics, reporting, forecasting, AI chat, and team access. Scale adds multi-store and all live AI capabilities.</p>
      </div>
    </main>
  );
}

function FragmentGroup({ category, features, plans, toggleFeature }: { category: string; features: Feature[]; plans: Plan[]; toggleFeature: (planKey: string, featureKey: string) => void }) {
  return <>
    <tr className="border-y border-line bg-[#f8f8f6]"><td colSpan={plans.length+1} className="px-4 py-2.5"><span className="text-[9px] font-semibold uppercase tracking-[.13em]">{category}</span><span className="ml-2 text-[8px] text-muted">{features.length} features</span></td></tr>
    {features.map((feature)=> <tr key={feature.key} className="border-b border-[#f0f0ee] last:border-0 hover:bg-[#fcfcfb]"><td className="sticky left-0 z-[1] bg-white px-4 py-3"><div className="flex items-center gap-2.5"><span className={cn("grid h-7 w-7 shrink-0 place-items-center rounded-lg",feature.status === "coming_soon" ? "bg-[#f2f2f0] text-muted" : "bg-soft text-ink")}><span className="h-1.5 w-1.5 rounded-full bg-current"/></span><span className="min-w-0"><span className="block text-[10px] font-semibold">{feature.name}</span><span className="mt-0.5 block max-w-[270px] truncate text-[8px] text-muted">{feature.description}</span></span>{feature.status==="coming_soon"&&<span className="ml-auto rounded-full bg-soft px-2 py-1 text-[7px] font-semibold text-muted">Coming soon</span>}</div></td>{plans.map((plan)=>{const checked=plan.featureKeys.includes(feature.key);return <td key={plan.key} className="border-l border-[#f0f0ee] px-4 py-2 text-center"><label className="inline-flex cursor-pointer items-center justify-center"><input type="checkbox" checked={checked} onChange={()=>toggleFeature(plan.key,feature.key)} aria-label={`${feature.name} included in ${plan.name}`} className="peer sr-only"/><span className={cn("grid h-[18px] w-[18px] place-items-center rounded border transition",checked?"border-ink bg-ink text-white":"border-[#d8d8d4] bg-white text-transparent hover:border-ink")}><Check size={11} strokeWidth={2.8}/></span></label></td>})}</tr>)}
  </>;
}
