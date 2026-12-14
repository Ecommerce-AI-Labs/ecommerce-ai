"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowUpRight, Menu, X } from "lucide-react";
import { Logo } from "@/components/logo";
import { cn } from "@/lib/utils";

const links = [
  { label: "Platform", href: "#platform" },
  { label: "How it works", href: "#how-it-works" },
  { label: "Integrations", href: "#integrations" },
  { label: "Pricing", href: "#pricing" },
];

export function MarketingNav({ signedIn = false }: { signedIn?: boolean }) {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-50 border-b border-line/80 bg-white/85 backdrop-blur-xl">
      <div className="container-page flex h-[72px] items-center justify-between gap-5">
        <Link href="/" aria-label="Agency Grid home" onClick={() => setOpen(false)}><Logo /></Link>
        <nav className="hidden items-center gap-8 lg:flex" aria-label="Main navigation">
          {links.map((link) => <a key={link.href} href={link.href} className="text-xs font-medium text-muted transition-colors hover:text-ink">{link.label}</a>)}
        </nav>
        <div className="hidden items-center gap-5 sm:flex">
          <Link href={signedIn ? "/dashboard" : "/login"} className="text-xs font-semibold text-ink transition-opacity hover:opacity-60">{signedIn ? "Dashboard" : "Log in"}</Link>
          <Link href={signedIn ? "/dashboard" : "/signup"} className="group inline-flex items-center gap-2 rounded-full bg-ink px-4 py-2.5 text-xs font-semibold text-white transition hover:bg-[#333]">{signedIn ? "Open workspace" : "Get started"}<ArrowUpRight size={13} className="transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" /></Link>
        </div>
        <button onClick={() => setOpen((value) => !value)} aria-label={open ? "Close navigation" : "Open navigation"} aria-expanded={open} className="grid h-10 w-10 place-items-center rounded-full border border-line sm:hidden">{open ? <X size={18} /> : <Menu size={18} />}</button>
      </div>
      <div className={cn("grid overflow-hidden border-t border-line bg-white transition-[grid-template-rows] duration-300 sm:hidden", open ? "grid-rows-[1fr]" : "grid-rows-[0fr]")}>
        <div className="min-h-0"><nav className="container-page flex flex-col py-2" aria-label="Mobile navigation">
          {links.map((link) => <a key={link.href} onClick={() => setOpen(false)} href={link.href} className="border-b border-line py-4 text-sm font-medium">{link.label}</a>)}
          <Link href={signedIn ? "/dashboard" : "/login"} onClick={() => setOpen(false)} className="py-4 text-sm font-semibold">{signedIn ? "Dashboard" : "Log in"}</Link>
          <Link href={signedIn ? "/dashboard" : "/signup"} onClick={() => setOpen(false)} className="mb-3 rounded-full bg-ink px-5 py-3 text-center text-sm font-semibold text-white">{signedIn ? "Open workspace" : "Get started"}</Link>
        </nav></div>
      </div>
    </header>
  );
}
