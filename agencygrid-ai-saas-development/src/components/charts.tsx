"use client";

import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ComposedChart,
  Line,
  Pie,
  PieChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { channels, forecastSeries, formatCurrency, revenueSeries } from "@/lib/mock-data";

const axisStyle = { fill: "#9098a6", fontSize: 10, fontFamily: "inherit" };
const tooltipStyle = {
  border: "1px solid #e5e7ec",
  borderRadius: 10,
  boxShadow: "0 10px 30px rgba(20, 28, 45, .10)",
  background: "#fff",
  fontSize: 12,
  padding: "9px 12px",
};

export function RevenueChart({
  currency = "USD",
  mode = "revenue",
  period = "Last 30 days",
  height = 276,
}: {
  currency?: string;
  mode?: "revenue" | "profit" | "orders" | "combined";
  period?: string;
  height?: number;
}) {
  const multiplier = period === "Today" ? 0.09 : period === "Last 7 days" ? 0.34 : period === "Last 90 days" ? 2.72 : period === "Previous month" ? 0.91 : period === "This month" ? 0.68 : 1;
  const data = revenueSeries.map((item) => ({
    ...item,
    revenue: item.revenue * multiplier,
    profit: item.profit * multiplier,
    expenses: item.expenses * multiplier,
    orders: Math.round(item.orders * multiplier),
  }));
  const dollars = (value: number) => formatCurrency(value * 1000, currency, true);
  const isOrders = mode === "orders";
  const activeKey = mode === "profit" ? "profit" : mode === "orders" ? "orders" : "revenue";

  return (
    <div className="chart-wrap" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        {mode === "combined" ? (
          <ComposedChart data={data} margin={{ top: 12, right: 8, bottom: 0, left: -18 }}>
            <defs>
              <linearGradient id="revCombined" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7385e8" stopOpacity={0.18} /><stop offset="100%" stopColor="#7385e8" stopOpacity={0} /></linearGradient>
            </defs>
            <CartesianGrid stroke="#eef0f3" strokeDasharray="3 4" vertical={false} />
            <XAxis dataKey="label" tick={axisStyle} tickLine={false} axisLine={false} interval={1} dy={8} />
            <YAxis yAxisId="money" tick={axisStyle} tickLine={false} axisLine={false} tickFormatter={(value: number) => dollars(value)} />
            <YAxis yAxisId="orders" orientation="right" hide />
            <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [name === "Orders" ? `${Number(value).toLocaleString()} orders` : dollars(Number(value)), name]} labelStyle={{ color: "#6b7280", marginBottom: 3 }} />
            <Area yAxisId="money" type="monotone" dataKey="revenue" name="Revenue" stroke="#7385e8" strokeWidth={2.2} fill="url(#revCombined)" activeDot={{ r: 4, strokeWidth: 0 }} />
            <Line yAxisId="money" type="monotone" dataKey="profit" name="Profit" stroke="#68a285" strokeWidth={2} dot={false} activeDot={{ r: 4 }} />
            <Line yAxisId="orders" type="monotone" dataKey="orders" name="Orders" stroke="#d8a674" strokeWidth={1.7} strokeDasharray="4 4" dot={false} />
          </ComposedChart>
        ) : (
          <AreaChart data={data} margin={{ top: 12, right: 8, bottom: 0, left: -18 }}>
            <defs>
              <linearGradient id="revenueFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7484e9" stopOpacity={0.18} /><stop offset="100%" stopColor="#7484e9" stopOpacity={0} /></linearGradient>
              <linearGradient id="profitFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#69a587" stopOpacity={0.18} /><stop offset="100%" stopColor="#69a587" stopOpacity={0} /></linearGradient>
            </defs>
            <CartesianGrid stroke="#eef0f3" strokeDasharray="3 4" vertical={false} />
            <XAxis dataKey="label" tick={axisStyle} tickLine={false} axisLine={false} interval={1} dy={8} />
            <YAxis tick={axisStyle} tickLine={false} axisLine={false} tickFormatter={(value: number) => isOrders ? `${value}` : dollars(value)} />
            <Tooltip contentStyle={tooltipStyle} formatter={(value) => [isOrders ? `${Number(value).toLocaleString()} orders` : dollars(Number(value)), isOrders ? "Orders" : mode === "profit" ? "Net profit" : "Revenue"]} labelStyle={{ color: "#6b7280", marginBottom: 3 }} />
            <Area type="monotone" dataKey={activeKey} stroke={mode === "profit" ? "#68a285" : isOrders ? "#d4a06a" : "#7385e8"} strokeWidth={2.4} fill={mode === "profit" ? "url(#profitFill)" : "url(#revenueFill)"} activeDot={{ r: 4, strokeWidth: 0 }} />
          </AreaChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}

export function ChannelDonut({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`donut-layout ${compact ? "donut-compact" : ""}`}>
      <div className="donut-chart">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={channels} dataKey="revenue" nameKey="name" cx="50%" cy="50%" innerRadius="67%" outerRadius="88%" paddingAngle={3} stroke="none">
              {channels.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
            </Pie>
            <Tooltip contentStyle={tooltipStyle} formatter={(value) => [formatCurrency(Number(value), "USD", true), "Revenue"]} />
          </PieChart>
        </ResponsiveContainer>
        <div className="donut-center"><strong>$284.6k</strong><span>total revenue</span></div>
      </div>
      <div className="donut-legend">
        {channels.map((channel) => (
          <div className="donut-legend-row" key={channel.name}>
            <span className="legend-dot" style={{ backgroundColor: channel.color }} />
            <span className="donut-legend-name">{channel.name}</span>
            <span className="donut-legend-value">{channel.share}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function ForecastChart({ currency = "USD", height = 280 }: { currency?: string; height?: number }) {
  return (
    <div className="chart-wrap" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={forecastSeries} margin={{ top: 16, right: 12, bottom: 2, left: -14 }}>
          <CartesianGrid stroke="#eef0f3" strokeDasharray="3 4" vertical={false} />
          <XAxis dataKey="label" tick={axisStyle} tickLine={false} axisLine={false} dy={8} />
          <YAxis tick={axisStyle} tickLine={false} axisLine={false} tickFormatter={(value: number) => formatCurrency(value * 1000, currency, true)} />
          <Tooltip contentStyle={tooltipStyle} formatter={(value, name) => [value == null ? "—" : formatCurrency(Number(value) * 1000, currency, true), name === "actual" ? "Actual revenue" : name === "forecast" ? "Expected" : name === "high" ? "Upper range" : "Lower range"]} />
          <ReferenceLine x="May" stroke="#b5bbc8" strokeDasharray="4 4" label={{ value: "TODAY", fill: "#9299a6", fontSize: 9, position: "insideTopRight" }} />
          <Area type="monotone" dataKey="high" stroke="none" fill="#e9ecfd" connectNulls />
          <Area type="monotone" dataKey="low" stroke="none" fill="#fff" connectNulls />
          <Line type="monotone" dataKey="actual" stroke="#7385e8" strokeWidth={2.5} dot={{ r: 3, fill: "#7385e8", stroke: "#fff", strokeWidth: 2 }} connectNulls />
          <Line type="monotone" dataKey="forecast" stroke="#7385e8" strokeWidth={2.2} strokeDasharray="5 4" dot={{ r: 3, fill: "#7385e8", stroke: "#fff", strokeWidth: 2 }} connectNulls />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ProductBarChart({ data, dataKey = "revenue", currency = "USD", height = 244 }: {
  data: { name: string; revenue?: number; margin?: number; units?: number; color?: string }[];
  dataKey?: "revenue" | "margin" | "units";
  currency?: string;
  height?: number;
}) {
  const rows = data.map((item) => ({ ...item, shortName: item.name.length > 19 ? `${item.name.slice(0, 17)}…` : item.name }));
  return (
    <div className="chart-wrap" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={rows} layout="vertical" margin={{ top: 4, right: 24, bottom: 4, left: 6 }}>
          <CartesianGrid stroke="#eef0f3" strokeDasharray="3 4" horizontal={false} />
          <XAxis type="number" hide />
          <YAxis dataKey="shortName" type="category" width={146} tick={{ ...axisStyle, fill: "#586171", fontSize: 11 }} tickLine={false} axisLine={false} />
          <Tooltip contentStyle={tooltipStyle} formatter={(value) => [dataKey === "revenue" ? formatCurrency(Number(value), currency, true) : dataKey === "margin" ? `${Number(value)}%` : Number(value).toLocaleString(), dataKey === "revenue" ? "Revenue" : dataKey === "margin" ? "Gross margin" : "Units sold"]} />
          <Bar dataKey={dataKey} radius={[0, 4, 4, 0]} barSize={16}>
            {rows.map((entry, index) => <Cell key={`${entry.name}-${index}`} fill={entry.color ?? (index === 0 ? "#7385e8" : "#a5afea")} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export function ExpenseChart({ height = 220 }: { height?: number }) {
  const data = [
    { name: "Cost of goods", value: 132.7, color: "#7985c9" },
    { name: "Fulfilment", value: 32.4, color: "#a19bc8" },
    { name: "Marketing", value: 28.6, color: "#d4a06a" },
    { name: "Payroll", value: 14.2, color: "#8aa68f" },
    { name: "Software & other", value: 8.3, color: "#b7a996" },
  ];
  return (
    <div className="expense-chart-layout">
      <div className="expense-ring">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" innerRadius="68%" outerRadius="91%" paddingAngle={2} stroke="none">
              {data.map((item) => <Cell key={item.name} fill={item.color} />)}
            </Pie>
            <Tooltip contentStyle={tooltipStyle} formatter={(value) => [formatCurrency(Number(value) * 1000, "USD", true), "Expenses"]} />
          </PieChart>
        </ResponsiveContainer>
        <div className="expense-ring-center"><strong>$216k</strong><span>total costs</span></div>
      </div>
      <div className="expense-legend">
        {data.map((item) => <div key={item.name} className="expense-legend-item"><span className="legend-dot" style={{ backgroundColor: item.color }} /><span>{item.name}</span><strong>{formatCurrency(item.value * 1000, "USD", true)}</strong></div>)}
      </div>
    </div>
  );
}
