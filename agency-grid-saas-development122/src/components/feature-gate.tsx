"use client";

import { useState, type ReactNode } from "react";
import Link from "next/link";
import { ArrowUpRight, LockKeyhole, Sparkles } from "lucide-react";
import { features } from "@/lib/data";
import { useEntitlements } from "@/hooks/use-entitlements";
import { cn } from "@/lib/utils";
import { brand } from "@/config/brand";

export function FeatureGate({ feature, children, className, preview }: {
  feature: string;
  children: ReactNode;
  className?: string;
  preview?: ReactNode;
}) {
  const { hasFeature } = useEntitlements();
  const [showModal, setShowModal] = useState(false);
  const record = features.find((item) => item.key === feature);
  const locked = !hasFeature(feature);

  if (!locked && record?.status !== "coming_soon") return <>{children}</>;

  return (
    <div className={cn("relative isolate overflow-hidden rounded-[22px] border border-line bg-white", className)}>
      <div className="pointer-events-none select-none blur-[3px] opacity-55" aria-hidden="true">
        {preview ?? children}
      </div>
      <div className="absolute inset-0 grid place-items-center bg-white/55 p-6 text-center backdrop-blur-[2px]">
        <div className="max-w-[300px] rounded-2xl border border-line bg-white/95 p-6 shadow-card">
          <div className="mx-auto grid h-10 w-10 place-items-center rounded-full bg-soft text-ink">
            {record?.status === "coming_soon" ? <Sparkles size={17} /> : <LockKeyhole size={17} />}
          </div>
          <p className="mt-4 text-sm font-semibold tracking-tight">{record?.status === "coming_soon" ? "On the horizon" : `${record?.name ?? "This feature"} is locked`}</p>
          <p className="mt-2 text-xs leading-5 text-muted">{record?.status === "coming_soon" ? "We’re building this carefully. Get a note when it’s ready." : "Unlock a more complete view of your business with the right plan."}</p>
          {record?.status === "coming_soon" ? (
            <button onClick={() => setShowModal(true)} className="mt-5 inline-flex items-center gap-2 rounded-full border border-line px-4 py-2 text-xs font-semibold transition hover:border-ink hover:bg-soft">Notify me <ArrowUpRight size={13} /></button>
          ) : (
            <button onClick={() => setShowModal(true)} className="mt-5 inline-flex items-center gap-2 rounded-full bg-ink px-4 py-2 text-xs font-semibold text-white transition hover:bg-[#333]">Explore plans <ArrowUpRight size={13} /></button>
          )}
        </div>
      </div>
      {showModal && (
        <div className="fixed inset-0 z-[100] grid place-items-center bg-ink/35 p-5 backdrop-blur-sm" role="presentation" onMouseDown={(event) => event.target === event.currentTarget && setShowModal(false)}>
          <div role="dialog" aria-modal="true" aria-labelledby="feature-dialog-title" className="w-full max-w-sm rounded-3xl border border-line bg-white p-7 shadow-float">
            <p className="eyebrow text-muted">{record?.status === "coming_soon" ? "Stay in the loop" : "Make room for more"}</p>
            <h3 id="feature-dialog-title" className="mt-3 text-2xl font-semibold tracking-[-.05em]">{record?.status === "coming_soon" ? "A little more intelligence, soon." : "Your next level starts here."}</h3>
            <p className="mt-3 text-sm leading-6 text-muted">{record?.status === "coming_soon" ? "We’ll share the first look with you when this feature is ready." : "Compare plans and choose the capabilities your team needs."}</p>
            <div className="mt-6 flex gap-2">
              {record?.status === "coming_soon" ? <a className="flex-1 rounded-full bg-ink px-4 py-3 text-center text-sm font-semibold text-white" href={`mailto:${brand.supportEmail}?subject=Notify%20me%20about%20Agency%20Grid`}>Notify me</a> : <Link href="/dashboard/billing" className="flex-1 rounded-full bg-ink px-4 py-3 text-center text-sm font-semibold text-white">View plans</Link>}
              <button onClick={() => setShowModal(false)} className="rounded-full border border-line px-4 py-3 text-sm font-medium transition hover:bg-soft">Not now</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
