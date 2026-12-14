"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, ArrowRight, Check, ExternalLink, Store } from "lucide-react";
import Link from "next/link";
import { Logo } from "@/components/logo";
import { createClient } from "@/lib/supabase/client";

export default function OnboardingPage() {
  const router = useRouter();
  const supabase = createClient();
  const [step, setStep] = useState(1);
  const [storeName, setStoreName] = useState("");
  const [saving, setSaving] = useState(false);
  const finish = async () => {
    setSaving(true);
    if (supabase && storeName.trim()) {
      const { data: { user } } = await supabase.auth.getUser();
      if (user) await supabase.from("stores").insert({ user_id: user.id, name: storeName.trim(), platform: "shopify" });
    }
    router.push("/dashboard");
    router.refresh();
  };
  return (
    <main className="min-h-screen bg-soft px-5 py-7">
      <div className="mx-auto flex max-w-5xl items-center justify-between"><Link href="/"><Logo /></Link><span className="text-xs text-muted">Set up your workspace · {step} of 2</span></div>
      <section className="mx-auto mt-12 grid max-w-5xl overflow-hidden rounded-[28px] border border-line bg-white shadow-card md:min-h-[580px] md:grid-cols-[.82fr_1fr]">
        <aside className="relative hidden overflow-hidden bg-ink p-10 text-white md:flex md:flex-col md:justify-between"><div className="site-grid-dark absolute inset-0 opacity-70" /><div className="relative"><span className="eyebrow text-white/45">A better view starts here</span><h1 className="mt-5 text-5xl font-medium leading-[.94] tracking-[-.07em]">Good decisions<br />start with a<br />connected store.</h1></div><div className="relative grid grid-cols-4 gap-2 opacity-60">{Array.from({ length: 16 }, (_, i) => <span key={i} className={`aspect-square rounded-[4px] border border-white/20 ${[0, 5, 10, 15].includes(i) ? "bg-white/50" : "bg-white/[.05]"}`} />)}</div></aside>
        <div className="flex flex-col justify-center p-7 sm:p-12">
          {step === 1 ? <>
            <span className="grid h-11 w-11 place-items-center rounded-full bg-soft"><Store size={18} /></span>
            <p className="eyebrow mt-8 text-muted">Step 01 · Workspace</p>
            <h2 className="mt-3 text-4xl font-medium tracking-[-.065em]">What should we call your store?</h2>
            <p className="mt-3 text-sm leading-6 text-muted">You can connect a platform now or do it later. Your workspace is yours either way.</p>
            <label className="mt-8 block text-xs font-semibold">Store or business name<input autoFocus value={storeName} onChange={(event) => setStoreName(event.target.value)} placeholder="Northstar Supply" className="mt-2 h-12 w-full rounded-xl border border-line px-4 text-sm outline-none transition focus:border-ink" /></label>
            <button onClick={() => setStep(2)} disabled={!storeName.trim()} className="mt-5 inline-flex items-center justify-center gap-2 rounded-full bg-ink px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-[#333] disabled:opacity-35">Continue <ArrowRight size={15} /></button>
          </> : <>
            <span className="grid h-11 w-11 place-items-center rounded-full bg-soft"><Check size={18} /></span>
            <p className="eyebrow mt-8 text-muted">Step 02 · Connect</p>
            <h2 className="mt-3 text-4xl font-medium tracking-[-.065em]">Bring your store into focus.</h2>
            <p className="mt-3 text-sm leading-6 text-muted">Shopify is the fastest way to see your Agency Grid dashboard come alive.</p>
            <button onClick={finish} disabled={saving} className="mt-8 flex items-center justify-between rounded-2xl border border-line p-4 text-left transition hover:border-ink"><span className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl bg-soft font-bold">S</span><span><span className="block text-sm font-semibold">Connect Shopify</span><span className="mt-1 block text-xs text-muted">Secure, read-only connection</span></span></span><ExternalLink size={15} className="text-muted" /></button>
            <button onClick={finish} disabled={saving} className="mt-5 inline-flex items-center justify-center gap-2 rounded-full bg-ink px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-[#333] disabled:opacity-60">{saving ? "Opening workspace…" : "Finish setup"}<ArrowRight size={15} /></button>
            <button onClick={finish} className="mt-4 inline-flex items-center gap-2 text-xs font-medium text-muted hover:text-ink"><ArrowLeft size={13} /> Skip for now</button>
          </>}
        </div>
      </section>
    </main>
  );
}
