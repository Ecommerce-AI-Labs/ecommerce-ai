"use client";

import dynamic from "next/dynamic";
import Link from "next/link";
import { useEffect, useRef, useState, type CSSProperties, type PointerEvent as ReactPointerEvent, type ReactNode } from "react";
import { AnimatePresence, MotionConfig, motion, useReducedMotion } from "motion/react";
import Lenis from "lenis";
import "lenis/dist/lenis.css";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { useGSAP } from "@gsap/react";
import {
  Activity,
  ArrowDown,
  ArrowRight,
  ArrowUpRight,
  BarChart3,
  Boxes,
  BrainCircuit,
  Check,
  ChevronDown,
  CircleDollarSign,
  Command,
  Gauge,
  Layers3,
  Menu,
  MousePointer2,
  PackageSearch,
  Play,
  Radio,
  ShieldCheck,
  Sparkles,
  X,
  Zap,
} from "lucide-react";
import { BrandMark } from "@/components/brand-mark";
import { ContactForm } from "@/components/marketing/contact-form";
import { agencyPlans, individualPlans, pricingDisclosure } from "@/lib/pricing";

const APP_URL = process.env.NEXT_PUBLIC_APP_URL || "http://localhost:3001";

const HeroScene = dynamic(() => import("@/components/marketing/hero-scene").then((module) => module.HeroScene), { ssr: false });

gsap.registerPlugin(ScrollTrigger, useGSAP);

const navigation = [
  { label: "Home", href: "#home" },
  { label: "Features", href: "#features" },
  { label: "Solutions", href: "#solutions" },
  { label: "Pricing", href: "#pricing" },
  { label: "About", href: "#about" },
  { label: "Contact", href: "#contact" },
];

function MagneticLink({ href, variant = "primary", children, className = "", onClick }: { href: string; variant?: "primary" | "secondary"; children: ReactNode; className?: string; onClick?: () => void }) {
  const reduceMotion = useReducedMotion();
  function magnet(event: ReactPointerEvent<HTMLAnchorElement>) {
    const anchor = event.currentTarget;
    if (event.pointerType !== "mouse" || reduceMotion) return;
    const rect = anchor.getBoundingClientRect();
    const x = (event.clientX - rect.left - rect.width / 2) * 0.065;
    const y = (event.clientY - rect.top - rect.height / 2) * 0.08;
    anchor.style.transform = `translate3d(${x}px, ${y}px, 0)`;
  }
  return <motion.a href={href} onClick={onClick} onPointerMove={magnet} onPointerLeave={(event) => { event.currentTarget.style.transform = "translate3d(0,0,0)"; }} whileHover={reduceMotion ? undefined : { scale: 1.025 }} whileTap={reduceMotion ? undefined : { scale: .98 }} className={`magnetic-link magnetic-${variant} ${className}`}>{children}</motion.a>;
}

function SectionLabel({ children, light = false }: { children: ReactNode; light?: boolean }) {
  return <p className={`section-label ${light ? "section-label-light" : ""}`}><span aria-hidden="true" />{children}</p>;
}

function DashboardPreview({ showcase = false }: { showcase?: boolean }) {
  return <div className={`demo-dashboard ${showcase ? "demo-dashboard-showcase" : ""}`}>
    <div className="demo-dashboard-top"><div className="flex items-center gap-2"><BrandMark size={24} /><span className="text-[11px] font-semibold text-slate-200">AgencyGrid</span></div><span className="demo-data-label">DEMONSTRATION DATA</span><span className="demo-avatar">AG</span></div>
    <div className="demo-dashboard-body">
      <aside className="demo-sidebar"><span className="demo-side-active"><Gauge size={12} />Overview</span><span><BarChart3 size={12} />Analytics</span><span><Boxes size={12} />Inventory</span><span><CircleDollarSign size={12} />Finance</span><span><BrainCircuit size={12} />AI insights</span></aside>
      <div className="demo-content">
        <div className="demo-content-heading"><div><span className="demo-eyebrow">WORKSPACE OVERVIEW · PREVIEW</span><h3>{showcase ? "A clearer view of your business." : "Good morning, Alex."}</h3></div><span className="demo-period">Last 30 days <ChevronDown size={10} /></span></div>
        <div className="demo-metrics"><div><span>Recorded revenue</span><strong>$284,560</strong><small className="demo-positive">↑ 8.4% vs previous</small></div><div><span>Orders</span><strong>1,286</strong><small>Illustrative</small></div><div><span>Average order</span><strong>$221</strong><small>Illustrative</small></div></div>
        <div className="demo-dashboard-grid"><div className="demo-chart-card"><div className="demo-chart-heading"><span>Revenue trend</span><span>DEMO</span></div><svg viewBox="0 0 470 128" role="img" aria-label="Illustrative demonstration chart"><defs><linearGradient id="demoChartFill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#68e0ce" stopOpacity=".23"/><stop offset="1" stopColor="#68e0ce" stopOpacity="0"/></linearGradient></defs><path d="M0 101 C32 89 39 97 69 79 S115 68 142 74 S183 45 220 60 S270 67 302 46 S344 40 370 49 S420 22 470 29 V128 H0Z" fill="url(#demoChartFill)"/><path className="demo-chart-stroke" d="M0 101 C32 89 39 97 69 79 S115 68 142 74 S183 45 220 60 S270 67 302 46 S344 40 370 49 S420 22 470 29" fill="none" stroke="#68e0ce" strokeWidth="2" strokeLinecap="round"/></svg><div className="demo-chart-labels"><span>01</span><span>08</span><span>15</span><span>22</span><span>30</span></div></div><div className="demo-inventory-card"><div className="demo-chart-heading"><span>Inventory health</span><Boxes size={13}/></div><div className="demo-stock-row"><span>In stock</span><span>76%</span></div><div className="demo-stock-bar"><i style={{ width: "76%" }}/></div><div className="demo-stock-row"><span>Low stock</span><span>18%</span></div><div className="demo-stock-bar demo-stock-bar-warn"><i style={{ width: "18%" }}/></div><div className="demo-stock-row"><span>Out of stock</span><span>6%</span></div><div className="demo-stock-bar demo-stock-bar-out"><i style={{ width: "6%" }}/></div></div></div>
        <div className="demo-ai-note"><span><Sparkles size={13}/></span><div><strong>AI insight · illustrative</strong><p>A connected workspace can surface a grounded summary from your own records.</p></div><ArrowUpRight size={13}/></div>
      </div>
    </div>
    <div className="demo-dashboard-reflection" aria-hidden="true"/>
  </div>;
}

function FeatureCard({ number, title, description, kind, label }: { number: string; title: string; description: string; kind: "analytics" | "stock" | "profit" | "alerts"; label: string }) {
  return <article className="feature-card">
    <div className={`feature-visual feature-visual-${kind}`} aria-hidden="true">
      {kind === "analytics" && <><div className="mini-bars">{[34, 56, 42, 72, 49, 84, 63, 95, 68, 82].map((height, index) => <i key={index} style={{ height: `${height}%`, "--bar-index": index } as CSSProperties}/>)}</div><span className="mini-visual-tag">CONNECTED SIGNALS</span></>}
      {kind === "stock" && <><div className="mini-stock-boxes"><i/><i/><i/><i/><i/><i/><i/><i/><i/></div><div className="mini-restock-line"><span/><span>REORDER POINT</span></div><span className="mini-visual-tag">STOCK MOVEMENT</span></>}
      {kind === "profit" && <><div className="mini-waterfall"><i/><i/><i/><i/><i/><i/></div><span className="mini-waterfall-axis">Revenue <b>−</b> direct cost <b>−</b> overhead</span><span className="mini-visual-tag">TRANSPARENT INPUTS</span></>}
      {kind === "alerts" && <><div className="mini-alert"><span className="alert-pulse"/><span><b>Stock threshold reached</b><small>Review before the next sale</small></span><ArrowUpRight size={14}/></div><div className="mini-alert mini-alert-muted"><span className="mini-alert-dot"/><span><b>Margin change detected</b><small>Compare cost and price records</small></span></div><span className="mini-visual-tag">ACTIONABLE SIGNALS</span></>}
    </div>
    <div className="feature-card-meta"><span>{number}</span><span>{label}</span></div>
    <h3 className="font-display mt-4 text-xl font-semibold tracking-tight text-white">{title}</h3>
    <p className="mt-3 max-w-[380px] text-sm leading-6 text-slate-400">{description}</p>
  </article>;
}

function PricingCard({ plan, agency = false, index = 0 }: { plan: (typeof individualPlans)[number] | (typeof agencyPlans)[number]; agency?: boolean; index?: number }) {
  const reduceMotion = useReducedMotion();
  function spotlight(event: ReactPointerEvent<HTMLElement>) {
    if (event.pointerType !== "mouse" || reduceMotion) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const rx = ((y / rect.height) - 0.5) * -4.3;
    const ry = ((x / rect.width) - 0.5) * 4.3;
    event.currentTarget.style.setProperty("--spot-x", `${x}px`);
    event.currentTarget.style.setProperty("--spot-y", `${y}px`);
    event.currentTarget.style.transform = `perspective(1000px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-3px)`;
  }
  const salesOnly = "salesOnly" in plan && plan.salesOnly;
  const featured = "featured" in plan && plan.featured;
  return <motion.article onPointerMove={spotlight} onPointerLeave={(event) => { event.currentTarget.style.transform = "perspective(1000px) rotateX(0) rotateY(0)"; }} initial={false} whileHover={reduceMotion ? undefined : { y: -4 }} transition={{ duration: .22 }} className={`pricing-card ${featured ? "pricing-card-featured" : ""}`}>
    <div className="pricing-card-glow" aria-hidden="true"/>
    <div className="relative z-10"><div className="flex items-center justify-between gap-2"><h3 className="font-display text-lg font-semibold text-white">{plan.name}</h3>{featured && <span className="recommended-badge">A GOOD START</span>}</div><p className="mt-2 min-h-10 text-xs leading-5 text-slate-400">{plan.description}</p>
      <div className="mt-5 min-h-[64px]">{salesOnly ? <><p className="font-display text-[23px] font-semibold text-white">Contact Sales</p><p className="mt-1 text-[10px] text-slate-500">Agency plan · tailored terms</p></> : <><p className="font-display text-[22px] font-semibold text-white">Price to be confirmed</p><p className="mt-1 text-[10px] text-amber-200/70">Placeholder · no price supplied</p></>}</div>
      <Link href={agency || salesOnly ? "#contact" : `${APP_URL}/signup`} className={`mt-4 flex w-full items-center justify-center gap-2 rounded-xl px-3 py-3 text-xs font-semibold transition ${featured ? "pricing-cta-featured" : "pricing-cta"}`}>{agency || salesOnly ? "Talk to our team" : "Create a workspace"}<ArrowRight size={14}/></Link>
      <div className="mt-5 border-t border-white/[.08] pt-4"><p className="text-[10px] font-semibold tracking-[.14em] text-slate-400">INCLUDES</p><ul className="mt-3 space-y-2.5">{plan.features.slice(0, 4).map((feature) => <li key={feature} className="flex items-start gap-2 text-[11px] leading-4 text-slate-300"><Check size={13} className="mt-[1px] shrink-0 text-teal-300"/>{feature}</li>)}</ul></div>
      <p className="mt-4 border-t border-white/[.06] pt-3 text-[10px] leading-4 text-slate-500">{plan.restrictions[0]}</p>
    </div>
  </motion.article>;
}

const faqs = [
  { question: "What is AgencyGrid?", answer: "AgencyGrid is an e-commerce business intelligence workspace that brings analytics, inventory, financial records, and AI-assisted interpretation into one place. The data view becomes useful when real business sources or records are connected." },
  { question: "Do I need to connect a store to get started?", answer: "No. You can create a workspace and add products or financial records manually. Store synchronization is not represented as active until the Shopify app credentials and OAuth setup are configured." },
  { question: "Are the prices shown final?", answer: "No. Prices and usage limits have not been supplied. Individual prices are explicitly marked as placeholders, and agency plans are contact-sales only. Checkout becomes available after commercial terms and Stripe price IDs are confirmed." },
  { question: "How does AgencyGrid calculate profit?", answer: "Revenue is calculated from actual non-estimated order totals in the workspace currency. Profit requires complete order line items, product costs, and relevant expense records; missing inputs are identified rather than estimated." },
  { question: "Can an agency see every client's data?", answer: "No. The data model ties access to explicit workspace memberships and agency-client relationships. A relationship must be intentionally established, and the production invitation and client-acceptance workflow still needs to be configured." },
  { question: "Does the AI use my business data?", answer: "The assistant is designed to use records scoped to your authenticated workspace. It is unavailable until a server-side model provider is configured. Public preview copy is clearly labeled as illustrative and is not live data." },
  { question: "What happens if I enable reduced motion?", answer: "The site keeps its navigation, page content, and controls. Smooth scrolling and the full WebGL scene are disabled, and animation is reduced to simple state changes." },
];

function FAQList() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);
  const reduceMotion = useReducedMotion();
  return <div className="faq-list">{faqs.map((item, index) => {
    const expanded = openIndex === index;
    return <motion.article layout key={item.question} className={`faq-item ${expanded ? "faq-item-open" : ""}`}>
      <h3><button type="button" aria-expanded={expanded} aria-controls={`faq-answer-${index}`} onClick={() => setOpenIndex(expanded ? null : index)}><span>{item.question}</span><motion.span animate={reduceMotion ? undefined : { rotate: expanded ? 45 : 0 }} transition={{ type: "spring", stiffness: 280, damping: 20 }} className="faq-plus">+</motion.span></button></h3>
      <AnimatePresence initial={false}><motion.div id={`faq-answer-${index}`} key="answer" initial={reduceMotion ? { opacity: 0 } : { height: 0, opacity: 0 }} animate={expanded ? { height: "auto", opacity: 1 } : { height: 0, opacity: 0 }} exit={{ height: 0, opacity: 0 }} transition={{ type: "spring", stiffness: 260, damping: 28 }} className="faq-answer-wrap" aria-hidden={!expanded}><p>{item.answer}</p></motion.div></AnimatePresence>
    </motion.article>;
  })}</div>;
}

function Constellation() {
  const [active, setActive] = useState<number | null>(1);
  const clients = [
    { name: "Client workspace A", position: "node-one", description: "Revenue, stock, and operational health in a single client view." },
    { name: "Client workspace B", position: "node-two", description: "A separate, permission-scoped workspace with its own records." },
    { name: "Client workspace C", position: "node-three", description: "Only explicitly linked client data appears in the agency view." },
    { name: "Client workspace D", position: "node-four", description: "Each client can be reviewed without merging unrelated records." },
  ];
  return <div className="constellation" aria-label="Illustration of separate client workspaces connected to an agency hub">
    <svg className="constellation-lines" viewBox="0 0 520 380" fill="none" aria-hidden="true"><path d="M258 188 L105 76 M258 188 L414 82 M258 188 L96 303 M258 188 L414 302"/><path d="M258 188 L105 76 M258 188 L414 82 M258 188 L96 303 M258 188 L414 302" className="constellation-pulse-line"/></svg>
    <div className="agency-hub"><span><Command size={18}/></span><b>Agency hub</b><small>Permission-aware</small></div>
    {clients.map((client, index) => <button key={client.name} type="button" className={`client-node ${client.position} ${active === index ? "client-node-active" : ""}`} onMouseEnter={() => setActive(index)} onFocus={() => setActive(index)} onClick={() => setActive(index)} aria-label={`${client.name}: show workspace preview`} aria-pressed={active === index}><span className="client-node-glyph">{String(index + 1).padStart(2, "0")}</span><b>{client.name}</b><small>Separate workspace</small></button>)}
    <motion.div className="client-preview" key={active ?? "none"} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: .24 }}><span className="preview-dot"/><div><strong>{active === null ? "Client workspaces" : clients[active]?.name}</strong><p>{active === null ? "Hover or focus a node to inspect this illustrative view." : clients[active]?.description}</p></div></motion.div>
  </div>;
}

function IntroOverlay({ onSkip }: { onSkip: () => void }) {
  const reduceMotion = useReducedMotion();
  return <motion.div className="intro-overlay" initial={{ opacity: 1 }} animate={{ opacity: 1 }} exit={{ opacity: 0, transition: { duration: reduceMotion ? 0 : .24 } }} aria-hidden="true">
    <motion.div className="intro-content" initial={reduceMotion ? { opacity: 0 } : { scale: .76, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: .9, opacity: 0 }} transition={{ duration: reduceMotion ? 0 : .42, ease: [.2, .9, .2, 1] }}>
      <div className="intro-grid"><i/><i/><i/><i/><i/><i/><i/><i/><i/></div><BrandMark size={48}/><span className="font-display text-lg font-semibold text-white">AgencyGrid</span>
    </motion.div>
    <button type="button" className="intro-skip" onClick={onSkip}>Skip intro <ArrowRight size={13}/></button>
  </motion.div>;
}

export function PublicSite() {
  const siteRef = useRef<HTMLDivElement>(null);
  const previewRef = useRef<HTMLDivElement>(null);
  const footerWordmarkRef = useRef<HTMLDivElement>(null);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [introVisible, setIntroVisible] = useState(false);
  const [webglEnabled, setWebglEnabled] = useState(false);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    if (reduceMotion) return;
    const device = navigator as Navigator & { deviceMemory?: number };
    const smallScreen = window.matchMedia("(max-width: 760px)").matches;
    const lowPower = (device.deviceMemory ?? 8) <= 2 || (navigator.hardwareConcurrency ?? 8) <= 2;
    setWebglEnabled(!smallScreen && !lowPower);
  }, [reduceMotion]);

  useEffect(() => {
    if (reduceMotion) return;
    try {
      if (sessionStorage.getItem("agencygrid-intro-seen")) return;
      sessionStorage.setItem("agencygrid-intro-seen", "true");
      setIntroVisible(true);
      const timer = window.setTimeout(() => setIntroVisible(false), 760);
      return () => window.clearTimeout(timer);
    } catch {
      return;
    }
  }, [reduceMotion]);

  useEffect(() => {
    if (reduceMotion || window.matchMedia("(pointer: coarse)").matches) return;
    const cursor = document.querySelector<HTMLElement>(".cursor-glow");
    if (!cursor) return;
    let raf = 0;
    let x = 0;
    let y = 0;
    const handle = (event: PointerEvent) => {
      x = event.clientX;
      y = event.clientY;
      if (raf) return;
      raf = requestAnimationFrame(() => {
        cursor.style.transform = `translate3d(${x - 190}px,${y - 190}px,0)`;
        raf = 0;
      });
    };
    window.addEventListener("pointermove", handle, { passive: true });
    return () => { window.removeEventListener("pointermove", handle); cancelAnimationFrame(raf); };
  }, [reduceMotion]);

  useEffect(() => {
    if (reduceMotion || window.matchMedia("(max-width: 760px)").matches) return;
    const lenis = new Lenis({ autoRaf: false, duration: 1.05, smoothWheel: true, anchors: true });
    const onScroll = () => ScrollTrigger.update();
    const tick = (time: number) => lenis.raf(time * 1000);
    lenis.on("scroll", onScroll);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => {
      lenis.off("scroll", onScroll);
      gsap.ticker.remove(tick);
      lenis.destroy();
      gsap.ticker.lagSmoothing(500, 33);
    };
  }, [reduceMotion]);

  useGSAP(() => {
    if (reduceMotion) return;
    const media = gsap.matchMedia();
    media.add({ desktop: "(min-width: 900px)", motion: "(prefers-reduced-motion: no-preference)" }, (context) => {
      if (!context.conditions?.motion) return;
      gsap.fromTo(".hero-char", { yPercent: 118, rotateX: -60, opacity: 0 }, { yPercent: 0, rotateX: 0, opacity: 1, duration: .84, stagger: .014, ease: "power4.out", delay: .08 });
      gsap.fromTo(".hero-intro-item", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .72, stagger: .11, ease: "power3.out", delay: .28 });
      gsap.fromTo(".hero-dashboard-card", { opacity: 0, y: 36, rotateX: 9, scale: .96 }, { opacity: 1, y: 0, rotateX: 0, scale: 1, duration: 1.1, delay: .32, ease: "power3.out" });
      gsap.to(".hero-floating-signal", { y: -10, duration: 2.1, ease: "sine.inOut", yoyo: true, repeat: -1, stagger: .3 });
      gsap.to(".demo-chart-stroke", { strokeDashoffset: 0, duration: 1.6, ease: "power2.out", delay: .8 });

      if (context.conditions.desktop) {
        const showcase = gsap.timeline({ scrollTrigger: { trigger: "#showcase", start: "top top+=74", end: "+=1180", pin: ".showcase-sticky", scrub: .75, anticipatePin: 1, invalidateOnRefresh: true } });
        showcase.fromTo(".showcase-device", { rotateX: 10, rotateY: 12, scale: .82, y: 56, transformPerspective: 1200 }, { rotateX: 0, rotateY: 0, scale: 1, y: 0, duration: 1.1, ease: "none" }, 0)
          .fromTo(".showcase-spotlight-revenue", { opacity: .2, scale: .92 }, { opacity: 1, scale: 1, duration: .28 }, .25)
          .fromTo(".showcase-spotlight-inventory", { opacity: .2, scale: .92 }, { opacity: 1, scale: 1, duration: .28 }, .55)
          .fromTo(".showcase-spotlight-ai", { opacity: .2, scale: .92 }, { opacity: 1, scale: 1, duration: .28 }, .82);

        const featureTrack = siteRef.current?.querySelector<HTMLElement>(".feature-track");
        if (featureTrack) {
          gsap.to(featureTrack, { x: () => Math.min(0, -(featureTrack.scrollWidth - window.innerWidth + 120)), ease: "none", scrollTrigger: { trigger: "#features", start: "top top+=74", end: () => `+=${Math.max(featureTrack.scrollWidth - window.innerWidth + 120, 900)}`, pin: ".features-sticky", scrub: .7, invalidateOnRefresh: true } });
        }
      }

      gsap.to(".neural-path", { strokeDashoffset: 0, ease: "none", stagger: .08, scrollTrigger: { trigger: "#ai", start: "top 70%", end: "bottom 55%", scrub: .6 } });
      gsap.to(".how-path-progress", { strokeDashoffset: 0, ease: "none", scrollTrigger: { trigger: "#about", start: "top 70%", end: "bottom 55%", scrub: .7 } });
      gsap.fromTo(".solution-orbit", { rotate: -8, scale: .96 }, { rotate: 0, scale: 1, ease: "none", scrollTrigger: { trigger: "#solutions", start: "top 75%", end: "bottom 65%", scrub: .8 } });
    });
    return () => media.revert();
  }, { scope: siteRef, dependencies: [reduceMotion], revertOnUpdate: true });

  function previewTilt(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.pointerType !== "mouse" || reduceMotion || !previewRef.current) return;
    const rect = event.currentTarget.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width - .5;
    const y = (event.clientY - rect.top) / rect.height - .5;
    previewRef.current.style.transform = `perspective(1500px) rotateY(${x * 5.4}deg) rotateX(${y * -3.4}deg) translateY(-5px)`;
  }

  function footerGlow(event: ReactPointerEvent<HTMLDivElement>) {
    if (event.pointerType !== "mouse" || !footerWordmarkRef.current) return;
    const rect = event.currentTarget.getBoundingClientRect();
    footerWordmarkRef.current.style.setProperty("--wordmark-x", `${event.clientX - rect.left}px`);
    footerWordmarkRef.current.style.setProperty("--wordmark-y", `${event.clientY - rect.top}px`);
  }

  return <MotionConfig reducedMotion="user">
    <div className="public-site" ref={siteRef}>
      <div className="cursor-glow" aria-hidden="true" />
      <header className="public-header">
        <div className="public-header-inner">
          <Link href="/" className="public-brand" aria-label="AgencyGrid home"><BrandMark size={31}/><span className="font-display text-[16px] font-semibold tracking-tight">AgencyGrid</span></Link>
          <nav className="desktop-nav" aria-label="Main navigation">{navigation.map((item) => <a key={item.href} href={item.href}>{item.label}</a>)}</nav>
          <div className="header-actions"><Link className="header-signin" href={`${APP_URL}/login`}>Sign In</Link><MagneticLink href={`${APP_URL}/signup`} className="header-cta">Get Started <ArrowUpRight size={14}/></MagneticLink></div>
          <button type="button" className="mobile-menu-button" onClick={() => setMobileOpen((open) => !open)} aria-label={mobileOpen ? "Close navigation" : "Open navigation"} aria-expanded={mobileOpen}>{mobileOpen ? <X size={19}/> : <Menu size={19}/>}</button>
        </div>
        <AnimatePresence>{mobileOpen && <motion.nav className="mobile-nav" initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: reduceMotion ? 0 : .18 }} aria-label="Mobile navigation">{navigation.map((item) => <a key={item.href} href={item.href} onClick={() => setMobileOpen(false)}>{item.label}<ArrowUpRight size={13}/></a>)}<Link href={`${APP_URL}/login`} onClick={() => setMobileOpen(false)}>Sign In</Link><Link href={`${APP_URL}/signup`} className="mobile-nav-cta" onClick={() => setMobileOpen(false)}>Get Started <ArrowRight size={14}/></Link></motion.nav>}</AnimatePresence>
      </header>

      <main>
        <section id="home" className="hero-section">
          <div className="hero-grid-bg" aria-hidden="true"/>
          <div className="hero-mesh hero-mesh-a" aria-hidden="true"/><div className="hero-mesh hero-mesh-b" aria-hidden="true"/>
          {webglEnabled ? <HeroScene/> : <div className="hero-static-particles" aria-hidden="true"><i/><i/><i/><i/><i/><i/><i/><i/><i/><i/></div>}
          <div className="hero-shell">
            <div className="hero-copy">
              <div className="hero-intro-item hero-kicker"><span className="live-dot"/> <span>ECOMMERCE BUSINESS INTELLIGENCE</span><span className="kicker-divider"/><span>BUILT FOR TEAMS THAT MOVE</span></div>
              <h1 className="hero-title"><span className="sr-only">Your entire e-commerce operation. One intelligent command centre.</span><span aria-hidden="true" className="hero-title-animated"><span className="hero-title-line">{"Your entire e-commerce operation.".split("").map((character, index) => <span className="hero-char" key={`first-${index}`}>{character === " " ? "\u00a0" : character}</span>)}</span><span className="hero-title-line hero-title-accent">{"One intelligent command centre.".split("").map((character, index) => <span className="hero-char" key={`second-${index}`}>{character === " " ? "\u00a0" : character}</span>)}</span></span></h1>
              <p className="hero-description hero-intro-item">AgencyGrid brings analytics, inventory management, financial intelligence and AI-powered business insights together in one unified platform.</p>
              <div className="hero-actions hero-intro-item"><MagneticLink href={`${APP_URL}/signup`} className="hero-primary-cta">Get Started <ArrowRight size={16}/></MagneticLink><MagneticLink href="#showcase" variant="secondary" className="hero-secondary-cta"><span className="cta-play"><Play size={11} fill="currentColor"/></span>Explore the Platform</MagneticLink></div>
              <div className="hero-trust hero-intro-item"><span className="hero-trust-mark"><ShieldCheck size={14}/></span><span>Workspace-scoped data</span><span className="hero-trust-dot"/><span>No fabricated live metrics</span></div>
            </div>
            <div className="hero-visual" onPointerMove={previewTilt} onPointerLeave={() => { if (previewRef.current) previewRef.current.style.transform = "perspective(1500px) rotateY(0) rotateX(0)"; }}>
              <div className="hero-orbit-ring hero-orbit-ring-one" aria-hidden="true"/><div className="hero-orbit-ring hero-orbit-ring-two" aria-hidden="true"/>
              <div className="hero-floating-signal signal-revenue"><CircleDollarSign size={14}/><span>Revenue signal</span></div><div className="hero-floating-signal signal-inventory"><Boxes size={14}/><span>Stock signal</span></div><div className="hero-floating-signal signal-ai"><Sparkles size={13}/><span>AI insight</span></div>
              <div ref={previewRef} className="hero-dashboard-card"><DashboardPreview/></div>
              <div className="hero-visual-caption"><span className="caption-line"/><span>ONE VIEW. EVERY SIGNAL.</span><span className="caption-line"/></div>
            </div>
          </div>
          <div className="hero-bottom"><span>CHAOS INTO COMMAND</span><a href="#platform-overview" aria-label="Scroll to platform overview"><ArrowDown size={16}/></a><span>01 — 08</span></div>
        </section>

        <section id="platform-overview" className="platform-overview section-pad">
          <div className="section-container">
            <div className="platform-heading"><div><SectionLabel>ONE CONNECTED OPERATING VIEW</SectionLabel><h2 className="font-display section-heading">Less tab switching.<br/><span>More forward motion.</span></h2></div><p className="section-side-copy">Commerce creates signals everywhere. AgencyGrid gives those signals a place to connect—without pretending that disconnected data is real.</p></div>
            <div className="platform-pillars">{[
              { icon: BarChart3, number: "01", title: "Understand performance", text: "See actual sales and operations clearly, with each calculation tied to the records behind it." },
              { icon: Boxes, number: "02", title: "Stay ahead of stock", text: "Keep products, quantities, thresholds, and movement history in one reliable catalogue." },
              { icon: CircleDollarSign, number: "03", title: "Know the numbers", text: "Separate recorded revenue and expense from estimates, with visible assumptions." },
              { icon: BrainCircuit, number: "04", title: "Make informed moves", text: "Use AI to interpret the data you actually have—not to fill the gaps with guesses." },
            ].map(({ icon: Icon, number, title, text }) => <article key={number} className="pillar-card"><div className="flex items-center justify-between"><span className="pillar-number">{number}</span><Icon size={19} strokeWidth={1.55} className="text-teal-200"/></div><h3 className="font-display mt-9 text-lg font-semibold text-white">{title}</h3><p className="mt-2 text-[13px] leading-6 text-slate-400">{text}</p><span className="pillar-bottom-line"/></article>)}</div>
          </div>
        </section>

        <section id="showcase" className="showcase-section">
          <div className="showcase-sticky">
            <div className="showcase-copy"><SectionLabel>THE AGENCYGRID WORKSPACE</SectionLabel><h2 className="font-display section-heading">A wider view.<br/><span>A calmer next step.</span></h2><p className="mt-4 max-w-md text-sm leading-6 text-slate-400">Move from sales signals to inventory, financial records, and AI analysis without losing the thread. This preview is illustrative—not a connected store.</p><div className="showcase-signal-list"><div className="showcase-spotlight-revenue"><span className="showcase-signal-icon"><BarChart3 size={15}/></span><span><b>Revenue</b><small>Actual orders, with currency context</small></span><span className="signal-line"/></div><div className="showcase-spotlight-inventory"><span className="showcase-signal-icon"><Boxes size={15}/></span><span><b>Inventory</b><small>Products, thresholds, movement history</small></span><span className="signal-line"/></div><div className="showcase-spotlight-ai"><span className="showcase-signal-icon"><BrainCircuit size={15}/></span><span><b>Intelligence</b><small>Grounded in workspace records</small></span><span className="signal-line"/></div></div></div>
            <div className="showcase-visual"><div className="showcase-glow" aria-hidden="true"/><div className="showcase-device"><DashboardPreview showcase/></div><div className="showcase-device-caption"><span className="live-dot"/> INTERACTIVE PRODUCT PREVIEW <span>·</span> DEMONSTRATION DATA</div></div>
          </div>
          <div className="showcase-progress" aria-hidden="true"><i/></div>
        </section>

        <section id="features" className="features-section">
          <div className="features-sticky">
            <div className="features-header"><div><SectionLabel>BUILT AROUND THE REAL WORK</SectionLabel><h2 className="font-display section-heading">Every signal has<br/><span>a useful next step.</span></h2></div><p>Illustrative interaction previews · not live business data</p></div>
            <div className="features-viewport"><div className="feature-track">
              <FeatureCard number="01" label="ANALYTICS" kind="analytics" title="See what’s actually changing." description="Follow real orders and operational inputs over time. When a required source is missing, AgencyGrid tells you what would make the picture complete."/>
              <FeatureCard number="02" label="INVENTORY" kind="stock" title="Give stock the attention it needs." description="Know what is available, what is running low, and why a quantity changed—without losing the movement history."/>
              <FeatureCard number="03" label="FINANCE" kind="profit" title="Make every calculation visible." description="Keep actuals and estimates separate. Understand recorded income and costs, then add the inputs required for honest margin analysis."/>
              <FeatureCard number="04" label="INTELLIGENCE" kind="alerts" title="Turn a signal into a decision." description="Bring anomalies and opportunities forward. AI insights are grounded in the records and limitations of your workspace."/>
            </div></div>
            <div className="features-foot"><span><span className="features-foot-dot"/> 04 connected capabilities</span><span>Drag on touch · scroll to explore</span></div>
          </div>
        </section>

        <section id="ai" className="ai-section section-pad">
          <div className="section-container ai-layout"><div className="ai-copy"><SectionLabel>INTELLIGENCE, WITH RECEIPTS</SectionLabel><h2 className="font-display section-heading">AI that knows<br/><span>what it doesn’t know.</span></h2><p className="mt-5 max-w-md text-sm leading-7 text-slate-400">Ask about revenue, stock, customers, and operations. Answers should reference connected records, disclose missing inputs, and never turn a guess into a metric.</p><ul className="ai-check-list"><li><Check size={15}/>Workspace-scoped context</li><li><Check size={15}/>Actuals separated from estimates</li><li><Check size={15}/>Uncertainty stated, not hidden</li></ul><Link className="text-link mt-7 inline-flex" href={`${APP_URL}/signup`}>Build your workspace <ArrowRight size={15}/></Link></div>
            <div className="ai-visual"><div className="neural-glow" aria-hidden="true"/><svg className="neural-network" viewBox="0 0 560 380" fill="none" aria-hidden="true"><path className="neural-path" d="M60 74 C170 74 176 174 278 188 S390 101 500 72"/><path className="neural-path" d="M60 188 C159 188 181 188 278 188 S389 190 500 188"/><path className="neural-path" d="M60 305 C161 305 179 201 278 188 S390 280 500 307"/><path className="neural-path neural-path-secondary" d="M60 74 C180 140 151 270 278 188 S407 109 500 307"/><path className="neural-path neural-path-secondary" d="M60 305 C171 246 167 102 278 188 S411 255 500 72"/>
                {[{x:60,y:74},{x:60,y:188},{x:60,y:305},{x:208,y:130},{x:208,y:245},{x:278,y:188},{x:360,y:123},{x:360,y:251},{x:500,y:72},{x:500,y:188},{x:500,y:307}].map((node,index)=><g key={index} className={`neural-node neural-node-${index}`}><circle cx={node.x} cy={node.y} r={index===5?18:9} className="neural-node-halo"/><circle cx={node.x} cy={node.y} r={index===5?5:3.5} className="neural-node-core"/></g>)}</svg>
              <motion.div className="ai-insight-card" initial={false} whileHover={reduceMotion ? undefined : { y: -4, rotate: -.4 }}><div className="flex items-center justify-between"><span className="ai-card-heading"><Sparkles size={13}/> INSIGHT PREVIEW · DEMO COPY</span><span className="ai-card-status">Illustrative</span></div><p className="ai-typing-copy">A connected workspace can explain what changed, show the records behind it, and name the data still needed.</p><div className="ai-card-footer"><span>Grounded analysis</span><span><ArrowUpRight size={12}/> View source records</span></div></motion.div>
            </div>
          </div>
        </section>

        <section id="solutions" className="solutions-section section-pad">
          <div className="section-container"><div className="solutions-heading"><SectionLabel>BUILT FOR YOUR WAY OF WORKING</SectionLabel><h2 className="font-display section-heading">One platform.<br/><span>Two operating models.</span></h2><p>Keep your own business in focus or coordinate a client portfolio without blending unrelated records.</p></div>
            <div className="solution-grid"><article className="solution-card business-solution"><div className="solution-visual solution-business-visual" aria-hidden="true"><div className="solution-mini-window"><div><i/><i/><i/><span>BUSINESS WORKSPACE</span></div><div className="solution-mini-chart"><b/><b/><b/><b/><b/><b/><b/><b/></div><div className="solution-mini-metrics"><i/><i/><i/></div></div><div className="solution-visual-caption">ONE BUSINESS · ONE SOURCE OF TRUTH</div></div><div className="solution-card-copy"><span className="solution-overline"><Gauge size={14}/> FOR COMMERCE TEAMS</span><h3 className="font-display mt-3 text-2xl font-semibold text-white">Run your operation<br/>with more context.</h3><p className="mt-3 max-w-md text-sm leading-6 text-slate-400">Bring product, order, financial, and performance records together. See what is connected and what still needs attention.</p><Link href={`${APP_URL}/signup`} className="text-link mt-5 inline-flex">For individual businesses <ArrowRight size={15}/></Link></div></article>
              <article className="solution-card agency-solution"><div className="solution-visual solution-agency-visual"><div className="solution-orbit"><Constellation/></div></div><div className="solution-card-copy"><span className="solution-overline"><Layers3 size={14}/> FOR AGENCIES</span><h3 className="font-display mt-3 text-2xl font-semibold text-white">Keep client work<br/>connected, not mixed.</h3><p className="mt-3 max-w-md text-sm leading-6 text-slate-400">Review client workspaces from an agency view while honoring explicit relationships, permissions, and separation.</p><a href="#contact" className="text-link mt-5 inline-flex">Explore agency setup <ArrowRight size={15}/></a></div></article></div>
          </div>
        </section>

        <section id="about" className="how-section section-pad">
          <div className="section-container"><div className="how-heading"><SectionLabel>FROM SIGNAL TO NEXT STEP</SectionLabel><h2 className="font-display section-heading">A simpler path to<br/><span>better decisions.</span></h2><p>Start with what you have. Connect the rest when you’re ready.</p></div>
            <div className="how-process"><svg className="how-path" viewBox="0 0 1000 100" preserveAspectRatio="none" fill="none" aria-hidden="true"><path d="M15 50 H985" className="how-path-track"/><path d="M15 50 H985" className="how-path-progress"/></svg>{[
              { number: "01", icon: Boxes, title: "Bring your business together", text: "Create a workspace and describe how your team operates." },
              { number: "02", icon: Radio, title: "Connect real sources", text: "Add products, records, or an integration when its setup is ready." },
              { number: "03", icon: BarChart3, title: "See the full picture", text: "Explore actual performance with transparent inputs and limits." },
              { number: "04", icon: Zap, title: "Act with confidence", text: "Use insights to decide what to investigate or improve next." },
            ].map(({number,icon:Icon,title,text})=><article className="how-step" key={number}><span className="how-step-number">{number}</span><span className="how-step-icon"><Icon size={18}/></span><h3 className="font-display mt-4 text-base font-semibold text-white">{title}</h3><p className="mt-2 text-xs leading-5 text-slate-400">{text}</p></article>)}</div>
          </div>
        </section>

        <section id="pricing" className="pricing-section section-pad">
          <div className="section-container"><div className="pricing-heading"><div><SectionLabel>PLANS THAT CAN GROW WITH YOU</SectionLabel><h2 className="font-display section-heading">Clear structure.<br/><span>Thoughtful fit.</span></h2></div><p>Plan names are ready for your review. Prices and usage limits remain placeholders until commercial terms are confirmed.</p></div>
            <div className="pricing-audience-heading"><div><span>01</span><div><h3>Individual business</h3><p>For a single commerce operation</p></div></div><span className="pricing-placeholder-chip">PRICE PLACEHOLDERS</span></div>
            <div className="pricing-grid individual-pricing">{individualPlans.map((plan,index)=><PricingCard key={plan.id} plan={plan} index={index}/>)}</div>
            <div className="pricing-compare"><div><p className="section-label">PLAN COMPARISON</p><h3 className="font-display mt-2 text-xl font-semibold text-white">Choose the level of depth.</h3><p className="mt-2 text-xs text-slate-500">Limits and exact feature entitlements are placeholders; final restrictions require product and commercial confirmation.</p></div><div className="pricing-compare-scroll"><table><thead><tr><th>Capability</th>{individualPlans.map((plan)=><th key={plan.id}>{plan.name}</th>)}</tr></thead><tbody><tr><td>Business workspace</td><td>Included</td><td>Included</td><td>Included</td><td>Included</td></tr><tr><td>Analytics depth</td><td>Core</td><td>Advanced</td><td>Advanced</td><td>Tailored</td></tr><tr><td>Financial intelligence</td><td>—</td><td>Included</td><td>Included</td><td>Included</td></tr><tr><td>Team controls</td><td>—</td><td>—</td><td>Included</td><td>Custom</td></tr><tr><td>Usage and seat limits</td><td>To confirm</td><td>To confirm</td><td>To confirm</td><td>Contracted</td></tr></tbody></table></div></div>
            <div className="pricing-audience-heading agency-pricing-heading"><div><span>02</span><div><h3>Agency portfolio</h3><p>For teams supporting multiple clients</p></div></div><span className="pricing-sales-chip">CONTACT SALES</span></div>
            <div className="pricing-grid agency-pricing">{agencyPlans.map((plan,index)=><PricingCard key={plan.id} plan={plan} agency index={index}/>)}</div>
            <div className="pricing-disclosure"><ShieldCheck size={16}/><p>{pricingDisclosure}</p><a href="#contact">Ask about plans <ArrowRight size={13}/></a></div>
          </div>
        </section>

        <section className="faq-section section-pad" id="faq"><div className="section-container faq-layout"><div><SectionLabel>GOOD TO KNOW</SectionLabel><h2 className="font-display section-heading">Questions,<br/><span>answered plainly.</span></h2><p className="mt-4 max-w-sm text-sm leading-6 text-slate-400">If something is not connected or confirmed yet, we’ll say so.</p><a href="#contact" className="text-link mt-6 inline-flex">Ask us directly <ArrowRight size={15}/></a></div><FAQList/></div></section>

        <section id="contact" className="contact-section section-pad"><div className="section-container contact-layout"><div className="contact-copy"><SectionLabel>LET’S TALK ABOUT YOUR OPERATION</SectionLabel><h2 className="font-display section-heading">Make your next<br/><span>move a clearer one.</span></h2><p className="mt-5 max-w-md text-sm leading-7 text-slate-400">Tell us about your business or agency. Your inquiry is stored securely for follow-up. No promised response time is fabricated.</p><div className="contact-note"><span><Sparkles size={15}/></span><p>Pricing and integration discussions are welcome. Agency plans are contact-sales only.</p></div><div className="contact-signal-row"><span><span className="live-dot"/> CONTACT INQUIRY</span><span>SECURE · WORKSPACE-READY</span></div></div><ContactForm/></div></section>
      </main>

      <footer className="public-footer" onPointerMove={footerGlow}>
        <div className="section-container"><div className="footer-top"><Link href="/" className="public-brand"><BrandMark size={30}/><span className="font-display text-[16px] font-semibold">AgencyGrid</span></Link><p>One intelligent command centre<br/>for modern commerce.</p><div className="footer-links"><a href="#features">Features</a><a href="#solutions">Solutions</a><a href="#pricing">Pricing</a><a href="#contact">Contact</a></div><div className="footer-links"><Link href={`${APP_URL}/login`}>Sign in</Link><Link href={`${APP_URL}/signup`}>Get started</Link><Link href="/privacy">Privacy</Link><Link href="/terms">Terms</Link></div></div>
          <div className="footer-wordmark-wrap"><div ref={footerWordmarkRef} className="footer-wordmark" aria-hidden="true">AgencyGrid</div></div>
          <div className="footer-bottom"><span>© {new Date().getFullYear()} AgencyGrid. All rights reserved.</span><span>Built around clear inputs and honest insight.</span><a href="#home" className="back-to-top">Back to top <ArrowUpRight size={13}/></a></div>
        </div>
      </footer>
      <AnimatePresence>{introVisible && <IntroOverlay onSkip={() => setIntroVisible(false)}/>}</AnimatePresence>
    </div>
  </MotionConfig>;
}
