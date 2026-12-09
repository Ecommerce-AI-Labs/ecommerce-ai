import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode, SelectHTMLAttributes } from "react";
import { ArrowDownRight, ArrowUpRight, Check, ChevronDown, Search, X } from "lucide-react";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";

export function Button({
  children,
  variant = "secondary",
  size = "md",
  icon,
  className = "",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
  size?: "sm" | "md" | "lg";
  icon?: ReactNode;
}) {
  return (
    <button className={`button button-${variant} button-${size} ${className}`} {...props}>
      {icon}
      {children}
    </button>
  );
}

export function IconButton({ label, children, className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { label: string }) {
  return (
    <button aria-label={label} title={label} className={`icon-button ${className}`} {...props}>
      {children}
    </button>
  );
}

export function PageHeading({
  eyebrow,
  title,
  description,
  actions,
}: {
  eyebrow?: string;
  title: string;
  description?: string;
  actions?: ReactNode;
}) {
  return (
    <div className="page-heading">
      <div className="page-heading-copy">
        {eyebrow && <p className="eyebrow">{eyebrow}</p>}
        <h1>{title}</h1>
        {description && <p className="page-description">{description}</p>}
      </div>
      {actions && <div className="page-heading-actions">{actions}</div>}
    </div>
  );
}

export function Panel({
  title,
  subtitle,
  action,
  children,
  className = "",
  contentClassName = "",
}: {
  title?: string;
  subtitle?: string;
  action?: ReactNode;
  children: ReactNode;
  className?: string;
  contentClassName?: string;
}) {
  return (
    <section className={`panel ${className}`}>
      {(title || subtitle || action) && (
        <div className="panel-heading">
          <div>
            {title && <h2 className="panel-title">{title}</h2>}
            {subtitle && <p className="panel-subtitle">{subtitle}</p>}
          </div>
          {action && <div className="panel-action">{action}</div>}
        </div>
      )}
      <div className={`panel-content ${contentClassName}`}>{children}</div>
    </section>
  );
}

export function StatusPill({
  children,
  tone = "neutral",
  dot = false,
}: {
  children: ReactNode;
  tone?: "positive" | "warning" | "danger" | "info" | "neutral" | "violet";
  dot?: boolean;
}) {
  return <span className={`status-pill status-${tone}`}>{dot && <span className="status-dot" />}{children}</span>;
}

export function Trend({ value, positive = true, label }: { value: string; positive?: boolean; label?: string }) {
  const Icon = positive ? ArrowUpRight : ArrowDownRight;
  return (
    <span className={`trend ${positive ? "trend-positive" : "trend-negative"}`}>
      <Icon size={13} strokeWidth={2} /> {value}{label && <span className="trend-label">{label}</span>}
    </span>
  );
}

export function Sparkline({ data, positive = true, className = "" }: { data: readonly number[] | number[]; positive?: boolean; className?: string }) {
  const width = 76;
  const height = 26;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const points = data.map((value, index) => {
    const x = 2 + (index / Math.max(data.length - 1, 1)) * (width - 4);
    const y = height - 3 - ((value - min) / range) * (height - 7);
    return `${x},${y}`;
  });
  const path = points.join(" ");
  const color = positive ? "#53896b" : "#cc7474";
  return (
    <svg className={`sparkline ${className}`} viewBox={`0 0 ${width} ${height}`} aria-hidden="true">
      <polyline points={path} fill="none" stroke={color} strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={points[points.length - 1]?.split(",")[0]} cy={points[points.length - 1]?.split(",")[1]} r="2.2" fill={color} />
    </svg>
  );
}

export function KpiCard({
  label,
  value,
  change,
  positive = true,
  previous,
  series,
  icon,
}: {
  label: string;
  value: string;
  change: string;
  positive?: boolean;
  previous: string;
  series: readonly number[];
  icon?: ReactNode;
}) {
  return (
    <article className="kpi-card">
      <div className="kpi-topline">
        <span className="kpi-label">{label}</span>
        {icon && <span className="kpi-icon">{icon}</span>}
      </div>
      <div className="kpi-mainline">
        <span className="kpi-value">{value}</span>
        <Sparkline data={series} positive={positive} />
      </div>
      <div className="kpi-footer">
        <Trend value={change} positive={positive} />
        <span className="kpi-previous">{previous}</span>
      </div>
    </article>
  );
}

export function SearchField({ className = "", ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <label className={`search-field ${className}`}>
      <Search size={15} />
      <input {...props} />
      {props.value && String(props.value).length > 0 && <span className="search-clear">↵</span>}
    </label>
  );
}

export function SelectField({ children, className = "", ...props }: SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <label className={`select-field ${className}`}>
      <select {...props}>{children}</select>
      <ChevronDown size={13} aria-hidden="true" />
    </label>
  );
}

export function TabList<T extends string>({
  tabs,
  value,
  onChange,
}: {
  tabs: T[];
  value: T;
  onChange: (value: T) => void;
}) {
  return (
    <div className="tab-list" role="tablist">
      {tabs.map((tab) => (
        <button
          key={tab}
          type="button"
          role="tab"
          aria-selected={value === tab}
          className={`tab-button ${value === tab ? "active" : ""}`}
          onClick={() => onChange(tab)}
        >
          {tab}
        </button>
      ))}
    </div>
  );
}

export function Switch({ checked, onChange, label }: { checked: boolean; onChange: (value: boolean) => void; label?: string }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      aria-label={label ?? "Toggle"}
      onClick={() => onChange(!checked)}
      className={`switch ${checked ? "switch-on" : ""}`}
    >
      <span />
    </button>
  );
}

export function ProgressBar({ value, color = "#6d81e8", label }: { value: number; color?: string; label?: string }) {
  return (
    <div className="progress-track" aria-label={label}>
      <span className="progress-fill" style={{ width: `${Math.min(100, Math.max(0, value))}%`, backgroundColor: color }} />
    </div>
  );
}

export function EmptyState({ title, detail, action }: { title: string; detail: string; action?: ReactNode }) {
  return (
    <div className="empty-state">
      <span className="empty-state-icon"><Check size={18} /></span>
      <strong>{title}</strong>
      <p>{detail}</p>
      {action}
    </div>
  );
}

export function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <label className="form-field">
      <span className="field-label">{label}</span>
      {children}
      {hint && <span className="field-hint">{hint}</span>}
    </label>
  );
}

export function TextInput(props: InputHTMLAttributes<HTMLInputElement>) {
  return <input className={`text-input ${props.className ?? ""}`} {...props} />;
}

export function Modal({
  open,
  title,
  description,
  onClose,
  children,
  footer,
  wide = false,
}: {
  open: boolean;
  title: string;
  description?: string;
  onClose: () => void;
  children: ReactNode;
  footer?: ReactNode;
  wide?: boolean;
}) {
  if (!open) return null;
  return (
    <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose(); }}>
      <section className={`modal-dialog ${wide ? "modal-wide" : ""}`} role="dialog" aria-modal="true" aria-label={title}>
        <header className="modal-heading"><div><h2>{title}</h2>{description && <p>{description}</p>}</div><button type="button" className="modal-close" aria-label="Close dialog" onClick={onClose}><X size={17} /></button></header>
        <div className="modal-body">{children}</div>
        {footer && <footer className="modal-footer">{footer}</footer>}
      </section>
    </div>
  );
}

export function Divider({ className = "" }: { className?: string }) {
  return <div className={`divider ${className}`} />;
}
