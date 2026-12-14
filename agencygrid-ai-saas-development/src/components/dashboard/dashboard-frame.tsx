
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
  { label: "Integrations", href: "/dashboard/integrations", icon: Settings2, group: "MANAGE" },
  { label: "Team management", href: "/dashboard/team", icon: BriefcaseBusiness, group: "MANAGE" },
  { label: "Settings", href: "/dashboard/settings", icon: Settings2, group: "MANAGE" },
];

export function DashboardFrame({
  children,
}: Readonly<{ children: ReactNode }>) {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);

  const groups = [...new Set(navigation.map((item) => item.group))];

  return (
    <div className="min-h-screen bg-background text-foreground">
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex flex-col border-r bg-card transition-all duration-200 ${
          collapsed ? "w-[76px]" : "w-72"
        } ${
          mobileOpen ? "translate-x-0" : "-translate-x-full"
        } md:translate-x-0`}
      >
        <div className="flex h-16 items-center justify-between border-b px-5">
          <Link href="/dashboard" className="flex items-center gap-3">
            <BrandMark />
            {!collapsed && (
              <span className="font-semibold tracking-tight">AgencyGrid</span>
            )}
          </Link>
          <button
            type="button"
            onClick={() => setMobileOpen(false)}
            className="md:hidden"
            aria-label="Close sidebar"
          >
            <X size={19} />
          </button>
        </div>

        {!collapsed && (
          <div className="border-b px-5 py-4">
            <p className="text-xs font-medium text-muted-foreground">
              WORKSPACE
            </p>
            <button
              type="button"
              className="mt-2 flex w-full items-center justify-between rounded-lg border p-3 text-sm"
            >
              <span className="flex items-center gap-2">
                <BriefcaseBusiness size={16} />
                My Workspace
              </span>
              <ChevronDown size={15} />
            </button>
          </div>
        )}

        <nav className="flex-1 space-y-6 overflow-y-auto px-3 py-5">
          {groups.map((group) => (
            <div key={group}>
              {!collapsed && (
                <p className="mb-2 px-3 text-[10px] font-semibold tracking-widest text-muted-foreground">
                  {group}
                </p>
              )}

              <div className="space-y-1">
                {navigation
                  .filter((item) => item.group === group)
                  .map((item) => {
                    const Icon = item.icon;
                    const active = pathname === item.href;

                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        title={collapsed ? item.label : undefined}
                        onClick={() => setMobileOpen(false)}
                        className={`flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors ${
                          active
                            ? "bg-primary text-primary-foreground"
                            : "text-muted-foreground hover:bg-muted hover:text-foreground"
                        }`}
                      >
                        <Icon size={18} />
                        {!collapsed && <span>{item.label}</span>}
                      </Link>
                    );
                  })}
              </div>
            </div>
          ))}
        </nav>

        <div className="border-t p-4">
          <div className="flex items-center justify-between gap-2">
            {!collapsed && <ThemeToggle />}
            <button
              type="button"
              onClick={() => setCollapsed(!collapsed)}
              className="hidden rounded-lg p-2 text-muted-foreground hover:bg-muted md:block"
              aria-label="Toggle sidebar width"
            >
              <PanelLeftClose size={18} />
            </button>
          </div>
          <div className="mt-3">
            <LogoutButton />
          </div>
        </div>
      </aside>

      {mobileOpen && (
        <button
          type="button"
          aria-label="Close sidebar overlay"
          onClick={() => setMobileOpen(false)}
          className="fixed inset-0 z-40 bg-black/40 md:hidden"
        />
      )}

      <div
        className={`min-h-screen transition-all ${
          collapsed ? "md:pl-[76px]" : "md:pl-72"
        }`}
      >
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b bg-background/90 px-5 backdrop-blur">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="rounded-lg p-2 hover:bg-muted md:hidden"
              aria-label="Open sidebar"
            >
              <Menu size={20} />
            </button>
            <div>
              <p className="text-sm font-semibold">
                AI Commerce Dashboard
              </p>
              <p className="text-xs text-muted-foreground">
                Intelligent business management
              </p>
            </div>
          </div>

          <ThemeToggle />
        </header>

        <main className="mx-auto w-full max-w-[1600px] p-5 md:p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
