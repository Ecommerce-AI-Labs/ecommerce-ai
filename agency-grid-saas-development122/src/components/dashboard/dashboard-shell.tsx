"use client";

import { useEffect, useMemo, useState, type FormEvent, type ReactNode } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import {
  Activity, Clock3, ClipboardList, AlertTriangle, ArrowRight, ArrowUpRight, BarChart3, Bell, Bot, Cpu, CalendarClock, FileClock, Webhook, Target, Link2, Lightbulb, BellRing,
  Boxes, BriefcaseBusiness, Building2, Check, ChevronDown, ChevronLeft,
  ChevronRight, Command, CreditCard, FileBarChart2, Gauge, HelpCircle,
  Home, LayoutDashboard, LockKeyhole, LogOut, Menu, MessageSquareText, FileCheck2,
  Package, PackageSearch, PanelLeftClose, PanelLeftOpen, Search, Settings2, ShoppingBag,
  Sparkles, Store, TrendingUp, Users, X, Zap, Wallet,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { Logo } from "@/components/logo";
import { PageTransition } from "@/components/motion";
import { useEntitlements } from "@/hooks/use-entitlements";
import { createClient } from "@/lib/supabase/client";
import { plans } from "@/lib/data";
import { cn } from "@/lib/utils";

export type DashboardUser = { name: string; email: string };
type NavItem = { label: string; href: string; feature?: string; icon: LucideIcon };

const groups: { title: string; items: NavItem[] }[] = [
  { title: "Analytics", items: [
    { label: "Overview", href: "/dashboard", feature: "main_dashboard", icon: Home },
    { label: "Client portal", href: "/dashboard/client-portal", icon: BriefcaseBusiness },
    { label: "Revenue & profit", href: "/dashboard/revenue", feature: "revenue_profit_analytics", icon: TrendingUp },
    { label: "Profitability intelligence", href: "/dashboard/profitability", feature: "revenue_profit_analytics", icon: Activity },
    { label: "Products", href: "/dashboard/products", feature: "product_analytics", icon: Package },
    { label: "Product & inventory intelligence", href: "/dashboard/product-inventory", feature: "inventory_management", icon: PackageSearch },
    { label: "Customers", href: "/dashboard/customers", feature: "customer_analytics", icon: Users },
    { label: "Customer intelligence", href: "/dashboard/customer-intelligence", feature: "customer_analytics", icon: Users },
    { label: "Sales & order intelligence", href: "/dashboard/sales-intelligence", feature: "sales_tracking", icon: ShoppingBag },
    { label: "Multi-store intelligence", href: "/dashboard/agency-intelligence", feature: "agency_analytics", icon: Building2 },
    { label: "Client portfolio", href: "/dashboard/client-portfolio", feature: "agency_analytics", icon: BriefcaseBusiness },
    { label: "Agency performance", href: "/dashboard/agency-performance", feature: "agency_analytics", icon: BarChart3 },
    { label: "Client onboarding", href: "/dashboard/client-onboarding", feature: "agency_analytics", icon: Users },
    { label: "Agency team", href: "/dashboard/agency-team", feature: "agency_analytics", icon: Users },
    { label: "Client operations", href: "/dashboard/agency-operations", feature: "agency_analytics", icon: ClipboardList },
    { label: "Projects & time", href: "/dashboard/agency-projects", feature: "agency_analytics", icon: Clock3 },
    { label: "Billing & invoices", href: "/dashboard/agency-billing", feature: "agency_analytics", icon: Wallet },
    { label: "Client communication", href: "/dashboard/agency-messages", feature: "agency_analytics", icon: MessageSquareText },
    { label: "Deliverables & approvals", href: "/dashboard/agency-deliverables", feature: "agency_analytics", icon: FileCheck2 },
    { label: "Financial", href: "/dashboard/finance", feature: "financial_analytics", icon: CreditCard },
    { label: "Marketing", href: "/dashboard/marketing", feature: "marketing_advertising_analytics", icon: Activity },
    { label: "Campaign intelligence", href: "/dashboard/campaign-intelligence", feature: "marketing_advertising_analytics", icon: Target },
    { label: "Attribution & acquisition", href: "/dashboard/attribution", feature: "marketing_advertising_analytics", icon: Link2 },
    { label: "Marketing optimization", href: "/dashboard/marketing-optimization", feature: "marketing_advertising_analytics", icon: Lightbulb },
    { label: "Marketing automation", href: "/dashboard/marketing-automation", feature: "marketing_advertising_analytics", icon: BellRing },
    { label: "Marketing intelligence AI", href: "/dashboard/marketing-ai", feature: "marketing_advertising_analytics", icon: Sparkles },
    { label: "Marketing reports", href: "/dashboard/marketing-reports", feature: "marketing_advertising_analytics", icon: FileBarChart2 },
    { label: "Marketing report schedules", href: "/dashboard/scheduled-reports", feature: "marketing_advertising_analytics", icon: CalendarClock },
    { label: "Marketing budgets", href: "/dashboard/marketing-budgets", feature: "marketing_advertising_analytics", icon: Wallet },
    { label: "Budget allocation intelligence", href: "/dashboard/marketing-budget-optimization", feature: "marketing_advertising_analytics", icon: Sparkles },
    { label: "Sales tracking", href: "/dashboard/sales", feature: "sales_tracking", icon: ShoppingBag },
    { label: "Customer behaviour", href: "/dashboard/behaviour", feature: "customer_behaviour_analysis", icon: Gauge },
  ] },
  { title: "AI", items: [
    { label: "Business assistant", href: "/dashboard/ai", feature: "ai_business_assistant", icon: Bot },
    { label: "AI model settings", href: "/dashboard/ai-models", icon: Cpu },
    { label: "What’s coming", href: "/dashboard/roadmap", icon: Sparkles },
    { label: "Forecasting", href: "/dashboard/forecast", feature: "revenue_profit_forecasting", icon: TrendingUp },
    { label: "Reports", href: "/dashboard/reports", feature: "business_performance_reports", icon: FileBarChart2 },
    { label: "Scheduled reports", href: "/dashboard/scheduled-reports", feature: "business_performance_reports", icon: CalendarClock },
    { label: "Report history", href: "/dashboard/report-history", feature: "business_performance_reports", icon: FileClock },
    { label: "Webhooks", href: "/dashboard/webhooks", feature: "settings_account_management", icon: Webhook },
    { label: "Automated insights", href: "/dashboard/insights", feature: "automated_insights", icon: Sparkles },
    { label: "Predictions", href: "/dashboard/predictions", feature: "revenue_predictions", icon: Zap },
  ] },
  { title: "Operations", items: [
    { label: "Inventory", href: "/dashboard/inventory", feature: "inventory_management", icon: Boxes },
    { label: "Alerts", href: "/dashboard/alerts", feature: "alerts_notifications", icon: Bell },
    { label: "Notifications & activity", href: "/dashboard/notifications", icon: Bell },
    { label: "Integrations", href: "/dashboard/integrations", feature: "settings_account_management", icon: Building2 },
    { label: "Stores", href: "/dashboard/stores", feature: "multi_store_dashboard", icon: Store },
    { label: "Team", href: "/dashboard/team", feature: "user_team_management", icon: Users },
  ] },
  { title: "Settings", items: [
    { label: "Account settings", href: "/dashboard/settings", feature: "settings_account_management", icon: Settings2 },
    { label: "Billing & plans", href: "/dashboard/billing", feature: "settings_account_management", icon: CreditCard },
  ] },
];

const commands: { label: string; hint: string; href: string; icon: LucideIcon }[] = [
  { label: "Go to overview", hint: "Dashboard", href: "/dashboard", icon: Home },
  { label: "Open revenue analytics", hint: "Analytics", href: "/dashboard/revenue", icon: TrendingUp },
  { label: "Ask the business assistant", hint: "AI", href: "/dashboard/ai", icon: Bot },
  { label: "Manage integrations", hint: "Operations", href: "/dashboard/integrations", icon: Building2 },
  { label: "Manage plan features", hint: "Admin", href: "/admin/plans", icon: BriefcaseBusiness },
  { label: "View billing", hint: "Workspace", href: "/dashboard/billing", icon: CreditCard },
];

export function DashboardShell({ children, user, initialPlanKey = "growth" }: { children: ReactNode; user: DashboardUser; initialPlanKey?: string }) {
  const pathname = usePathname();
  const router = useRouter();
  const reduced = useReducedMotion();
  const { planKey, hasFeature } = useEntitlements();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [assistantOpen, setAssistantOpen] = useState(false);
  const [notificationOpen, setNotificationOpen] = useState(false);
  const [storeOpen, setStoreOpen] = useState(false);
  const [userOpen, setUserOpen] = useState(false);
  const [upgradeFeature, setUpgradeFeature] = useState<string | null>(null);
  const [selectedStore, setSelectedStore] = useState("Northstar Supply");
  const currentPlan = plans.find((plan) => plan.key === planKey) ?? plans[1];
  const filteredCommands = useMemo(() => commands.filter((item) => `${item.label} ${item.hint}`.toLowerCase().includes(searchQuery.toLowerCase())), [searchQuery]);

  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setPaletteOpen((open) => !open);
      }
      if (event.key === "Escape") { setPaletteOpen(false); setAssistantOpen(false); setMobileOpen(false); setUpgradeFeature(null); }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  const openItem = (item: NavItem) => {
    if (item.feature && !hasFeature(item.feature)) {
      setUpgradeFeature(item.label);
      return;
    }
    setMobileOpen(false);
    router.push(item.href);
  };

  const signOut = async () => {
    const supabase = createClient();
    if (supabase) await supabase.auth.signOut();
    else await fetch("/api/auth/demo", { method: "DELETE" });
    router.push("/");
    router.refresh();
  };

  const changeStore = (name: string) => { setSelectedStore(name); setStoreOpen(false); };
  const isActive = (href: string) => href === "/dashboard" ? pathname === href : pathname === href || pathname.startsWith(`${href}/`);

  const sidebar = (
    <motion.aside
      initial={false}
      animate={{ width: collapsed ? 78 : 252 }}
      transition={reduced ? { duration: 0 } : { type: "spring", stiffness: 260, damping: 30 }}
      className={cn("fixed inset-y-0 left-0 z-50 hidden flex-col border-r border-[#e8e8e5] bg-white md:flex", mobileOpen && "!flex !w-[min(300px,86vw)] shadow-float")}
    >
      <div className={cn("flex h-[68px] shrink-0 items-center border-b border-[#efefed]", collapsed ? "justify-center px-2" : "justify-between px-5")}>
        <Link href="/dashboard" className="overflow-hidden" aria-label="Agency Grid dashboard"><Logo compact={collapsed} wordmark={!collapsed} /></Link>
        {!collapsed && <button onClick={() => setCollapsed(true)} aria-label="Collapse sidebar" className="grid h-7 w-7 place-items-center rounded-lg text-muted transition hover:bg-soft hover:text-ink"><PanelLeftClose size={15} /></button>}
        {collapsed && <button onClick={() => setCollapsed(false)} aria-label="Expand sidebar" className="absolute -right-3 top-[78px] grid h-7 w-7 place-items-center rounded-full border border-line bg-white text-muted shadow-sm transition hover:text-ink"><PanelLeftOpen size={13} /></button>}
      </div>
      {!collapsed && <div className="relative mx-3 mt-4">
        <button onClick={() => setStoreOpen((open) => !open)} className="flex w-full items-center gap-2.5 rounded-xl border border-line bg-white p-2.5 text-left transition hover:bg-soft"><span className="grid h-8 w-8 place-items-center rounded-lg bg-ink text-[10px] font-semibold text-white">NS</span><span className="min-w-0 flex-1"><span className="block truncate text-[11px] font-semibold">{selectedStore}</span><span className="mt-0.5 block text-[9px] text-muted">Shopify store</span></span><ChevronDown size={13} className="text-muted" /></button>
        <AnimatePresence>{storeOpen && <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="absolute left-0 right-0 top-[calc(100%+6px)] z-20 rounded-xl border border-line bg-white p-1.5 shadow-card">{["Northstar Supply", "Northstar Outlet", "Connect a store"].map((name) => <button key={name} onClick={() => changeStore(name)} className="flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left text-[10px] transition hover:bg-soft"><span>{name}</span>{selectedStore === name && <Check size={12} />}</button>)}</motion.div>}</AnimatePresence>
      </div>}
      {collapsed && <button onClick={() => setStoreOpen((open) => !open)} title={selectedStore} aria-label="Switch store" className="mx-auto mt-4 grid h-9 w-9 place-items-center rounded-lg bg-ink text-[10px] font-semibold text-white">NS</button>}
      <nav className="mt-4 min-h-0 flex-1 overflow-y-auto px-2.5 pb-4" aria-label="Dashboard navigation">
        {groups.map((group) => <div key={group.title} className="mb-4">
          {!collapsed && <p className="mb-1.5 px-2.5 text-[9px] font-semibold uppercase tracking-[.15em] text-[#a0a09b]">{group.title}</p>}
          <div className="space-y-0.5">{group.items.map((item) => {
            const Icon = item.icon;
            const locked = Boolean(item.feature && !hasFeature(item.feature));
            return <button type="button" key={item.href} onClick={() => openItem(item)} title={collapsed ? `${item.label}${locked ? " · Upgrade" : ""}` : undefined} aria-current={isActive(item.href) && !locked ? "page" : undefined} className={cn("group relative flex w-full items-center gap-3 rounded-xl px-2.5 py-[9px] text-left text-[10px] transition-colors", isActive(item.href) && !locked ? "bg-[#f0f0ee] font-semibold text-ink" : "text-[#666762] hover:bg-soft hover:text-ink", collapsed && "justify-center px-0")}>
              <Icon size={15} strokeWidth={isActive(item.href) ? 1.9 : 1.6} className="shrink-0" />
              {!collapsed && <span className="min-w-0 flex-1 truncate">{item.label}</span>}
              {!collapsed && locked && <LockKeyhole size={11} className="shrink-0 text-[#a2a29d]" />}
              {collapsed && locked && <span className="absolute right-1 top-1 grid h-3.5 w-3.5 place-items-center rounded-full bg-white"><LockKeyhole size={9} /></span>}
            </button>;
          })}</div>
        </div>)}
      </nav>
      {!collapsed && <div className="mx-3 mb-3 rounded-2xl bg-soft p-3.5"><div className="flex items-center justify-between"><span className="text-[10px] font-semibold">{currentPlan.name} plan</span><span className="h-1.5 w-1.5 rounded-full bg-positive" /></div><p className="mt-1.5 text-[9px] leading-4 text-muted">You’re getting a clearer view every day.</p><Link href="/dashboard/billing" className="mt-3 flex items-center justify-between text-[9px] font-semibold">Explore your plan <ArrowRight size={11} /></Link></div>}
      <div className={cn("border-t border-[#efefed] p-2.5", collapsed && "px-2")}>
        <button onClick={() => setAssistantOpen((open) => !open)} className={cn("flex w-full items-center gap-2.5 rounded-xl p-2.5 text-left transition hover:bg-soft", collapsed && "justify-center")} title={collapsed ? "Open AI assistant" : undefined}><span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-ink text-white"><Sparkles size={14} /></span>{!collapsed && <span className="min-w-0 flex-1"><span className="block text-[10px] font-semibold">Ask Agency Grid</span><span className="mt-0.5 block truncate text-[9px] text-muted">Your business, in context</span></span>}{!collapsed && <ChevronRight size={13} className="text-muted" />}</button>
        <button onClick={() => setCollapsed((value) => !value)} className={cn("mt-1 flex w-full items-center gap-3 rounded-xl px-2.5 py-2 text-[10px] text-muted transition hover:bg-soft hover:text-ink", collapsed && "justify-center px-0")} title={collapsed ? "Expand sidebar" : undefined}>{collapsed ? <ChevronRight size={14} /> : <><ChevronLeft size={14} /><span>Collapse menu</span></>}</button>
      </div>
    </motion.aside>
  );

  return (
    <div className="min-h-screen bg-[#f8f8f6]">
      {sidebar}
      <AnimatePresence>{mobileOpen && <motion.button aria-label="Close menu" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setMobileOpen(false)} className="fixed inset-0 z-40 bg-ink/25 md:hidden" />}</AnimatePresence>
      <motion.div animate={{ marginLeft: collapsed ? 78 : 252 }} transition={reduced ? { duration: 0 } : { type: "spring", stiffness: 260, damping: 30 }} className="min-h-screen max-md:!ml-0">
        <header className="sticky top-0 z-30 flex h-[68px] items-center justify-between gap-3 border-b border-[#e8e8e5] bg-white/90 px-4 backdrop-blur-xl sm:px-7">
          <div className="flex min-w-0 items-center gap-3"><button onClick={() => setMobileOpen(true)} className="grid h-9 w-9 place-items-center rounded-xl border border-line md:hidden" aria-label="Open navigation"><Menu size={16} /></button><div className="hidden items-center gap-2 text-[10px] text-muted sm:flex"><span>Workspace</span><span className="text-[#c1c1bd]">/</span><span className="font-semibold text-ink">{getCurrentPageLabel(pathname)}</span></div><button onClick={() => setStoreOpen((open) => !open)} className="flex max-w-[180px] items-center gap-2 rounded-lg border border-line px-2.5 py-2 text-[10px] font-semibold sm:hidden"><span className="grid h-5 w-5 place-items-center rounded-md bg-ink text-[8px] text-white">NS</span><span className="truncate">{selectedStore}</span><ChevronDown size={11} /></button></div>
          <div className="flex items-center gap-2">
            <button onClick={() => setPaletteOpen(true)} className="hidden h-9 min-w-[190px] items-center gap-2 rounded-xl border border-line bg-white px-3 text-left text-[10px] text-muted transition hover:border-[#c6c6c2] sm:flex"><Search size={13} /><span className="flex-1">Search anything…</span><kbd className="rounded border border-line px-1.5 py-0.5 font-sans text-[9px]">⌘ K</kbd></button>
            <button onClick={() => setPaletteOpen(true)} className="grid h-9 w-9 place-items-center rounded-xl border border-line text-muted sm:hidden" aria-label="Search"><Search size={15} /></button>
            <div className="relative"><button onClick={() => setNotificationOpen((open) => !open)} aria-label="Notifications" className="relative grid h-9 w-9 place-items-center rounded-xl border border-line text-muted transition hover:bg-soft"><Bell size={15} /><span className="absolute right-[9px] top-[8px] h-1.5 w-1.5 rounded-full bg-ink" /></button>
              <AnimatePresence>{notificationOpen && <motion.div initial={{ opacity: 0, y: 5, scale: .98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 4 }} className="absolute right-0 top-[calc(100%+10px)] z-50 w-[min(340px,calc(100vw-24px))] rounded-2xl border border-line bg-white p-4 shadow-float"><div className="flex items-center justify-between"><p className="text-sm font-semibold">Notifications</p><button onClick={() => setNotificationOpen(false)} aria-label="Close notifications"><X size={14} /></button></div><div className="mt-4 space-y-3"><Notification title="Inventory needs a look" body="Everyday Tote has 6 days of stock remaining." /><Notification title="A strong week is taking shape" body="Revenue is pacing 12.8% ahead of last week." /><Notification title="New weekly report" body="Your business snapshot is ready to read." /></div><Link href="/dashboard/alerts" onClick={() => setNotificationOpen(false)} className="mt-4 flex items-center justify-between border-t border-line pt-3 text-[10px] font-semibold">Open notifications <ArrowRight size={12} /></Link></motion.div>}</AnimatePresence>
            </div>
            <button onClick={() => hasFeature("ai_business_assistant") ? setAssistantOpen((open) => !open) : setUpgradeFeature("AI Business Assistant")} aria-label="Toggle AI assistant" className="hidden h-9 items-center gap-2 rounded-xl bg-ink px-3 text-[10px] font-semibold text-white transition hover:bg-[#333] md:flex"><Sparkles size={13} />Ask AI</button>
            <div className="relative"><button onClick={() => setUserOpen((open) => !open)} className="flex items-center gap-2 rounded-xl p-1 transition hover:bg-soft"><span className="grid h-8 w-8 place-items-center rounded-full bg-[#e8e8e5] text-[10px] font-semibold">{getInitials(user.name)}</span><ChevronDown size={12} className="hidden text-muted sm:block" /></button>
              <AnimatePresence>{userOpen && <motion.div initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 4 }} className="absolute right-0 top-[calc(100%+9px)] z-50 w-56 rounded-2xl border border-line bg-white p-2 shadow-card"><div className="border-b border-line px-3 py-2.5"><p className="truncate text-xs font-semibold">{user.name}</p><p className="mt-1 truncate text-[10px] text-muted">{user.email}</p></div><Link href="/dashboard/settings" onClick={() => setUserOpen(false)} className="mt-1 flex items-center gap-2 rounded-xl px-3 py-2.5 text-[10px] hover:bg-soft"><Settings2 size={13} />Account settings</Link><Link href="/dashboard/billing" onClick={() => setUserOpen(false)} className="flex items-center gap-2 rounded-xl px-3 py-2.5 text-[10px] hover:bg-soft"><CreditCard size={13} />Plan & billing</Link><button onClick={() => void signOut()} className="flex w-full items-center gap-2 rounded-xl px-3 py-2.5 text-left text-[10px] text-negative hover:bg-[#fbf4f3]"><LogOut size={13} />Sign out</button></motion.div>}</AnimatePresence>
            </div>
          </div>
        </header>
        <PageTransition key={pathname}><main className="mx-auto max-w-[1600px] px-4 py-6 sm:px-7 sm:py-8 lg:px-10">{children}</main></PageTransition>
      </motion.div>

      <AnimatePresence>
        {assistantOpen && <motion.aside initial={{ x: 420, opacity: 0 }} animate={{ x: 0, opacity: 1 }} exit={{ x: 420, opacity: 0 }} transition={reduced ? { duration: 0 } : { type: "spring", stiffness: 260, damping: 29 }} className="fixed inset-y-0 right-0 z-[70] flex w-[min(410px,100vw)] flex-col border-l border-line bg-white shadow-float" aria-label="Agency Grid AI assistant"><AssistantPanel onClose={() => setAssistantOpen(false)} /></motion.aside>}
      </AnimatePresence>

      <AnimatePresence>
        {paletteOpen && <motion.div className="fixed inset-0 z-[90] flex items-start justify-center bg-ink/30 px-4 pt-[12vh] backdrop-blur-[3px]" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onMouseDown={(event) => event.target === event.currentTarget && setPaletteOpen(false)}><motion.div initial={{ y: -10, scale: .98 }} animate={{ y: 0, scale: 1 }} exit={{ y: -8, scale: .98 }} className="w-full max-w-[560px] overflow-hidden rounded-2xl border border-line bg-white shadow-float" role="dialog" aria-modal="true" aria-label="Command palette"><div className="flex items-center gap-3 border-b border-line px-4"><Search size={16} className="text-muted"/><input autoFocus value={searchQuery} onChange={(event) => setSearchQuery(event.target.value)} placeholder="Search pages, actions…" className="h-14 min-w-0 flex-1 bg-transparent text-sm outline-none placeholder:text-muted"/><kbd className="rounded-md border border-line px-2 py-1 text-[9px] text-muted">ESC</kbd></div><p className="px-4 pb-2 pt-4 text-[9px] font-semibold uppercase tracking-[.15em] text-muted">Quick navigation</p><div className="max-h-[50vh] overflow-auto p-2">{filteredCommands.length ? filteredCommands.map((item) => { const Icon = item.icon; return <button key={item.href} onClick={() => { setPaletteOpen(false); setSearchQuery(""); router.push(item.href); }} className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left transition hover:bg-soft"><span className="grid h-8 w-8 place-items-center rounded-lg border border-line"><Icon size={14} /></span><span className="flex-1 text-xs font-medium">{item.label}</span><span className="text-[9px] text-muted">{item.hint}</span></button>; }) : <p className="px-3 py-8 text-center text-xs text-muted">No matching actions. Try “revenue” or “assistant”.</p>}</div><div className="flex items-center justify-between border-t border-line px-4 py-3 text-[9px] text-muted"><span><kbd className="rounded border border-line px-1.5 py-0.5">↵</kbd> to open</span><span>Agency Grid command menu</span></div></motion.div></motion.div>}
      </AnimatePresence>

      <AnimatePresence>
        {upgradeFeature && <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[100] grid place-items-center bg-ink/35 p-5 backdrop-blur-sm" onMouseDown={(event) => event.target === event.currentTarget && setUpgradeFeature(null)}><motion.div initial={{ y: 12, scale: .97 }} animate={{ y: 0, scale: 1 }} exit={{ y: 8, scale: .98 }} className="w-full max-w-sm rounded-3xl border border-line bg-white p-7 shadow-float" role="dialog" aria-modal="true" aria-labelledby="upgrade-title"><span className="grid h-10 w-10 place-items-center rounded-full bg-soft"><LockKeyhole size={16} /></span><p className="eyebrow mt-5 text-muted">A little more intelligence</p><h2 id="upgrade-title" className="mt-2 text-2xl font-semibold tracking-[-.06em]">Unlock {upgradeFeature}</h2><p className="mt-3 text-xs leading-6 text-muted">This capability is available on a higher plan. Compare your options and choose what fits your next move.</p><div className="mt-6 flex gap-2"><Link href="/dashboard/billing" onClick={() => setUpgradeFeature(null)} className="flex-1 rounded-full bg-ink px-4 py-3 text-center text-xs font-semibold text-white transition hover:bg-[#333]">Explore plans</Link><button onClick={() => setUpgradeFeature(null)} className="rounded-full border border-line px-4 py-3 text-xs font-semibold transition hover:bg-soft">Not now</button></div></motion.div></motion.div>}
      </AnimatePresence>
    </div>
  );
}

function Notification({ title, body }: { title: string; body: string }) {
  return <div className="flex gap-3"><span className="mt-1 grid h-7 w-7 shrink-0 place-items-center rounded-lg bg-soft"><AlertTriangle size={13} /></span><div><p className="text-[10px] font-semibold">{title}</p><p className="mt-1 text-[9px] leading-4 text-muted">{body}</p></div></div>;
}

function AssistantPanel({ onClose }: { onClose: () => void }) {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<{ role: "user" | "assistant"; text: string }[]>([
    { role: "assistant", text: "I’m AgencyGrid AI. Ask me a question, and I’ll work from the information you provide and tell you when more business data is needed." },
  ]);
  const send = async (event?: FormEvent) => {
    event?.preventDefault();
    if (!message.trim() || loading) return;
    const prompt = message.trim();
    setMessages((current) => [...current, { role: "user", text: prompt }]);
    setMessage("");
    setLoading(true);
    try {
      const history = [...messages, { role: "user" as const, text: prompt }].slice(-30).map((item) => ({ role: item.role, content: item.text }));
      const response = await fetch("/api/ai/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: history }) });
      const data = await response.json() as { answer?: string; error?: string; detail?: string };
      if (!response.ok) throw new Error(data.detail ?? data.error ?? "The assistant could not complete that request.");
      setMessages((current) => [...current, { role: "assistant", text: data.answer ?? "The provider returned an empty response." }]);
    } catch (error) {
      setMessages((current) => [...current, { role: "assistant", text: error instanceof Error ? error.message : "The assistant is unavailable. Please try again." }]);
    } finally { setLoading(false); }
  };
  return <>
    <div className="flex h-[68px] items-center justify-between border-b border-line px-5"><div className="flex items-center gap-3"><span className="grid h-9 w-9 place-items-center rounded-xl bg-ink text-white"><Sparkles size={16} /></span><span><span className="block text-xs font-semibold">Agency Grid assistant</span><span className="mt-0.5 block text-[9px] text-muted">Your business, in context</span></span></div><button onClick={onClose} aria-label="Close assistant" className="grid h-8 w-8 place-items-center rounded-lg transition hover:bg-soft"><X size={15} /></button></div>
    <div className="flex-1 space-y-4 overflow-y-auto p-4">{messages.map((item, index) => <div key={`${item.role}-${index}`} className={cn("flex gap-2.5", item.role === "user" && "justify-end")}>
      {item.role === "assistant" && <span className="mt-1 grid h-7 w-7 shrink-0 place-items-center rounded-lg border border-line"><Sparkles size={13} /></span>}
      <div className={cn("max-w-[85%] rounded-2xl px-3.5 py-3 text-[11px] leading-5", item.role === "user" ? "rounded-br-sm bg-ink text-white" : "rounded-bl-sm bg-soft text-ink")}>{item.text}</div>
    </div>)}{loading && <div className="ml-9 flex gap-1 py-3">{[0, 1, 2].map((item) => <motion.i key={item} className="h-1.5 w-1.5 rounded-full bg-[#777]" animate={{ y: [0, -4, 0], opacity: [.4, 1, .4] }} transition={{ duration: .7, delay: item * .12, repeat: Infinity }} />)}</div>}</div>
    <div className="border-t border-line p-4"><div className="mb-3 flex flex-wrap gap-1.5">{["Revenue this week?", "Restock priorities", "Customer trends"].map((prompt) => <button key={prompt} onClick={() => { setMessage(prompt); }} className="rounded-full border border-line px-2.5 py-1.5 text-[9px] text-muted transition hover:border-ink hover:text-ink">{prompt}</button>)}</div><form onSubmit={(event) => void send(event)} className="flex items-center gap-2 rounded-xl border border-line p-1.5 pl-3"><input value={message} onChange={(event) => setMessage(event.target.value)} placeholder="Ask about your business…" aria-label="Message the Agency Grid assistant" className="h-9 min-w-0 flex-1 bg-transparent text-[11px] outline-none" /><button type="submit" disabled={loading} aria-label="Send message" className="grid h-9 w-9 place-items-center rounded-lg bg-ink text-white transition hover:bg-[#333] disabled:opacity-50"><ArrowUpRight size={14} /></button></form><p className="mt-2 text-center text-[8px] text-muted">AI can make mistakes. Verify important decisions.</p></div>
  </>;
}

function getInitials(name: string) { return name.split(/\s+/).slice(0, 2).map((part) => part[0]?.toUpperCase() ?? "").join(""); }
function getCurrentPageLabel(pathname: string) {
  if (pathname === "/dashboard") return "Overview";
  const item = groups.flatMap((group) => group.items).find((nav) => nav.href === pathname);
  return item?.label ?? pathname.split("/").filter(Boolean).at(-1)?.replaceAll("-", " ").replace(/\b\w/g, (letter) => letter.toUpperCase()) ?? "Workspace";
}
