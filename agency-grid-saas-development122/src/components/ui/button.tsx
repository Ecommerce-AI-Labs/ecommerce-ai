import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

type ButtonVariant = "default" | "outline" | "secondary" | "ghost" | "link" | "inverted";
type ButtonSize = "sm" | "default" | "lg" | "icon";

const variantStyles: Record<ButtonVariant, string> = {
  default: "bg-ink text-white hover:bg-[#333]",
  outline: "border border-line bg-white text-ink hover:border-ink hover:bg-soft",
  secondary: "bg-soft text-ink hover:bg-subtle",
  ghost: "text-ink hover:bg-soft",
  link: "text-ink underline-offset-4 hover:underline",
  inverted: "bg-white text-ink hover:bg-white/85",
};

const sizeStyles: Record<ButtonSize, string> = {
  sm: "h-9 rounded-full px-3 text-[10px]",
  default: "h-11 rounded-full px-5 text-xs",
  lg: "h-12 rounded-full px-6 text-sm",
  icon: "h-9 w-9 rounded-xl p-0",
};

export function Button({
  variant = "default",
  size = "default",
  className,
  type = "button",
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: ButtonVariant; size?: ButtonSize }) {
  return <button data-slot="button" type={type} className={cn("inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap font-semibold transition-colors disabled:pointer-events-none disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink", variantStyles[variant], sizeStyles[size], className)} {...props} />;
}
