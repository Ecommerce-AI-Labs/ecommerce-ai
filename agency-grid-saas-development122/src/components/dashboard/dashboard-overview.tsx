"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis,
} from "recharts";
import {
  ArrowDownRight, ArrowRight, ArrowUpRight, Clock3, MoreHorizontal,
  Package, RefreshCw, Sparkles, TrendingUp,
} from "lucide-react";
import { CountUp, Reveal, Stagger } from "@/components/motion";
import { FeatureGate } from "@/components/feature-gate";
import type { DashboardMetric } from "@/lib/data";
import { cn, formatCurrency, formatNumber } from "@/lib/utils";

export type DashboardData = {
  metrics: DashboardMetric[];
  revenue: { day: string; revenue: number; profit: number }[];
  products: { name: string; revenue: number; units: number }[];
  activity: { title: string; detail: string; time: string; kind: string }[];
};

export function DashboardOverview({ data }: { data: DashboardData }) {
  const [loading, setLoading] = useState(true);
  const [period, setPeriod] = useState("Last 7 days");
  const [lastSync, setLastSync] = useState("2 minutes ago");
  useEffect(() => {
    const timer = setTimeout(() => setLoading(false), 650);
    return () => clearTimeout(timer);
  }, []);
  const syncNow = () => { setLastSync("Just now"); setTimeout(() => setLastSync("2 minutes ago"), 4800); };

  return (
    <div className="space-y-7">
      <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-end">
        <Reveal><p className="eyebrow text-muted">Monday, October 21, 2024</p><h1 className="mt-3 text-3xl font-semibold tracking-[-.065em] sm:text-[38px]">Good morning, Alex <span className="text-[#a9a9a4]">✳</span></h1><p className="mt-2 text-xs leading-5 text-muted">Here’s the signal across Northstar Supply.</p></Reveal>
        <Reveal className="flex items-center gap-2"><button onClick={syncNow} className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-3 py-2.5 text-[10px] font-medium text-muted transition hover:border-ink hover:text-ink"><RefreshCw size={12} /> Synced {lastSync}</button><button onClick={() => setPeriod(period === "Last 7 days" ? "Last 30 days" : "Last 7 days")} className="inline-flex items-center gap-2 rounded-xl border border-line bg-white px-3 py-2.5 text-[10px] font-semibold transition hover:border-ink">{period}<span className="text-[8px]">⌄</span></button></Reveal>
      </div>

      <Stagger className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {data.metrics.map((metric, index) => (
          <motion.article key={metric.label} variants={{ hidden: { opacity: 0, y: 12 }, visible: { opacity: 1, y: 0 } }} className="rounded-2xl border border-line bg-white p-4 sm:p-5">
            <div className="flex items-center justify-between"><p className="text-[10px] font-medium text-muted">{metric.label}</p><button aria-label={`More about ${metric.label}`} className="text-[#b2b2ad]"><MoreHorizontal size={15} /></button></div>
            <div className="mt-3 flex items-end justify-between gap-3"><p className="text-2xl font-semibold tracking-[-.065em] sm:text-[28px]">{loading ? <Skeleton className="h-8 w-28" /> : <CountUp value={metric.value} prefix={metric.format === "currency" ? "$" : ""} suffix={metric.format === "percent" ? "%" : ""} decimals={metric.format === "percent" ? 2 : 0} duration={1.5 + index * .1} />}</p><span className={cn("mb-1 inline-flex items-center gap-0.5 text-[9px] font-semibold", metric.change < 0 ? "text-negative" : "text-positive")}>{metric.change < 0 ? <ArrowDownRight size={11} /> : <ArrowUpRight size={11} />}{Math.abs(metric.change)}%</span></div>
            <p className="mt-2 text-[9px] text-muted">vs. previous 7 days</p>
          </motion.article>
        ))}
      </Stagger>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.55fr)_minmax(280px,.75fr)]">
        <Reveal className="rounded-2xl border border-line bg-white p-4 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-4"><div><p className="text-xs font-semibold">Revenue & profit</p><p className="mt-1 text-[10px] text-muted">See the shape of your week.</p></div><div className="flex items-center gap-4 text-[9px] text-muted"><span className="flex items-center gap-1.5"><i className="h-1.5 w-1.5 rounded-full bg-ink" />Revenue</span><span className="flex items-center gap-1.5"><i className="h-1.5 w-1.5 rounded-full border border-[#a5a5a0] bg-white" />Profit</span></div></div>
          <div className="mt-6 h-[255px] w-full">{loading ? <ChartSkeleton /> : <ResponsiveContainer width="100%" height="100%"><AreaChart data={data.revenue} margin={{ top: 8, right: 4, bottom: 0, left: -21 }}>
            <defs><linearGradient id="dashRevenue" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#111" stopOpacity={.13} /><stop offset="100%" stopColor="#111" stopOpacity={0} /></linearGradient></defs>
            <CartesianGrid vertical={false} stroke="#ececea" strokeDasharray="3 4" />
            <XAxis dataKey="day" tickLine={false} axisLine={false} tick={{ fill: "#999a95", fontSize: 10 }} />
            <Tooltip formatter={(value) => formatCurrency(Number(value))} contentStyle={{ borderRadius: 12, border: "1px solid #e7e7e4", fontSize: 10, boxShadow: "0 8px 24px rgba(0,0,0,.07)" }} />
            <Area type="monotone" dataKey="revenue" stroke="#111" strokeWidth={2} fill="url(#dashRevenue)" animationDuration={1100} />
            <Area type="monotone" dataKey="profit" stroke="#9e9e99" strokeWidth={1.5} fill="transparent" strokeDasharray="4 4" animationDuration={1400} />
          </AreaChart></ResponsiveContainer>}</div>
          <div className="mt-2 flex items-center justify-between border-t border-line pt-3 text-[9px] text-muted"><span>All channels · USD</span><Link href="/dashboard/revenue" className="inline-flex items-center gap-1 font-semibold text-ink">View analytics <ArrowRight size={11} /></Link></div>
        </Reveal>

        <Reveal delay={.05} className="rounded-2xl border border-line bg-white p-4 sm:p-6">
          <div className="flex items-start justify-between"><div><p className="text-xs font-semibold">Grid intelligence</p><p className="mt-1 text-[10px] text-muted">A helpful read on your week.</p></div><span className="grid h-8 w-8 place-items-center rounded-xl bg-ink text-white"><Sparkles size={14} /></span></div>
          <FeatureGate feature="ai_business_analysis" className="mt-5 border-0 bg-transparent" preview={<div className="min-h-[210px] rounded-2xl bg-soft p-4"><p className="text-[10px] font-semibold">A strong week is taking shape.</p><p className="mt-2 text-[9px] leading-5 text-muted">Revenue is pacing 12.8% ahead of last week. Returning customers are responsible for most of the lift. Keep the best-selling Everyday Tote in stock.</p><div className="mt-4 flex items-center gap-2 border-t border-line pt-3 text-[9px]"><TrendingUp size={12} /> Repeat customer orders <strong>+18%</strong></div></div>}>
            <div className="rounded-2xl bg-soft p-4"><div className="flex items-center gap-2"><span className="grid h-6 w-6 place-items-center rounded-lg bg-white"><TrendingUp size={12} /></span><p className="text-[10px] font-semibold">A strong week is taking shape.</p></div><p className="mt-3 text-[9px] leading-5 text-muted">Revenue is pacing 12.8% ahead of last week. Returning customers are responsible for most of the lift. Keep the best-selling Everyday Tote in stock.</p><div className="mt-4 flex items-center gap-2 border-t border-line pt-3 text-[9px]"><TrendingUp size={12} /> Repeat customer orders <strong>+18%</strong></div></div>
          </FeatureGate>
          <Link href="/dashboard/ai" className="mt-4 flex items-center justify-between rounded-xl bg-ink p-3 text-white transition hover:bg-[#333]"><span><span className="block text-[10px] font-semibold">Ask Agency Grid</span><span className="mt-1 block text-[9px] text-white/50">Get a grounded answer</span></span><span className="grid h-7 w-7 place-items-center rounded-lg bg-white/10"><ArrowUpRight size={13} /></span></Link>
        </Reveal>
      </div>

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1.25fr)_minmax(300px,.75fr)]">
        <Reveal className="rounded-2xl border border-line bg-white p-4 sm:p-6">
          <div className="flex items-center justify-between"><div><p className="text-xs font-semibold">Top products</p><p className="mt-1 text-[10px] text-muted">The products customers came back for.</p></div><Link href="/dashboard/products" className="text-[9px] font-semibold">View all <ArrowRight size={11} className="ml-1 inline" /></Link></div>
          <div className="mt-5 overflow-x-auto"><table className="w-full min-w-[420px] text-left"><thead><tr className="border-b border-line text-[9px] font-medium text-muted"><th className="pb-3">Product</th><th className="pb-3 text-right">Units sold</th><th className="pb-3 text-right">Revenue</th><th className="pb-3 text-right">Trend</th></tr></thead><tbody>{data.products.map((product, index) => <tr key={product.name} className="border-b border-[#f1f1ef] last:border-0"><td className="py-3"><div className="flex items-center gap-2.5"><span className="grid h-8 w-8 place-items-center rounded-lg bg-soft"><Package size={13} /></span><span className="text-[10px] font-semibold">{product.name}</span></div></td><td className="py-3 text-right text-[10px] text-muted">{formatNumber(product.units)}</td><td className="py-3 text-right text-[10px] font-semibold">{formatCurrency(product.revenue)}</td><td className="py-3 text-right"><span className="inline-flex items-center gap-1 text-[9px] font-semibold text-positive"><ArrowUpRight size={11} />{[18, 12, 9, 7][index]}%</span></td></tr>)}</tbody></table></div>
        </Reveal>
        <Reveal delay={.06} className="rounded-2xl border border-line bg-white p-4 sm:p-6">
          <div className="flex items-center justify-between"><div><p className="text-xs font-semibold">Needs your attention</p><p className="mt-1 text-[10px] text-muted">A few things worth a closer look.</p></div><span className="grid h-8 w-8 place-items-center rounded-xl bg-soft"><Clock3 size={14} /></span></div>
          <div className="mt-5 space-y-3">{data.activity.map((activity) => <div key={activity.title} className="flex gap-3 rounded-xl border border-[#efefed] p-3"><span className={cn("mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-lg", activity.kind === "alert" ? "bg-[#f7f4f0]" : "bg-soft")}>{activity.kind === "alert" ? <Package size={13} /> : <Sparkles size={13} />}</span><div className="min-w-0"><div className="flex items-start justify-between gap-2"><p className="text-[10px] font-semibold">{activity.title}</p><span className="shrink-0 text-[8px] text-muted">{activity.time}</span></div><p className="mt-1 text-[9px] leading-4 text-muted">{activity.detail}</p></div></div>)}</div>
          <Link href="/dashboard/alerts" className="mt-4 inline-flex items-center gap-1 text-[9px] font-semibold">See all alerts <ArrowRight size={11} /></Link>
        </Reveal>
      </div>

      <Reveal className="grid gap-3 rounded-2xl border border-line bg-white p-4 sm:grid-cols-[auto_1fr_auto] sm:items-center sm:p-5"><span className="grid h-10 w-10 place-items-center rounded-xl bg-soft"><Clock3 size={16} /></span><div><p className="text-xs font-semibold">Your next report is almost ready.</p><p className="mt-1 text-[10px] text-muted">A weekly snapshot lands every Monday morning.</p></div><Link href="/dashboard/reports" className="inline-flex items-center gap-2 text-[10px] font-semibold">Open reports <ArrowRight size={12} /></Link></Reveal>
    </div>
  );
}

function Skeleton({ className }: { className: string }) { return <motion.span aria-hidden="true" className={cn("block rounded-md bg-[#eeeeeb]", className)} animate={{ opacity: [.45, .8, .45] }} transition={{ duration: 1.35, repeat: Infinity, ease: "easeInOut" }} />; }
function ChartSkeleton() { return <div className="flex h-full items-end gap-3 border-b border-line px-3 pb-2">{[35, 50, 43, 70, 58, 86, 67].map((height, index) => <motion.span key={index} aria-hidden="true" initial={{ height: 0 }} animate={{ height: `${height}%`, opacity: [.45, .8, .45] }} transition={{ height: { duration: .45, delay: index * .05 }, opacity: { duration: 1.35, repeat: Infinity, ease: "easeInOut" } }} className="flex-1 rounded-t-md bg-[#eeeeeb]" />)}</div>; }
