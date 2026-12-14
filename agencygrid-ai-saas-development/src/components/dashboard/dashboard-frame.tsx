"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import {
  Activity,
  BarChart3,
  Boxes,
  BrainCircuit,
  BriefcaseBusiness,
  ChevronDown,
  CircleDollarSign,
  ClipboardList,
  Command,
  FileChartColumnIncreasing,
  Gauge,
  Lightbulb,
  Menu,
  PackageSearch,
  PanelLeftClose,
  Settings2,
  ShoppingBag,
  UsersRound,
  X,
} from "lucide-react";
import { BrandMark } from "@/components/brand-mark";
import { LogoutButton } from "@/components/auth/logout-button";
import { ThemeToggle } from "@/components/dashboard/theme-toggle";

const navigation = [
  { label: "Overview", href: "/dashboard", icon: Gauge, group: "WORKSPACE" },
  { label: "Analytics", href: "/dashboard/analytics", icon: BarChart3, group: "WORKSPACE" },
  { label: "Financial intelligence", href: "/dashboard/finance", icon: CircleDollarSign, group: "WORKSPACE" },
  { label: "Inventory", href: "/dashboard/inventory", icon: Boxes, group: "COMMERCE" },
  { label: "Products", href: "/dashboard/products", icon: PackageSearch, group: "COMMERCE" },
  { label: "Orders", href: "/dashboard/orders", icon: ShoppingBag, group: "COMMERCE" },
  { label: "Customers", href: "/dashboard/customers", icon: UsersRound, group: "COMMERCE" },
  { label: "AI Assistant", href: "/dashboard/ai", icon: BrainCircuit, group: "INTELLIGENCE" },
  { label: "AI Recommendations", href: "/dashboard/recommendations", icon: Lightbulb, group: "INTELLIGENCE" },
  { label: "Forecasting", href: "/dashboard/forecasting", icon: Activity, group: "INTELLIGENCE" },
  { label: "Reports", href: "/dashboard/reports", icon: FileChartColumnIncreasing, group: "MANAGE" },
  { label: "Integrations", href: "/dashboard/integrations", icon: Command, group: "MANAGE" },
  { label: "Team management", href: "/dashboard/team", icon: BriefcaseBusiness, group: "MANAGE" },
  { label: "Settings", href: "/dashboard/settings", icon: Settings2, group: "MANAGE" },
];

export function DashboardFrame({
  children,
  userName,
  userEmail,
  workspaceName,
  workspaceType,
}: {
  children: ReactNode;
  userName: string;
  userEmail: string;
  workspaceName: string;
  workspaceType: "business" | "agency";
}) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const label = navigation.find((item) => item.href === pathname)?.label ?? "Workspace";
  const grouped = navigation.reduce<Record<string, typeof navigation>>((groups, item) => {
    groups[item.group] ??= [];
    groups[item.group].push(item);
    return groups;
  }, {});
  const initials = userName.trim().split(/\s+/).slice(0, 2).map((word) => word[0]?.toUpperCase()).join("") || "AG";

  function closeMobile() {
    setMobileOpen(false);
  }

  return (
    <div className="dashboard-app min-h-screen">
      {mobileOpen && <button className="dashboard-mobile-scrim" type="button" aria-label="Close navigation" onClick={closeMobile} />}
      <aside className={`dashboard-sidebar ${mobileOpen ? "dashboard-sidebar-open" : ""}`} aria-label="Workspace navigation">
        <Link href="/dashboard" className="sidebar-brand" onClick={closeMobile}>
          <BrandMark size={31} /><span className="font-display text-[16px] font-semibold tracking-tight text-white">AgencyGrid</span>
          <PanelLeftClose size={16} className="ml-auto hidden text-slate-600 lg:block" />
        </Link>
        <div className="workspace-switcher">
          <span className="workspace-avatar">{workspaceType === "agency" ? "A" : workspaceName.slice(0, 1).toUpperCase()}</span>
          <span className="min-w-0 flex-1"><span className="block truncate text-xs font-medium text-slate-200">{workspaceName}</span><span className="mt-1 block text-[10px] capitalize text-slate-500">{workspaceType} workspace</span></span>
          <ChevronDown size={14} className="text-slate-500" />
        </div>
        <nav className="dashboard-nav">
          {Object.entries(grouped).map(([group, items]) => <div key={group} className="sidebar-group">
            <p className="sidebar-group-label">{group}</p>
            {items.map(({ label: itemLabel, href, icon: Icon }) => {
              const isActive = href === "/dashboard" ? pathname === href : pathname === href || pathname.startsWith(`${href}/`);
              return <Link key={href} href={href} onClick={closeMobile} className={`sidebar-link ${isActive ? "sidebar-link-active" : ""}`} aria-current={isActive ? "page" : undefined}><Icon size={17} strokeWidth={1.8} /><span>{itemLabel}</span></Link>;
            })}
          </div>)}
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-support-note"><span className="grid h-7 w-7 place-items-center rounded-lg bg-cyan-300/10 text-cyan-200"><ClipboardList size={14} /></span><span><span className="block text-[11px] font-medium text-slate-300">Need a data source?</span><Link href="/dashboard/integrations" className="mt-1 block text-[10px] text-cyan-300 hover:text-white">Review integrations <span aria-hidden="true">→</span></Link></span></div>
          <div className="sidebar-user"><span className="user-avatar">{initials}</span><span className="min-w-0 flex-1"><span className="block truncate text-xs font-medium text-slate-200">{userName}</span><span className="mt-0.5 block truncate text-[10px] text-slate-500">{userEmail}</span></span><LogoutButton compact /></div>
        </div>
      </aside>
      <div className="dashboard-main">
        <header className="dashboard-topbar">
          <div className="flex items-center gap-3">
            <button type="button" className="dashboard-menu-button" onClick={() => setMobileOpen((open) => !open)} aria-label={mobileOpen ? "Close menu" : "Open menu"} aria-expanded={mobileOpen}>{mobileOpen ? <X size={19} /> : <Menu size={19} />}</button>
            <div className="hidden items-center gap-2 text-xs text-slate-500 sm:flex"><span>{workspaceName}</span><span className="text-slate-700">/</span><span className="text-slate-200">{label}</span></div>
            <span className="font-display text-sm font-semibold text-white sm:hidden">{label}</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="hidden rounded-full border border-white/[.08] bg-white/[.02] px-2.5 py-1.5 text-[10px] text-slate-500 md:inline-flex">Data shown from connected records only</span>
            <ThemeToggle />
            <Link href="/dashboard/settings" className="user-avatar user-avatar-top" aria-label={`Open settings for ${userName}`}>{initials}</Link>
          </div>
        </header>
        <main className="dashboard-content">{children}</main>
      </div>
    </div>
  );
}
