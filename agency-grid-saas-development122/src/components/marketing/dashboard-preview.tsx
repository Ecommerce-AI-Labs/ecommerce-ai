"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis } from "recharts";
import { ArrowDownRight, ArrowUpRight, Bell, ChevronDown, CircleHelp, MoreHorizontal, Sparkles } from "lucide-react";
import { CountUp, Reveal } from "@/components/motion";
import { cn, formatCurrency } from "@/lib/utils";

const chartData = [
  { day: "01", amount: 4500 }, { day: "03", amount: 6100 }, { day: "05", amount: 5200 },
  { day: "07", amount: 7800 }, { day: "09", amount: 6800 }, { day: "11", amount: 9800 },
  { day: "13", amount: 8800 }, { day: "15", amount: 11900 }, { day: "17", amount: 10200 },
  { day: "19", amount: 13600 }, { day: "21", amount: 12400 }, { day: "23", amount: 15800 },
  { day: "25", amount: 14300 }, { day: "27", amount: 17800 }, { day: "29", amount: 16600 },
];

function Metric({ label, value, change, negative = false }: { label: string; value: number; change: string; negative?: boolean }) {
  return <div className="min-w-0"><p className="text-[9px] font-medium text-[#898a85] sm:text-[10px]">{label}</p><div className="mt-2 flex items-baseline gap-1.5"><span className="text-lg font-semibold tracking-[-.06em] sm:text-[22px]"><CountUp value={value} prefix={label.toLowerCase().includes("revenue") || label.toLowerCase().includes("profit") ? "$" : ""} decimals={label === "Conversion" ? 2 : 0} duration={1.8} /></span><span className={cn("inline-flex items-center gap-0.5 text-[8px] font-semibold", negative ? "text-negative" : "text-positive")}>{negative ? <ArrowDownRight size={10} /> : <ArrowUpRight size={10} />}{change}</span></div></div>;
}

export function DashboardPreview({ className }: { className?: string }) {
  const [period, setPeriod] = useState("30 days");
  const [assistantOpen, setAssistantOpen] = useState(true);
  return (
    <Reveal className={cn("relative mx-auto w-full max-w-[1120px]", className)} variants={{ hidden: { opacity: 0, y: 42, scale: .975 }, visible: { opacity: 1, y: 0, scale: 1, transition: { duration: .9, ease: [0.22, 1, 0.36, 1] } } }}>
      <div className="absolute -inset-6 rounded-[34px] bg-[radial-gradient(ellipse_at_top,rgba(0,0,0,.10),transparent_67%)] blur-2xl" />
      <div className="relative overflow-hidden rounded-[22px] border border-[#dededb] bg-white shadow-[0_30px_100px_rgba(17,17,17,.13)] sm:rounded-[28px]">
        <div className="flex h-12 items-center justify-between border-b border-[#efefed] px-4 sm:h-14 sm:px-6">
          <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-ink"/><span className="text-[10px] font-semibold sm:text-xs">Agency Grid</span><span className="mx-1 h-3 w-px bg-line"/><span className="text-[9px] text-muted sm:text-[10px]">Workspace / Overview</span></div>
          <div className="flex items-center gap-2"><span className="hidden text-[9px] text-muted sm:block">Synced 2 min ago</span><button className="grid h-7 w-7 place-items-center rounded-full border border-line text-muted"><Bell size={12} /></button><span className="grid h-7 w-7 place-items-center rounded-full bg-ink text-[9px] font-semibold text-white">AM</span></div>
        </div>
        <div className="grid min-h-[360px] grid-cols-1 md:grid-cols-[minmax(0,1fr)_238px] lg:grid-cols-[minmax(0,1fr)_265px]">
          <div className="min-w-0 p-4 sm:p-6 lg:p-8">
            <div className="flex items-start justify-between gap-3"><div><p className="text-[9px] text-muted sm:text-[10px]">Monday, October 21, 2024</p><h3 className="mt-1 text-xl font-semibold tracking-[-.055em] sm:text-2xl">Good morning, Alex <motion.span className="inline-block origin-bottom" animate={{ rotate: [0, 10, 0, -8, 0] }} transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}>✳</motion.span></h3><p className="mt-1 text-[9px] text-muted sm:text-[10px]">Here’s what’s happening across Northstar Supply.</p></div><button className="hidden items-center gap-2 rounded-lg border border-line px-3 py-2 text-[9px] font-medium sm:inline-flex">Northstar Supply<ChevronDown size={11} /></button></div>
            <div className="mt-6 grid grid-cols-2 gap-4 border-y border-[#efefed] py-4 sm:grid-cols-4 sm:gap-3 sm:py-5"><Metric label="Revenue" value={84263} change="12.8%" /><Metric label="Net profit" value={21874} change="8.4%" /><Metric label="Orders" value={1842} change="6.2%" /><Metric label="Conversion" value={3.84} change="0.3%" negative /></div>
            <div className="mt-5 flex items-center justify-between"><div><p className="text-[10px] font-semibold sm:text-xs">Revenue & profit</p><p className="mt-1 text-[8px] text-muted sm:text-[9px]">A closer look at your performance</p></div><button onClick={() => setPeriod(period === "30 days" ? "7 days" : "30 days")} className="flex items-center gap-1 rounded-md border border-line px-2 py-1.5 text-[8px] text-muted sm:text-[9px]">{period}<ChevronDown size={10} /></button></div>
            <div className="mt-3 h-[145px] w-full sm:h-[175px]">
              <ResponsiveContainer width="100%" height="100%"><AreaChart data={chartData} margin={{ top: 4, right: 2, bottom: 0, left: -20 }}>
                <defs><linearGradient id="previewFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#111" stopOpacity={.12} /><stop offset="100%" stopColor="#111" stopOpacity={0} /></linearGradient></defs>
                <CartesianGrid vertical={false} stroke="#eeeeeb" strokeDasharray="3 4" />
                <XAxis dataKey="day" tickLine={false} axisLine={false} tick={{ fill: "#9b9b96", fontSize: 8 }} interval={3} />
                <Tooltip formatter={(value) => formatCurrency(Number(value), true)} contentStyle={{ borderRadius: 10, border: "1px solid #e7e7e4", fontSize: 10, boxShadow: "0 8px 24px rgba(0,0,0,.08)" }} />
                <Area type="monotone" dataKey="amount" stroke="#111" strokeWidth={2} fill="url(#previewFill)" animationDuration={1600} animationEasing="ease-out" />
              </AreaChart></ResponsiveContainer>
            </div>
          </div>
          <aside className="hidden border-l border-[#efefed] bg-[#fbfbfa] p-5 md:flex md:flex-col">
            <div className="flex items-center justify-between"><div className="flex items-center gap-2"><span className="grid h-6 w-6 place-items-center rounded-lg bg-ink text-white"><Sparkles size={12} /></span><span className="text-[10px] font-semibold">Grid intelligence</span></div><MoreHorizontal size={15} className="text-muted" /></div>
            <div className="mt-5 rounded-xl border border-[#ebebe8] bg-white p-3.5"><p className="text-[9px] font-semibold">A strong week is taking shape.</p><p className="mt-2 text-[8px] leading-[1.65] text-muted">Revenue is pacing 12.8% ahead of last week, with the strongest lift coming from returning customers.</p><div className="mt-3 flex items-center gap-2 border-t border-line pt-3"><span className="grid h-5 w-5 place-items-center rounded-full bg-soft"><ArrowUpRight size={10} /></span><span className="text-[8px] font-medium">Retention is your advantage</span></div></div>
            <button onClick={() => setAssistantOpen((value) => !value)} className="mt-auto flex items-center justify-between rounded-xl bg-ink p-3 text-left text-white transition hover:bg-[#333]"><span><span className="block text-[9px] font-semibold">Ask your assistant</span><span className="mt-1 block text-[8px] text-white/55">A question, a clear answer.</span></span><span className="grid h-7 w-7 place-items-center rounded-full bg-white/10"><Sparkles size={12} /></span></button>
            <p className={cn("mt-2 min-h-4 text-[8px] leading-4 text-muted transition-opacity", assistantOpen ? "opacity-100" : "opacity-0")}>Try “What should I focus on next?”</p>
          </aside>
        </div>
      </div>
      <motion.div className="absolute -right-3 -top-7 hidden items-center gap-2 rounded-full border border-line bg-white px-3 py-2 text-[10px] font-medium shadow-card sm:flex lg:-right-9 lg:top-8" animate={{ y: [0, -5, 0] }} transition={{ duration: 4, repeat: Infinity, ease: "easeInOut" }}><span className="h-1.5 w-1.5 rounded-full bg-positive" /> Live commerce intelligence</motion.div>
    </Reveal>
  );
}
