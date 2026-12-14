"use client";

import { useState, type FormEvent } from "react";
import { LoaderCircle, ArrowRight, Check } from "lucide-react";
import { onboardingSchema } from "@/lib/onboarding-schema";

const objectiveOptions = [
  "Understand profitability",
  "Improve inventory control",
  "Unify reporting",
  "Find growth opportunities",
  "Manage client performance",
  "Reduce manual work",
  "Improve customer insight",
];

export function OnboardingForm({ initialName, initialAccountType }: { initialName: string; initialAccountType: "business" | "agency" }) {
  const [selectedGoals, setSelectedGoals] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function toggleGoal(goal: string) {
    setSelectedGoals((current) => current.includes(goal) ? current.filter((item) => item !== goal) : current.length < 8 ? [...current, goal] : current);
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    const values = Object.fromEntries(new FormData(event.currentTarget).entries());
    const parsed = onboardingSchema.safeParse({ ...values, goals: selectedGoals });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Review the information above.");
      setBusy(false);
      return;
    }

    try {
      const response = await fetch("/api/onboarding", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(parsed.data),
      });
      const result: { error?: string } = await response.json();
      if (!response.ok) throw new Error(result.error ?? "Workspace setup could not be saved.");
      window.location.assign("/dashboard");
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Workspace setup could not be saved. Please try again.");
      setBusy(false);
    }
  }

  return (
    <form className="onboarding-card mx-auto w-full max-w-[860px] rounded-[24px] p-6 sm:p-10" onSubmit={submit}>
      <div className="mb-8">
        <p className="text-[11px] font-semibold tracking-[0.2em] text-cyan-300">WORKSPACE SETUP · 1 OF 1</p>
        <h1 className="font-display mt-3 text-3xl font-semibold tracking-tight text-white sm:text-4xl">Let’s get your workspace ready.</h1>
        <p className="mt-3 max-w-xl text-sm leading-6 text-slate-400">A few details help AgencyGrid shape the right view. You can change these later in settings.</p>
      </div>

      <div className="grid gap-x-5 gap-y-5 sm:grid-cols-2">
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Full name</span><input name="fullName" defaultValue={initialName} required minLength={2} maxLength={120} className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70" /></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Business or agency name</span><input name="businessName" placeholder="e.g. Northstar Goods" required minLength={2} maxLength={120} className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70" /></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Account type</span><select name="accountType" defaultValue={initialAccountType} className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70"><option value="business">Individual business</option><option value="agency">Agency</option></select></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Business type</span><select name="businessType" required defaultValue="" className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70"><option value="" disabled>Choose your industry</option><option value="apparel">Apparel & accessories</option><option value="beauty">Beauty & personal care</option><option value="home">Home & lifestyle</option><option value="food">Food & beverage</option><option value="electronics">Electronics</option><option value="marketplace">Marketplace / multi-category</option><option value="agency-services">Agency / services</option><option value="other">Other</option></select></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Team size</span><select name="businessSize" required defaultValue="" className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70"><option value="" disabled>Choose team size</option><option value="solo">Just me</option><option value="2-10">2–10 people</option><option value="11-50">11–50 people</option><option value="51-200">51–200 people</option><option value="201+">201+ people</option></select></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">E-commerce platform <span className="text-slate-500">· optional</span></span><select name="ecommercePlatform" defaultValue="" className="auth-input w-full rounded-xl px-4 py-3 text-sm text-white outline-none focus:border-cyan-300/70"><option value="">Not connected yet</option><option value="shopify">Shopify</option><option value="woocommerce">WooCommerce</option><option value="bigcommerce">BigCommerce</option><option value="custom">Custom / other</option></select></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Country code <span className="text-slate-500">· optional</span></span><input name="countryCode" placeholder="US" maxLength={2} className="auth-input w-full rounded-xl px-4 py-3 text-sm uppercase text-white outline-none focus:border-cyan-300/70" /></label>
        <label className="auth-field block"><span className="mb-2 block text-[13px] font-medium text-slate-300">Currency code <span className="text-slate-500">· optional</span></span><input name="currencyCode" placeholder="USD" maxLength={3} className="auth-input w-full rounded-xl px-4 py-3 text-sm uppercase text-white outline-none focus:border-cyan-300/70" /></label>
      </div>

      <fieldset className="mt-7">
        <legend className="mb-3 text-[13px] font-medium text-slate-300">What would you like to improve? <span className="text-cyan-300">Choose at least one</span></legend>
        <div className="grid gap-2 sm:grid-cols-2">
          {objectiveOptions.map((goal) => {
            const checked = selectedGoals.includes(goal);
            return <button key={goal} type="button" onClick={() => toggleGoal(goal)} aria-pressed={checked} className={`objective-option flex min-h-12 items-center justify-between gap-4 rounded-xl px-4 py-3 text-left text-sm transition ${checked ? "objective-option-selected" : ""}`}><span>{goal}</span><span className={`grid h-5 w-5 shrink-0 place-items-center rounded-full border ${checked ? "border-cyan-300 bg-cyan-300 text-slate-950" : "border-slate-600 text-transparent"}`}><Check size={12} /></span></button>;
          })}
        </div>
      </fieldset>

      {error && <p className="auth-message auth-message-error mt-6 rounded-xl px-4 py-3 text-sm" role="alert">{error}</p>}
      <div className="mt-8 flex flex-col-reverse items-start justify-between gap-4 border-t border-white/10 pt-6 sm:flex-row sm:items-center">
        <p className="max-w-md text-xs leading-5 text-slate-500">Optional platform, country and currency details can be skipped and added later. Your account details are scoped to this workspace.</p>
        <button type="submit" disabled={busy} className="auth-submit inline-flex min-w-[190px] items-center justify-center gap-2 rounded-xl px-5 py-3.5 text-sm font-semibold text-slate-950 transition hover:brightness-110 disabled:opacity-60">{busy ? <><LoaderCircle size={16} className="animate-spin" /> Saving…</> : <>Create workspace <ArrowRight size={16} /></>}</button>
      </div>
    </form>
  );
}
