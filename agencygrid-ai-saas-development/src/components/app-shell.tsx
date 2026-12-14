
"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import type { LucideIcon } from "lucide-react";
import {
  Activity,
  ArrowDown,
  Bell,
  Blocks,
  Bot,
  BrainCircuit,
  Boxes,
  BriefcaseBusiness,
  ChartNoAxesCombined,
  Check,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  CreditCard,
  FileBarChart,
  Landmark,
  LayoutDashboard,
  ListChecks,
  LockKeyhole,
  LogOut,
  Megaphone,
  Menu,
  MessageSquareText,
  MoreHorizontal,
  MessagesSquare,
  Moon,
  MousePointerClick,
  Package,
  Palette,
  PlugZap,
  ScanSearch,
  Search,
  Settings2,
  ShoppingCart,
  Sparkles,
  Store,
  Sun,
  Tags,
  UserRound,
  UserRoundCog,
  UsersRound,
  WandSparkles,
  Workflow,
  X,
} from "lucide-react";
import { AdminView } from "@/components/views/admin-view";
import { AnalyticsView } from "@/components/views/analytics-view";
import { AssistantView } from "@/components/views/assistant-view";
import { DashboardView } from "@/components/views/dashboard-view";
import { IntelligenceView } from "@/components/views/intelligence-view";
import { OperationsView } from "@/components/views/operations-view";
import { IconButton, SelectField } from "@/components/ui";
import { navigationGroups, pageMeta, rangeOptions, stores, type PageId, type RangeOption } from "@/lib/mock-data";
import { createSupabaseBrowserClient } from "@/lib/supabase/client";

const iconMap: Record<string, LucideIcon> = {
  LayoutDashboard,
  Sparkles,
  ChartNoAxesCombined,
  Package,
  UsersRound,
  Landmark,
  Megaphone,
  ShoppingCart,
  MousePointerClick,
  Boxes,
  Store,
  WandSparkles,
  FileBarChart,
  Bell,
  UserRoundCog,
  Settings2,
  BrainCircuit,
  Bot,
  Workflow,
  ScanSearch,
  Tags,
  ListChecks,
  MessagesSquare,
  PlugZap,
  Blocks,
  Palette,
  CreditCard,
};

const analyticsPages = new Set<PageId>(["revenue", "products", "customers", "financial", "marketing", "sales", "behavior"]);
const operationsPages = new Set<PageId>(["inventory", "stores", "forecasting", "reports"]);
const intelligencePages = new Set<PageId>(["business-manager", "agents", "workflows", "simulator", "competitors", "pricing", "inventory-ai", "action-center", "collaboration", "ai-integrations"]);
const adminPages = new Set<PageId>(["team", "settings", "notifications", "integrations", "white-label", "billing"]);

export function AppShell() {
  const [activePage, setActivePage] = useState<PageId>("dashboard");
  const [range, setRange] = useState<RangeOption>("Last 30 days");
  const [currency, setCurrency] = useState("USD");
  const [store, setStore] = useState("All stores");
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [expandedGroups, setExpandedGroups] = useState<Record<string, boolean>>({ OVERVIEW: true, ANALYTICS: true, OPERATIONS: true, INTELLIGENCE: true, ADMINISTRATION: true, ADVANCED: false, PLATFORM: false });
  const [search, setSearch] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const [toast, setToast] = useState("");
  const searchRef = useRef<HTMLInputElement>(null);
  const searchContainerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const savedTheme = window.localStorage.getItem("northstar-theme");
    if (savedTheme === "dark" || savedTheme === "light") setTheme(savedTheme);
    const keyboard = (event: KeyboardEvent) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        searchRef.current?.focus();
        setSearchOpen(true);
      }
      if (event.key === "Escape") {
        setSearchOpen(false);
        setAccountOpen(false);
      }
    };
    window.addEventListener("keydown", keyboard);
    return () => window.removeEventListener("keydown", keyboard);
  }, []);

  useEffect(() => {
    window.localStorage.setItem("northstar-theme", theme);
  }, [theme]);

  useEffect(() => {
    const dismissSearch = (event: MouseEvent) => {
      if (searchContainerRef.current && !searchContainerRef.current.contains(event.target as Node)) setSearchOpen(false);
    };
    document.addEventListener("mousedown", dismissSearch);
    return () => document.removeEventListener("mousedown", dismissSearch);
  }, []);

  const showToast = (message: string) => {
    setToast(message);
    window.setTimeout(() => setToast((current) => current === message ? "" : current), 3200);
  };

  // Sign out the authenticated Supabase user.
  const handleSignOut = async () => {
    const supabase = createSupabaseBrowserClient();

    if (!supabase) {
      showToast("Supabase is not configured.");
      return;
    }

    const { error } = await supabase.auth.signOut();

    if (error) {
      showToast("Sign out failed. Please try again.");
      return;
    }

    window.location.href = "/signin";
  };

  const navigate = (page: PageId) => {
    setActivePage(page);
    setMobileOpen(false);
    setSearchOpen(false);
    setSearch("");
    setAccountOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const currentNav = useMemo(() => navigationGroups.flatMap((group) => group.items).find((item) => item.id === activePage), [activePage]);
  const filteredNavigation = useMemo(() => {
    const needle = search.trim().toLowerCase();
    if (!needle) return [];
    return navigationGroups.flatMap((group) => group.items.filter((item) => item.label.toLowerCase().includes(needle) || group.label.toLowerCase().includes(needle)).map((item) => ({ ...item, group: group.label })));
  }, [search]);

  const commonProps = { range, currency, store, onRangeChange: setRange, onCurrencyChange: setCurrency, onStoreChange: setStore, onNavigate: navigate, onToast: showToast };

  return (
    <div className={`app-shell ${theme === "dark" ? "theme-dark" : ""}`}>
      <div className={`mobile-sidebar-backdrop ${mobileOpen ? "visible" : ""}`} onClick={() => setMobileOpen(false)} />
      <aside className={`sidebar ${mobileOpen ? "sidebar-mobile-open" : ""}`} aria-label="Main navigation">
        <div className="sidebar-top">
          <button className="brand-lockup" type="button" onClick={() => navigate("dashboard")} aria-label="Northstar Intelligence home">
            <span className="brand-symbol"><span /><span /><span /><span /></span>
            <span className="brand-wordmark">northstar<span>.</span></span>
          </button>
          <button className="sidebar-collapse" type="button" title="Collapse navigation" onClick={() => showToast("Sidebar collapse is available on smaller screens")}><ChevronLeft size={15} /></button>
        </div>
        <button className="workspace-switcher" type="button" onClick={() => setAccountOpen(!accountOpen)}>
          <span className="workspace-avatar">N</span><span className="workspace-switcher-copy"><strong>Northstar Supply</strong><small>Business workspace</small></span><ChevronDown size={14} />
        </button>
        <div className="sidebar-scroll">
          <nav className="sidebar-navigation">
            {navigationGroups.map((group) => (
              <section className="nav-group" key={group.label}>
                <button className="nav-group-heading" type="button" onClick={() => setExpandedGroups((current) => ({ ...current, [group.label]: !current[group.label] }))} aria-expanded={expandedGroups[group.label]}>
                  <span>{group.label}</span><ChevronDown className={expandedGroups[group.label] ? "expanded" : ""} size={12} />
                </button>
                {expandedGroups[group.label] && <div className="nav-group-items">{group.items.map((item) => {
                  const Icon = iconMap[item.icon] ?? CircleHelp;
                  return <button type="button" key={item.id} className={`nav-item ${activePage === item.id ? "active" : ""}`} onClick={() => navigate(item.id)} aria-current={activePage === item.id ? "page" : undefined}>
                    <Icon size={16} strokeWidth={activePage === item.id ? 2 : 1.8} /><span>{item.label}</span>{item.badge && <span className={`nav-badge ${item.badge === "AI" ? "nav-badge-ai" : ""}`}>{item.badge}</span>}
                  </button>;
                })}</div>}
              </section>
            ))}
          </nav>
        </div>
        <div className="sidebar-upgrade"><div className="upgrade-glow"><Sparkles size={15} /></div><div><strong>Make more room for growth</strong><span>Explore your business plan</span><button type="button" onClick={() => navigate("billing")}>View plan <ChevronRight size={12} /></button></div></div>
        <button className="sidebar-profile" type="button" onClick={() => setAccountOpen(!accountOpen)}>
          <span className="profile-avatar">OL<span className="profile-online" /></span><span className="profile-details"><strong>Olivia Lane</strong><small>Owner</small></span><MoreHorizontal size={16} />
        </button>
        {accountOpen && <div className="sidebar-account-menu"><div className="account-menu-heading"><span className="profile-avatar small">OL</span><span><strong>Olivia Lane</strong><small>olivia@northstarsupply.co</small></span></div><button type="button" onClick={() => navigate("settings")}><UserRound size={14} /> Personal profile <span>⌘ P</span></button><button type="button" onClick={() => navigate("settings")}><Settings2 size={14} /> Workspace settings</button><button type="button" onClick={() => navigate("billing")}><CreditCard size={14} /> Subscription & billing</button><div className="account-menu-divider" /><button type="button" onClick={handleSignOut}><LogOut size={14} /> Sign out</button></div>}
      </aside>

      <div className="shell-main">
        <header className="topbar">
          <div className="topbar-left"><button type="button" className="mobile-menu-button" aria-label="Open navigation" onClick={() => setMobileOpen(true)}><Menu size={19} /></button><div className="breadcrumb"><span>Northstar</span><ChevronRight size={13} /><span>{currentNav ? navigationGroups.find((group) => group.items.some((item) => item.id === activePage))?.label.toLowerCase().replace(/^./, (letter) => letter.toUpperCase()) : "Workspace"}</span><ChevronRight size={13} /><strong>{currentNav?.label ?? pageMeta[activePage].title}</strong></div></div>
          <div className="topbar-center" ref={searchContainerRef}>
            <label className={`global-search ${searchOpen ? "focused" : ""}`}><Search size={15} /><input ref={searchRef} value={search} onFocus={() => setSearchOpen(true)} onChange={(event) => { setSearch(event.target.value); setSearchOpen(true); }} placeholder="Search anything…" /><kbd>⌘ K</kbd></label>
            {searchOpen && search.trim() && <div className="global-search-results"><div className="search-results-heading">WORKSPACES <span>{filteredNavigation.length} results</span></div>{filteredNavigation.slice(0, 8).map((item) => { const Icon = iconMap[item.icon] ?? CircleHelp; return <button type="button" key={item.id} onClick={() => navigate(item.id)}><span className="search-result-icon"><Icon size={15} /></span><span><strong>{item.label}</strong><small>{item.group}</small></span><kbd>↵</kbd></button>; })}{filteredNavigation.length === 0 && <div className="search-no-results">No workspaces match “{search}”.</div>}</div>}
          </div>
          <div className="topbar-actions">
            <div className="topbar-store-picker"><span className="store-picker-mark">{store === "All stores" ? "↗" : store.split(" ")[1]?.[0] ?? "N"}</span><SelectField value={store} onChange={(event) => setStore(event.target.value)} aria-label="Select store">{stores.map((item) => <option key={item.name}>{item.name}</option>)}</SelectField><ChevronDown className="store-picker-chevron" size={12} /></div>
            <span className="topbar-action-divider" />
            <IconButton label="Help and support" onClick={() => showToast("Help centre opened") }><CircleHelp size={17} /></IconButton>
            <IconButton label="Notifications" className="notification-trigger" onClick={() => navigate("notifications")}><Bell size={17} /><span className="notification-indicator">4</span></IconButton>
            <IconButton label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"} onClick={() => { const next = theme === "dark" ? "light" : "dark"; setTheme(next); showToast(`${next === "dark" ? "Dark" : "Light"} theme enabled`); }}>{theme === "dark" ? <Sun size={16} /> : <Moon size={16} />}</IconButton>
            <button className="topbar-user-button" type="button" aria-label="Open profile menu" onClick={() => setAccountOpen(!accountOpen)}>OL</button>
          </div>
        </header>

        <main className="workspace-main" id="main-content">
          <div className="workspace-route" key={activePage}>
            {activePage === "dashboard" && <DashboardView {...commonProps} />}
            {activePage === "assistant" && <div className="assistant-page-wrap"><div className="assistant-page-heading"><div><p className="eyebrow">YOUR BUSINESS ANALYST</p><h1>AI business assistant</h1><p>Ask questions about your business and get answers grounded in your workspace data.</p></div><div className="assistant-page-status"><span className="sample-status-dot" /> Sample data mode</div></div><AssistantView onToast={showToast} onNavigate={navigate} /></div>}
            {analyticsPages.has(activePage) && <AnalyticsView {...commonProps} page={activePage as "revenue" | "products" | "customers" | "financial" | "marketing" | "sales" | "behavior"} />}
            {operationsPages.has(activePage) && <OperationsView {...commonProps} page={activePage as "inventory" | "stores" | "forecasting" | "reports"} />}
            {intelligencePages.has(activePage) && <IntelligenceView {...commonProps} page={activePage as "business-manager" | "agents" | "workflows" | "simulator" | "competitors" | "pricing" | "inventory-ai" | "action-center" | "collaboration" | "ai-integrations"} />}
            {adminPages.has(activePage) && <AdminView {...commonProps} page={activePage as "team" | "settings" | "notifications" | "integrations" | "white-label" | "billing"} />}
          </div>
          <footer className="workspace-footer"><span>© 2025 Northstar Intelligence</span><span><span className="footer-status-dot" /> Workspace operational</span><button type="button" onClick={() => showToast("Data handling and privacy information opened")}>Privacy & data</button><button type="button" onClick={() => showToast("Help centre opened")}>Help centre</button></footer>
        </main>
      </div>
      {mobileOpen && <button type="button" aria-label="Close navigation" className="mobile-sidebar-close" onClick={() => setMobileOpen(false)}><X size={16} /></button>}
      {toast && <div className="toast-message" role="status"><span className="toast-check"><Check size={13} /></span><span>{toast}</span><button type="button" aria-label="Dismiss notification" onClick={() => setToast("")}><X size={14} /></button></div>}
    </div>
  );
}
