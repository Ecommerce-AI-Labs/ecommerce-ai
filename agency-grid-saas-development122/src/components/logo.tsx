import type { SVGProps } from "react";
import { cn } from "@/lib/utils";

export function GridMark({ className, ...props }: SVGProps<SVGSVGElement>) {
  return (
    <svg aria-hidden="true" viewBox="0 0 36 36" fill="none" className={cn("h-9 w-9 shrink-0", className)} {...props}>
      <rect x="2" y="2" width="14" height="14" rx="2.5" fill="currentColor" />
      <rect x="20" y="2" width="14" height="14" rx="2.5" fill="currentColor" opacity=".28" />
      <rect x="2" y="20" width="14" height="14" rx="2.5" fill="currentColor" opacity=".28" />
      <path d="M20 20h14v14H20V20Z" fill="currentColor" />
      <path d="M24.5 24.5h5v5h-5z" fill="white" />
    </svg>
  );
}

export function Logo({
  variant = "dark",
  className,
  wordmark = true,
  compact = false,
}: {
  variant?: "dark" | "light";
  className?: string;
  wordmark?: boolean;
  compact?: boolean;
}) {
  const themeClass = variant === "light" ? "text-white" : "text-[#111111]";
  return (
    <span className={cn("inline-flex items-center gap-2.5", themeClass, className)} aria-label="Agency Grid">
      <GridMark className={compact ? "h-8 w-8" : "h-9 w-9"} />
      {wordmark && (
        <span className="flex items-baseline gap-[0.28em] font-semibold tracking-[-0.065em]">
          <span className={compact ? "text-[17px]" : "text-[19px]"}>Agency</span>
          <span className={compact ? "text-[17px]" : "text-[19px]"}>Grid</span>
        </span>
      )}
    </span>
  );
}
