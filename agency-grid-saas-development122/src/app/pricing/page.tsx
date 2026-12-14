import type { Metadata } from "next";
import Link from "next/link";
import { ArrowLeft, Check } from "lucide-react";
import { brand } from "@/config/brand";
import { MarketingNav } from "@/components/marketing/marketing-nav";
import { PricingCards } from "@/components/marketing/pricing-cards";
import { SiteFooter } from "@/components/marketing/site-footer";
import { Reveal } from "@/components/motion";
import { getPlanCatalog } from "@/lib/data/server";
import { createClient } from "@/lib/supabase/server";

export const metadata: Metadata = { title: "Pricing", description: `${brand.name} plans and pricing. ${brand.tagline}` };

export default async function PricingPage() {
  const [plans, supabase] = await Promise.all([getPlanCatalog(), createClient()]);
  let signedIn = false;
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    signedIn = Boolean(user);
  }
  return (
    <>
      <MarketingNav signedIn={signedIn} />
      <main className="min-h-[70vh]">
        <div className="site-grid absolute inset-x-0 top-[72px] h-[430px] opacity-50" />
        <section className="container-page relative py-20 sm:py-28">
          <Reveal><Link href="/" className="inline-flex items-center gap-2 text-xs font-medium text-muted transition hover:text-ink"><ArrowLeft size={13} /> Home</Link><p className="eyebrow mt-9 text-muted">A plan for your next chapter</p><h1 className="mt-4 max-w-3xl text-6xl font-medium leading-[.92] tracking-[-.08em] sm:text-8xl">Clarity that<br />grows with you.</h1><p className="mt-6 max-w-lg text-sm leading-7 text-muted">Start with the foundations. Add more intelligence as your business expands. No surprises, just room to grow.</p></Reveal>
          <div className="mt-12"><PricingCards plans={plans} /></div>
        </section>
        <section className="container-page border-t border-line py-16"><div className="grid gap-9 md:grid-cols-[.65fr_1.35fr]"><div><p className="eyebrow text-muted">On every plan</p><h2 className="mt-4 text-3xl font-medium tracking-[-.065em]">The essentials,<br />done thoughtfully.</h2></div><div className="grid gap-4 sm:grid-cols-2">{["Secure data connections", "Workspace-level privacy", "Human support when you need it", "Clear, useful product updates"].map((item) => <div key={item} className="flex items-center gap-3 border-b border-line py-3 text-xs"><span className="grid h-6 w-6 place-items-center rounded-full bg-soft"><Check size={12} /></span>{item}</div>)}</div></div><p className="mt-9 text-xs text-muted">Need a tailored plan? <a href={`mailto:${brand.supportEmail}`} className="font-semibold text-ink underline underline-offset-4">Talk with our team.</a></p></section>
      </main>
      <SiteFooter />
    </>
  );
}
