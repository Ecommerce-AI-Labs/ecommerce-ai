"use client";

import { useState, type ReactNode } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis } from "recharts";
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight, BarChart3, Bell, Boxes,
  Check, ChevronDown, CircleDollarSign, Clock3, Command, Database, Layers3,
  LockKeyhole, MessageSquareText, PackageCheck, PanelTop, Search, Sparkles,
  TrendingUp, Users, WandSparkles, Zap,
} from "lucide-react";
import { brand } from "@/config/brand";
import { DashboardPreview } from "@/components/marketing/dashboard-preview";
import { MarketingNav } from "@/components/marketing/marketing-nav";
import { PricingCards } from "@/components/marketing/pricing-cards";
import { SiteFooter } from "@/components/marketing/site-footer";
import { GridPulse, Marquee, MagneticButton, Parallax, Reveal, ScrollProgress, Stagger } from "@/components/motion";
import { useToast } from "@/components/providers";
import type { Integration, Plan } from "@/lib/data";
import { integrations as integrationSeed } from "@/lib/data";
import { cn, formatCurrency } from "@/lib/utils";

const channelNames = ["Shopify", "Stripe", "Google Analytics", "Meta Ads", "Google Ads", "WhatsApp", "Slack"];
const chartValues = [
  { week: "W1", revenue: 28, profit: 8 }, { week: "W2", revenue: 36, profit: 12 },
  { week: "W3", revenue: 32, profit: 10 }, { week: "W4", revenue: 48, profit: 18 },
  { week: "W5", revenue: 42, profit: 15 }, { week: "W6", revenue: 64, profit: 24 },
  { week: "W7", revenue: 58, profit: 22 }, { week: "W8", revenue: 82, profit: 33 },
];

function SectionIntro({ eyebrow, title, body, align = "left" }: { eyebrow: string; title: ReactNode; body: string; align?: "left" | "center" }) {
  return (
    <Reveal className={cn("max-w-[760px]", align === "center" && "mx-auto text-center")}>
      <p className="eyebrow text-muted">{eyebrow}</p>
      <h2 className="section-heading mt-5">{title}</h2>
      <p className={cn("mt-6 max-w-[540px] text-sm leading-7 text-muted sm:text-base", align === "center" && "mx-auto")}>{body}</p>
    </Reveal>
  );
}

function DemoChat() {
  const toast = useToast();
  const [question, setQuestion] = useState("What should I focus on this week?");
  const [asked, setAsked] = useState(false);
  const [loading, setLoading] = useState(false);
  const [answer, setAnswer] = useState("Your best opportunity is replenishing the Everyday Tote before Friday. It’s selling 2.4× faster than your weekly average, and repeat customers are driving the lift.");

  const ask = async () => {
    if (!question.trim() || loading) return;
    setAsked(true);
    setLoading(true);
    try {
      const response = await fetch("/api/ai/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: question }) });
      if (response.ok) {
        const data = await response.json() as { answer?: string };
        if (data.answer) setAnswer(data.answer);
      }
    } catch {
      toast({ title: "Preview response", description: "Showing a sample answer using your demo store data.", tone: "default" });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="relative overflow-hidden rounded-[26px] border border-[#2f2f2f] bg-[#111] p-5 text-white shadow-float sm:p-8 lg:p-10">
      <div className="site-grid-dark absolute inset-0 opacity-45" />
      <div className="relative grid gap-10 lg:grid-cols-[.8fr_1fr] lg:items-center">
        <div>
          <span className="inline-flex items-center gap-2 rounded-full border border-white/15 px-3 py-1.5 text-[10px] font-medium text-white/60"><span className="h-1.5 w-1.5 rounded-full bg-white" /> Ask Agency Grid</span>
          <h3 className="mt-6 max-w-md text-4xl font-medium leading-[.98] tracking-[-.07em] sm:text-5xl">From “what happened?” to “here’s what to do.”</h3>
          <p className="mt-5 max-w-sm text-sm leading-6 text-white/50">Ask a question in plain language. Get an answer grounded in your store’s actual performance.</p>
          <div className="mt-8 flex flex-wrap gap-2">
            {["Why did profit move?", "What should I restock?", "Show repeat customer trends"].map((prompt) => <button key={prompt} onClick={() => setQuestion(prompt)} className="rounded-full border border-white/15 px-3 py-2 text-[10px] text-white/65 transition hover:border-white/50 hover:bg-white/[.07]">{prompt}</button>)}
          </div>
        </div>
        <div className="rounded-[20px] border border-white/10 bg-[#1b1b1b]/90 p-4 sm:p-5">
          <div className="flex items-center justify-between border-b border-white/10 pb-4"><div className="flex items-center gap-2.5"><span className="grid h-8 w-8 place-items-center rounded-xl bg-white text-ink"><Sparkles size={15} /></span><span><span className="block text-xs font-semibold">Business assistant</span><span className="mt-0.5 block text-[9px] text-white/45">Knows your store context</span></span></div><span className="rounded-full border border-white/10 px-2.5 py-1 text-[9px] text-white/45">Preview</span></div>
          <div className="mt-5 min-h-[178px] space-y-4">
            <div className="ml-auto max-w-[88%] rounded-2xl rounded-br-sm bg-white px-4 py-3 text-xs leading-5 text-ink">{asked ? question : "How is the business looking this week?"}</div>
            <div className="flex items-start gap-2.5"><span className="mt-0.5 grid h-6 w-6 shrink-0 place-items-center rounded-lg border border-white/15 text-white/70"><Sparkles size={12} /></span><div className="max-w-[92%] pt-1 text-xs leading-6 text-white/75">{loading ? <span className="inline-flex gap-1.5" aria-label="Agency Grid is thinking">{[0, 1, 2].map((item) => <motion.i key={item} className="h-1.5 w-1.5 rounded-full bg-white/60" animate={{ y: [0, -4, 0], opacity: [.35, 1, .35] }} transition={{ duration: .7, delay: item * .12, repeat: Infinity }} />)}</span> : answer}</div></div>
          </div>
          <form onSubmit={(event) => { event.preventDefault(); void ask(); }} className="mt-4 flex items-center gap-2 rounded-xl border border-white/10 bg-white/[.04] p-1.5 pl-3"><input value={question} onChange={(event) => setQuestion(event.target.value)} aria-label="Ask Agency Grid a question" className="min-w-0 flex-1 bg-transparent py-2 text-xs text-white outline-none placeholder:text-white/35" placeholder="Ask about your business…"/><button type="submit" disabled={loading} aria-label="Send question" className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-white text-ink transition hover:bg-white/80 disabled:opacity-60"><ArrowUpRight size={15} /></button></form>
          <p className="mt-3 text-center text-[9px] text-white/35">Answers are illustrative in this preview workspace.</p>
        </div>
      </div>
    </div>
  );
}

function IntegrationGrid() {
  const toast = useToast();
  const [connections, setConnections] = useState<Record<string, boolean>>({ Shopify: true });
  const integrationCards: Integration[] = integrationSeed;
  const connect = async (item: Integration) => {
    if (item.status === "coming_soon") {
      toast({ title: `${item.name} is on the roadmap`, description: "We’ll share an update when this connection is ready." });
      return;
    }
    if (connections[item.name]) {
      toast({ title: `${item.name} is connected`, description: "Your store data is syncing with Agency Grid.", tone: "success" });
      return;
    }
    try {
      await fetch("/api/integrations/connect", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ provider: item.name }) });
    } catch { /* The connection endpoint is a ready-to-wire stub. */ }
    setConnections((current) => ({ ...current, [item.name]: true }));
    toast({ title: `Connect ${item.name}`, description: "Connection setup is ready to continue when credentials are added.", tone: "success" });
  };
  return (
    <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
      {integrationCards.map((item, index) => (
        <Reveal key={item.name} delay={index * .025}>
          <div className="group h-full rounded-2xl border border-line bg-white p-4 transition-all duration-300 hover:-translate-y-1 hover:border-[#c9c9c5] hover:shadow-card sm:p-5">
            <div className="flex items-start justify-between"><span className="grid h-10 w-10 place-items-center rounded-xl border border-line text-sm font-semibold tracking-[-.06em] transition group-hover:bg-ink group-hover:text-white">{item.initials}</span>{item.status === "coming_soon" ? <span className="rounded-full bg-soft px-2 py-1 text-[8px] font-semibold uppercase tracking-[.12em] text-muted">Soon</span> : connections[item.name] ? <Check size={14} className="text-positive" /> : null}</div>
            <h3 className="mt-4 text-sm font-semibold tracking-tight">{item.name}</h3><p className="mt-1.5 min-h-[34px] text-[10px] leading-4 text-muted">{item.description}</p>
            <button onClick={() => void connect(item)} className="mt-4 inline-flex items-center gap-1.5 text-[10px] font-semibold transition hover:opacity-55">{item.status === "coming_soon" ? "Join the waitlist" : connections[item.name] ? "Connected" : "Connect"}<ArrowUpRight size={11} /></button>
          </div>
        </Reveal>
      ))}
    </div>
  );
}

export function LandingPage({ plans, signedIn = false }: { plans: Plan[]; signedIn?: boolean }) {
  const tagline = brand.tagline.replace(/[.!?]+$/, "");
  const [taglineLead = tagline, ...taglineRest] = tagline.split(",");
  const taglineSecond = taglineRest.join(",").trim();
  return (
    <>
      <ScrollProgress />
      <MarketingNav signedIn={signedIn} />
      <main>
        <section className="relative isolate overflow-hidden pb-16 pt-16 sm:pb-24 sm:pt-24 lg:pb-28 lg:pt-28">
          <GridPulse className="opacity-65" cellCount={96} />
          <div className="pointer-events-none absolute left-1/2 top-[-320px] h-[650px] w-[900px] -translate-x-1/2 rounded-full bg-[radial-gradient(ellipse,rgba(0,0,0,.06),transparent_65%)]" />
          <div className="container-page relative z-10 text-center">
            <Reveal><span className="inline-flex items-center gap-2 rounded-full border border-line bg-white/75 px-3.5 py-2 text-[10px] font-semibold text-muted shadow-[0_2px_10px_rgba(0,0,0,.03)]"><span className="grid h-4 w-4 place-items-center rounded-full bg-ink text-white"><Sparkles size={9} /></span> Commerce intelligence, in one place</span></Reveal>
            <Reveal delay={.07}><h1 className="display-heading mx-auto mt-8 max-w-[1080px]">{taglineSecond ? `${taglineLead},` : taglineLead}{taglineSecond && <><br /><span className="relative inline-block">{taglineSecond}<motion.span className="absolute -bottom-1 left-0 h-[2px] w-full origin-left bg-ink" initial={{ scaleX: 0 }} whileInView={{ scaleX: 1 }} viewport={{ once: true }} transition={{ duration: 1.1, delay: .35, ease: [0.22, 1, 0.36, 1] }} /></span></>}<span className="inline-block">.</span></h1></Reveal>
            <Reveal delay={.14}><p className="mx-auto mt-7 max-w-[520px] text-sm leading-7 text-muted sm:text-base">{brand.tagline} See the whole picture, find the signal, and move with more certainty.</p></Reveal>
            <Reveal delay={.2} className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
              <MagneticButton type="button" strength={.12} onClick={() => { window.location.href = signedIn ? "/dashboard" : "/signup"; }} className="group inline-flex items-center justify-center gap-2 rounded-full bg-ink px-6 py-3.5 text-xs font-semibold text-white transition hover:bg-[#333]">{signedIn ? "Open your dashboard" : "Get started for free"}<ArrowUpRight size={14} className="transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" /></MagneticButton>
              <a href="#platform" className="inline-flex items-center gap-2 rounded-full border border-line bg-white/75 px-6 py-3.5 text-xs font-semibold transition hover:border-ink hover:bg-white">Explore the platform <ArrowRight size={13} /></a>
            </Reveal>
            <Reveal delay={.27} className="mt-5 text-[10px] text-muted">No credit card required <span className="mx-2">·</span> 14-day free trial <span className="mx-2">·</span> Connect in minutes</Reveal>
            <div className="mt-14 sm:mt-20"><DashboardPreview /></div>
          </div>
        </section>

        <section aria-label="Integrations" className="border-y border-line bg-white py-6 sm:py-8">
          <div className="container-page mb-5 flex items-center justify-center gap-3 text-[9px] font-semibold uppercase tracking-[.17em] text-[#9a9a95]"><span className="h-px w-8 bg-line" />One clear view across your stack<span className="h-px w-8 bg-line" /></div>
          <Marquee className="opacity-55"><span className="flex items-center gap-3 text-sm font-semibold tracking-[-.04em]"><span className="grid h-6 w-6 place-items-center rounded-md border border-ink/30 text-[10px]">S</span>Shopify</span><span className="text-sm font-semibold tracking-[-.04em]">stripe</span><span className="flex items-center gap-2 text-sm font-semibold tracking-[-.04em]"><span className="grid h-5 w-5 grid-cols-2 gap-[2px]">{[0,1,2,3].map((i)=><i key={i} className="rounded-[1px] bg-ink" />)}</span>Google Analytics</span><span className="text-sm font-semibold tracking-[-.04em]">Meta Ads</span><span className="flex items-center gap-2 text-sm font-semibold tracking-[-.04em]"><span className="grid h-5 w-5 place-items-center rounded-full border border-ink text-[9px]">G</span>Google Ads</span><span className="text-sm font-semibold tracking-[-.04em]">WhatsApp</span><span className="text-sm font-semibold tracking-[-.04em]">slack</span></Marquee>
        </section>

        <section className="container-page section-space grid gap-14 lg:grid-cols-[.95fr_1.05fr] lg:items-center">
          <div><SectionIntro eyebrow="The distance between data and action" title={<>Your store has<br />a lot to say.</>} body="Your answers are scattered across platforms, tabs, and reports. Agency Grid brings the whole picture together—then makes it easier to decide what matters next." /><Link href="#platform" className="mt-8 inline-flex items-center gap-2 text-xs font-semibold transition hover:gap-3">See how it works <ArrowRight size={14} /></Link></div>
          <Stagger className="grid gap-3 sm:grid-cols-2">
            <motion.div variants={{ hidden: { opacity: 0, y: 18 }, visible: { opacity: 1, y: 0 } }} className="rounded-[22px] border border-line bg-soft p-6 sm:p-7"><div className="flex items-center justify-between"><span className="eyebrow text-muted">Before</span><span className="grid h-9 w-9 place-items-center rounded-full border border-line bg-white"><Layers3 size={15} /></span></div><p className="mt-8 text-3xl font-medium leading-[1.02] tracking-[-.065em]">Five tabs.<br />No shared story.</p><div className="mt-6 flex gap-1.5">{["Shopify", "Ads", "Sheets", "Email"].map((item) => <span key={item} className="rounded-full border border-line bg-white px-2.5 py-1.5 text-[8px] text-muted">{item}</span>)}</div></motion.div>
            <motion.div variants={{ hidden: { opacity: 0, y: 18 }, visible: { opacity: 1, y: 0 } }} className="rounded-[22px] bg-ink p-6 text-white sm:p-7"><div className="flex items-center justify-between"><span className="eyebrow text-white/45">After</span><span className="grid h-9 w-9 place-items-center rounded-full border border-white/15"><Command size={15} /></span></div><p className="mt-8 text-3xl font-medium leading-[1.02] tracking-[-.065em]">One view.<br />Clear next move.</p><div className="mt-6 flex items-center gap-2 text-[9px] text-white/55"><span className="h-1.5 w-1.5 rounded-full bg-white" />Connected, contextual, calm.</div></motion.div>
            <motion.div variants={{ hidden: { opacity: 0, y: 18 }, visible: { opacity: 1, y: 0 } }} className="rounded-[22px] border border-line bg-white p-6 sm:col-span-2 sm:p-7"><div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between"><div><span className="eyebrow text-muted">The Agency Grid difference</span><p className="mt-3 max-w-md text-xl font-medium leading-tight tracking-[-.055em]">A grid is more than a place to put numbers. It’s a system for seeing how they connect.</p></div><div className="flex items-center gap-5 sm:gap-8"><div><p className="text-2xl font-medium tracking-[-.06em]">1 view</p><p className="mt-1 text-[9px] text-muted">for your business</p></div><div className="h-9 w-px bg-line"/><div><p className="text-2xl font-medium tracking-[-.06em]">24/7</p><p className="mt-1 text-[9px] text-muted">always in context</p></div></div></div></motion.div>
          </Stagger>
        </section>

        <section id="platform" className="border-y border-line bg-soft/60">
          <div className="container-page section-space">
            <div className="grid gap-10 lg:grid-cols-[.78fr_1.22fr] lg:items-end"><SectionIntro eyebrow="A smarter operating system" title={<>Every signal.<br />In its place.</>} body="From the first sale to the next big decision, your tools should work together. These are the capabilities that make the whole picture clearer." /><Reveal className="lg:justify-self-end"><div className="flex items-center gap-3 rounded-2xl border border-line bg-white p-4"><span className="grid h-10 w-10 place-items-center rounded-xl bg-ink text-white"><GridPulseIcon /></span><span><span className="block text-xs font-semibold">Designed around your grid</span><span className="mt-1 block text-[10px] text-muted">Every insight has a place.</span></span></div></Reveal></div>
            <div className="mt-12 grid gap-3 md:grid-cols-6 md:auto-rows-[210px]">
              <Parallax className="md:col-span-3 md:row-span-2"><motion.article whileHover={{ y: -3 }} className="relative h-full min-h-[300px] overflow-hidden rounded-[24px] bg-ink p-6 text-white sm:p-8"><div className="site-grid-dark absolute inset-0 opacity-55" /><div className="relative flex h-full flex-col"><div className="flex items-center justify-between"><span className="grid h-10 w-10 place-items-center rounded-xl border border-white/15"><Sparkles size={17} /></span><span className="eyebrow text-white/40">01 / Intelligence</span></div><div className="mt-auto"><h3 className="max-w-sm text-3xl font-medium leading-[1] tracking-[-.065em] sm:text-4xl">Your AI business partner, without the guesswork.</h3><p className="mt-4 max-w-sm text-xs leading-6 text-white/55">Ask better questions. Get clear answers with your store’s context already in the room.</p><a href="#assistant" className="mt-6 inline-flex items-center gap-2 text-xs font-semibold">Meet your assistant <ArrowUpRight size={13} /></a></div><span className="absolute right-[-18px] top-[85px] grid h-40 w-40 place-items-center rounded-full border border-white/10 text-[80px] font-light tracking-[-.1em] text-white/[.08]">A·</span></div></motion.article></Parallax>
              <Parallax className="md:col-span-3"><motion.article whileHover={{ y: -3 }} className="h-full min-h-[210px] rounded-[24px] border border-line bg-white p-6 sm:p-7"><div className="flex items-start justify-between"><span className="grid h-9 w-9 place-items-center rounded-xl bg-soft"><CircleDollarSign size={17} /></span><span className="eyebrow text-muted">02 / Performance</span></div><div className="mt-8 flex items-end justify-between gap-4"><div><p className="text-2xl font-medium tracking-[-.07em]">Revenue, with context.</p><p className="mt-2 max-w-xs text-[10px] leading-5 text-muted">See sales, costs, and profit move together—not in separate reports.</p></div><div className="hidden h-12 items-end gap-1 sm:flex">{[24,35,28,51,42,70,58,92].map((height,i)=><motion.span key={i} initial={{height:0}} whileInView={{height:`${height}%`}} viewport={{once:true}} transition={{duration:.55,delay:i*.045}} className="w-2 rounded-t-sm bg-ink/75" />)}</div></div></motion.article></Parallax>
              <motion.article whileHover={{ y: -3 }} className="md:col-span-2 rounded-[24px] border border-line bg-white p-6"><div className="flex items-center justify-between"><span className="grid h-9 w-9 place-items-center rounded-xl bg-soft"><PackageCheck size={17} /></span><span className="eyebrow text-muted">03 / Inventory</span></div><h3 className="mt-8 text-xl font-medium tracking-[-.055em]">Know what to order next.</h3><div className="mt-4 flex items-center justify-between border-t border-line pt-3 text-[10px]"><span className="text-muted">Everyday Tote</span><span className="font-semibold">6 days left</span></div></motion.article>
              <motion.article whileHover={{ y: -3 }} className="md:col-span-2 rounded-[24px] border border-line bg-[#f1f1ef] p-6"><div className="flex items-center justify-between"><span className="grid h-9 w-9 place-items-center rounded-xl bg-white"><TrendingUp size={17} /></span><span className="eyebrow text-muted">04 / Forecast</span></div><h3 className="mt-8 text-xl font-medium tracking-[-.055em]">A little further ahead.</h3><div className="mt-4 flex items-center gap-2 text-[10px]"><span className="font-semibold">Next 30 days</span><span className="text-positive">↗ 14.2%</span><span className="ml-auto text-muted">projected growth</span></div></motion.article>
            </div>
          </div>
        </section>

        <section id="assistant" className="container-page section-space">
          <div className="mb-12 grid gap-8 md:grid-cols-[1fr_auto] md:items-end"><SectionIntro eyebrow="Ask the business, not a spreadsheet" title={<>Good questions<br />change everything.</>} body="Bring the questions you already have. Agency Grid’s AI assistant connects the dots across your store, so you can spend less time searching and more time moving." /><Reveal className="md:justify-self-end"><div className="flex items-center gap-2 text-xs text-muted"><span className="grid h-8 w-8 place-items-center rounded-full border border-line"><LockKeyhole size={14} /></span> Your data stays yours.</div></Reveal></div>
          <DemoChat />
        </section>

        <section className="border-y border-line bg-soft/60">
          <div className="container-page section-space grid gap-12 lg:grid-cols-[.8fr_1.2fr] lg:items-center">
            <div><SectionIntro eyebrow="The numbers that matter" title={<>Know your<br />real momentum.</>} body="Revenue is only one part of the story. Understand profit, demand, retention, and the signals shaping your next month." /><div className="mt-8 flex items-center gap-2 text-[10px] text-muted"><span className="grid h-6 w-6 place-items-center rounded-full bg-ink text-white"><Activity size={11} /></span> Updated as your business moves.</div></div>
            <Reveal><div className="rounded-[24px] border border-line bg-white p-5 shadow-card sm:p-7"><div className="flex flex-wrap items-start justify-between gap-5"><div><p className="eyebrow text-muted">Revenue & profit</p><div className="mt-3 flex items-baseline gap-3"><span className="text-4xl font-medium tracking-[-.075em]">$84,263</span><span className="inline-flex items-center gap-1 text-xs font-semibold text-positive"><ArrowUpRight size={13} />12.8%</span></div><p className="mt-1 text-[10px] text-muted">compared with previous period</p></div><button className="flex items-center gap-2 rounded-full border border-line px-3 py-2 text-[10px] font-medium">Last 8 weeks <ChevronDown size={12} /></button></div><div className="mt-7 h-[230px] w-full"><ResponsiveChart /></div><div className="mt-3 flex items-center gap-5 border-t border-line pt-4 text-[10px]"><span className="flex items-center gap-2 text-muted"><i className="h-1.5 w-1.5 rounded-full bg-ink" />Revenue</span><span className="flex items-center gap-2 text-muted"><i className="h-1.5 w-1.5 rounded-full border border-ink bg-white" />Profit</span><span className="ml-auto text-muted">Illustrative preview data</span></div></div></Reveal>
          </div>
        </section>

        <section id="how-it-works" className="container-page section-space">
          <SectionIntro eyebrow="From connected to confident" title={<>Three steps.<br />A clearer picture.</>} body="Start with what you already use. Agency Grid brings it together and makes the important changes easier to see." />
          <Stagger className="mt-12 grid gap-4 md:grid-cols-3">
            {[
              { number: "01", icon: <Database size={18} />, title: "Connect your tools", body: "Bring your sales, marketing, and payments into one secure workspace." },
              { number: "02", icon: <BarChart3 size={18} />, title: "See the full picture", body: "Understand how each part of your business connects to the next." },
              { number: "03", icon: <WandSparkles size={18} />, title: "Move with clarity", body: "Use useful insights and AI to make your next decision a better one." },
            ].map((step) => <motion.article variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } }} key={step.number} className="rounded-[22px] border border-line bg-white p-6 sm:p-7"><div className="flex items-center justify-between"><span className="grid h-10 w-10 place-items-center rounded-xl bg-soft">{step.icon}</span><span className="text-[10px] font-semibold tracking-[.14em] text-muted">{step.number} / 03</span></div><h3 className="mt-10 text-xl font-medium tracking-[-.055em]">{step.title}</h3><p className="mt-3 text-xs leading-6 text-muted">{step.body}</p></motion.article>)}
          </Stagger>
        </section>

        <section id="integrations" className="border-y border-line bg-soft/60">
          <div className="container-page section-space">
            <div className="grid gap-8 lg:grid-cols-[.7fr_1.3fr] lg:items-end"><SectionIntro eyebrow="Works where you work" title={<>Your stack,<br />working together.</>} body="Bring the tools you rely on into one connected view. New connections are arriving all the time." /><Reveal className="lg:justify-self-end"><a href={`mailto:${brand.supportEmail}?subject=Integration%20request`} className="inline-flex items-center gap-2 text-xs font-semibold">Request an integration <ArrowUpRight size={13} /></a></Reveal></div>
            <div className="mt-10"><IntegrationGrid /></div>
          </div>
        </section>

        <section id="pricing" className="container-page section-space">
          <SectionIntro align="center" eyebrow="Straightforward by design" title={<>Room to grow.<br />No pricing puzzles.</>} body="Start with the essentials. Add the intelligence your business needs as you grow." />
          <div className="mt-10"><PricingCards plans={plans} compact /></div>
        </section>

        <section className="border-y border-line bg-soft/60">
          <div className="container-page section-space grid gap-12 lg:grid-cols-[.7fr_1.3fr]">
            <SectionIntro eyebrow="Questions, answered" title={<>Good to<br />know.</>} body="A few things you may be wondering about Agency Grid." />
            <div className="divide-y divide-line border-y border-line">
              {[
                ["What is Agency Grid?", "Agency Grid brings your commerce data into one calm, useful workspace. It helps you understand what is happening, why it matters, and what to do next."],
                ["Which platforms can I connect?", "Shopify, Stripe, Google Analytics, Meta Ads, Google Ads, WhatsApp and Slack are supported. WooCommerce, TikTok Ads and Klaviyo are on the roadmap."],
                ["Do I need a data team to use it?", "No. Agency Grid is designed for operators, founders and teams who want clear answers without building dashboards or writing queries."],
                ["Can I change plans later?", "Yes. You can move between plans as your business changes. Plan features and limits are managed centrally, so the experience stays up to date."],
                ["Is my store data secure?", "Your data is protected with row-level security and scoped to your workspace. Integrations use secure, revocable connections."],
              ].map(([question, answer], index) => <Reveal key={question} delay={index * .025}><details className="group py-5 sm:py-6"><summary className="flex cursor-pointer list-none items-center justify-between gap-4 text-sm font-semibold tracking-tight [&::-webkit-details-marker]:hidden"><span>{question}</span><span className="grid h-7 w-7 shrink-0 place-items-center rounded-full border border-line transition group-open:rotate-45 group-open:bg-ink group-open:text-white"><span className="text-lg font-light leading-none">+</span></span></summary><p className="max-w-[640px] pt-4 pr-10 text-xs leading-6 text-muted">{answer}</p></details></Reveal>)}
            </div>
          </div>
        </section>

        <section className="container-page py-16 sm:py-24">
          <div className="relative overflow-hidden rounded-[28px] bg-ink px-6 py-14 text-center text-white sm:px-12 sm:py-20">
            <div className="site-grid-dark absolute inset-0 opacity-65" /><div className="grain absolute inset-0" />
            <Reveal className="relative mx-auto max-w-[760px]"><span className="eyebrow text-white/45">One clear view changes everything</span><h2 className="mt-5 text-4xl font-medium leading-[.95] tracking-[-.075em] sm:text-6xl">Make your next move<br className="hidden sm:block" /> your best one.</h2><p className="mx-auto mt-5 max-w-md text-sm leading-6 text-white/55">{brand.tagline} Start with a clearer view of where you are—and where you could go.</p><Link href={signedIn ? "/dashboard" : "/signup"} className="group mt-8 inline-flex items-center gap-2 rounded-full bg-white px-6 py-3.5 text-xs font-semibold text-ink transition hover:bg-white/85">{signedIn ? "Open your workspace" : "Start your free trial"}<ArrowUpRight size={14} className="transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" /></Link></Reveal>
          </div>
        </section>
      </main>
      <SiteFooter />
    </>
  );
}

function GridPulseIcon() {
  return <span className="grid h-4 w-4 grid-cols-2 gap-[2px]">{[0, 1, 2, 3].map((item) => <i key={item} className={cn("rounded-[1px]", item === 0 ? "bg-white" : "bg-white/45")} />)}</span>;
}

function ResponsiveChart() {
  return (
    <div className="h-full w-full">
      <ResponsiveContainer width="100%" height="100%"><AreaChart data={chartValues} margin={{ top: 6, right: 2, left: -22, bottom: 0 }}>
        <defs><linearGradient id="marketingRevenue" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#111" stopOpacity={.13} /><stop offset="100%" stopColor="#111" stopOpacity={0} /></linearGradient></defs>
        <CartesianGrid vertical={false} stroke="#ececea" strokeDasharray="3 4" />
        <XAxis dataKey="week" tickLine={false} axisLine={false} tick={{ fill: "#999a95", fontSize: 10 }} />
        <Tooltip formatter={(value) => formatCurrency(Number(value) * 1000, true)} contentStyle={{ borderRadius: 10, border: "1px solid #e7e7e4", fontSize: 10 }} />
        <Area type="monotone" dataKey="revenue" stroke="#111" strokeWidth={2} fill="url(#marketingRevenue)" animationDuration={1600} />
        <Area type="monotone" dataKey="profit" stroke="#9c9c97" strokeWidth={1.5} fill="transparent" strokeDasharray="4 4" animationDuration={1900} />
      </AreaChart></ResponsiveContainer>
    </div>
  );
}
