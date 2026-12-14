import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { brand } from "@/config/brand";
import { Logo } from "@/components/logo";

export function SiteFooter() {
  return (
    <footer className="border-t border-line bg-white">
      <div className="container-page grid gap-12 py-12 md:grid-cols-[1fr_auto] md:items-end md:py-16">
        <div><Link href="/" aria-label="Agency Grid home"><Logo /></Link><p className="mt-4 max-w-sm text-xs leading-5 text-muted">{brand.tagline} A calmer command centre for the decisions that move your store forward.</p><a href={`mailto:${brand.supportEmail}`} className="mt-4 inline-flex items-center gap-1 text-xs font-semibold transition hover:opacity-60">{brand.supportEmail}<ArrowUpRight size={12} /></a></div>
        <div className="grid grid-cols-2 gap-x-14 gap-y-8 sm:grid-cols-3"><div><p className="eyebrow text-muted">Explore</p><div className="mt-4 flex flex-col gap-3 text-xs"><Link href="/#platform" className="hover:text-muted">Platform</Link><Link href="/pricing" className="hover:text-muted">Pricing</Link><Link href="/#integrations" className="hover:text-muted">Integrations</Link></div></div><div><p className="eyebrow text-muted">Company</p><div className="mt-4 flex flex-col gap-3 text-xs"><a href={`mailto:${brand.supportEmail}`} className="hover:text-muted">Contact</a><Link href="/login" className="hover:text-muted">Log in</Link><Link href="/signup" className="hover:text-muted">Get started</Link></div></div><div className="col-span-2 sm:col-span-1"><p className="eyebrow text-muted">Social</p><div className="mt-4 flex flex-col gap-3 text-xs"><a href="https://www.linkedin.com" target="_blank" rel="noreferrer" className="hover:text-muted">LinkedIn ↗</a><a href="https://www.instagram.com" target="_blank" rel="noreferrer" className="hover:text-muted">Instagram ↗</a></div></div></div>
      </div>
      <div className="container-page flex flex-col gap-3 border-t border-line py-5 text-[10px] text-muted sm:flex-row sm:items-center sm:justify-between"><span>© {new Date().getFullYear()} {brand.name}. All rights reserved.</span><div className="flex gap-5"><Link href="/privacy" className="hover:text-ink">Privacy</Link><Link href="/terms" className="hover:text-ink">Terms</Link><span>Built for better decisions.</span></div></div>
    </footer>
  );
}
