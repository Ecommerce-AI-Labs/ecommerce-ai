import Link from "next/link";
import type { ReactNode } from "react";
import { ArrowUpRight } from "lucide-react";
import { BrandMark } from "@/components/brand-mark";

export function AuthShell({ children, mode }: { children: ReactNode; mode: "signin" | "signup" | "recover" | "update" }) {
  return (
    <main className="auth-page relative flex min-h-screen flex-col overflow-hidden px-5 py-5 sm:px-8">
      <div className="auth-grid-layer pointer-events-none absolute inset-0" aria-hidden="true" />
      <div className="auth-glow auth-glow-one pointer-events-none absolute" aria-hidden="true" />
      <div className="auth-glow auth-glow-two pointer-events-none absolute" aria-hidden="true" />
      <header className="relative z-10 flex items-center justify-between">
        <Link className="inline-flex items-center gap-2.5" href="/" aria-label="AgencyGrid home"><BrandMark /><span className="font-display text-[17px] font-semibold tracking-tight text-white">AgencyGrid</span></Link>
        <Link href="/" className="text-sm text-slate-400 transition hover:text-white">Back to site <ArrowUpRight size={14} className="ml-1 inline" /></Link>
      </header>
      <div className="relative z-10 flex flex-1 items-center justify-center py-12">
        <div className="auth-layout mx-auto grid w-full max-w-[1050px] items-center gap-10 lg:grid-cols-[1fr_480px] lg:gap-20">
          <aside className="hidden max-w-[420px] lg:block">
            <p className="mb-5 text-[11px] font-semibold tracking-[0.22em] text-cyan-300">OPERATIONS, CONNECTED</p>
            <p className="font-display text-4xl font-medium leading-[1.14] tracking-tight text-white">Clarity across every part of the business.</p>
            <p className="mt-5 max-w-sm text-[15px] leading-7 text-slate-400">Bring commerce performance into one calm, considered workspace — then let the data tell the story.</p>
            <div className="mt-10 flex items-center gap-4 border-t border-white/10 pt-5 text-xs text-slate-500">
              <span className="inline-flex h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_14px_rgba(103,232,249,0.8)]" />
              <span>Private by workspace. Your data stays yours.</span>
            </div>
          </aside>
          <div className="flex justify-center">{children}</div>
        </div>
      </div>
      <footer className="relative z-10 mx-auto flex w-full max-w-[1200px] flex-wrap justify-between gap-3 text-[11px] text-slate-600">
        <span>© {new Date().getFullYear()} AgencyGrid</span>
        <span>{mode === "signup" ? "By creating an account, you agree to our terms." : "Your workspace is protected by secure authentication."}</span>
      </footer>
    </main>
  );
}
