"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowUpRight, Check } from "lucide-react";
import { motion } from "framer-motion";
import type { Plan } from "@/lib/data";
import { features as featureCatalog } from "@/lib/data";
import { cn } from "@/lib/utils";

export function PricingCards({ plans, compact = false }: { plans: Plan[]; compact?: boolean }) {
  const [annual, setAnnual] = useState(false);
  const sortedPlans = [...plans].sort((a, b) => a.sortOrder - b.sortOrder);
  return (
    <div>
      <div className="mx-auto mb-10 flex w-fit items-center rounded-full border border-line bg-soft p-1" role="group" aria-label="Billing frequency">
        <button onClick={() => setAnnual(false)} aria-pressed={!annual} className={cn("relative rounded-full px-4 py-2 text-xs font-semibold transition", !annual ? "text-white" : "text-muted hover:text-ink")}>
          {!annual && <motion.span layoutId="billing-toggle" className="absolute inset-0 rounded-full bg-ink" transition={{ type: "spring", stiffness: 450, damping: 35 }} />}
          <span className="relative">Monthly</span>
        </button>
        <button onClick={() => setAnnual(true)} aria-pressed={annual} className={cn("relative flex items-center gap-2 rounded-full px-4 py-2 text-xs font-semibold transition", annual ? "text-white" : "text-muted hover:text-ink")}>
          {annual && <motion.span layoutId="billing-toggle" className="absolute inset-0 rounded-full bg-ink" transition={{ type: "spring", stiffness: 450, damping: 35 }} />}
          <span className="relative">Yearly</span><span className={cn("relative text-[9px] uppercase tracking-[.08em]", annual ? "text-white/60" : "text-positive")}>Save 17%</span>
        </button>
      </div>
      <div className={cn("grid gap-4 lg:grid-cols-3", compact ? "" : "mx-auto max-w-6xl")}>
        {sortedPlans.map((plan) => {
          const price = annual ? Math.round(plan.priceYearly / 12) : plan.priceMonthly;
          const included = plan.featureKeys.map((key) => featureCatalog.find((feature) => feature.key === key)?.name).filter(Boolean).slice(0, 5) as string[];
          return (
            <article key={plan.key} className={cn("relative flex flex-col rounded-[24px] border p-6 sm:p-7", plan.isPopular ? "border-ink bg-ink text-white shadow-float" : "border-line bg-white text-ink")}>
              {plan.isPopular && <span className="absolute right-6 top-6 rounded-full border border-white/20 px-3 py-1 text-[9px] font-semibold uppercase tracking-[.15em] text-white/70">Most popular</span>}
              <div className="eyebrow opacity-55">{plan.key === "starter" ? "For the focused founder" : plan.key === "growth" ? "For teams in motion" : "For businesses at scale"}</div>
              <h3 className="mt-5 text-2xl font-semibold tracking-[-.055em]">{plan.name}</h3>
              <p className={cn("mt-2 min-h-[40px] text-xs leading-5", plan.isPopular ? "text-white/55" : "text-muted")}>{plan.key === "starter" ? "A clear foundation for your store." : plan.key === "growth" ? "Make every decision more informed." : "Intelligence across your operation."}</p>
              <div className="mt-7 flex items-baseline gap-1"><span className="text-[44px] font-medium leading-none tracking-[-.075em]">${price}</span><span className={cn("text-xs", plan.isPopular ? "text-white/50" : "text-muted")}>/ month</span></div>
              <p className={cn("mt-2 text-[10px]", plan.isPopular ? "text-white/40" : "text-muted")}>{annual ? `Billed annually · $${plan.priceYearly} total` : "Billed monthly · cancel anytime"}</p>
              <Link href={`/signup?plan=${plan.key}`} className={cn("mt-6 inline-flex items-center justify-center gap-2 rounded-full px-5 py-3.5 text-xs font-semibold transition", plan.isPopular ? "bg-white text-ink hover:bg-white/85" : "bg-ink text-white hover:bg-[#333]")}>{plan.key === "scale" ? "Start with Scale" : "Start your free trial"}<ArrowUpRight size={14} /></Link>
              <div className={cn("my-6 h-px", plan.isPopular ? "bg-white/15" : "bg-line")} />
              <p className={cn("text-[10px] font-semibold uppercase tracking-[.15em]", plan.isPopular ? "text-white/50" : "text-muted")}>Includes</p>
              <ul className="mt-4 space-y-3">
                {included.map((item) => <li key={item} className="flex items-start gap-2.5 text-xs"><Check size={14} className={cn("mt-0.5 shrink-0", plan.isPopular ? "text-white/70" : "text-ink")} /><span className={plan.isPopular ? "text-white/80" : "text-[#444]"}>{item}</span></li>)}
              </ul>
              {plan.limits.max_stores && <p className={cn("mt-auto pt-6 text-[10px]", plan.isPopular ? "text-white/45" : "text-muted")}>{plan.limits.max_stores < 0 ? "Unlimited stores" : `${plan.limits.max_stores} ${plan.limits.max_stores === 1 ? "store" : "stores"}`} · {plan.limits.ai_messages_per_month < 0 ? "Unlimited AI" : `${plan.limits.ai_messages_per_month.toLocaleString()} AI messages / mo`}</p>}
            </article>
          );
        })}
      </div>
      {!compact && <p className="mt-7 text-center text-xs text-muted">All plans include secure data connections and friendly human support.</p>}
    </div>
  );
}
