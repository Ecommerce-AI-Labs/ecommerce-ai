"use client";

import {
  AnimatePresence,
  motion,
  useMotionValue,
  useReducedMotion,
  useSpring,
  useTransform,
  useScroll,
  type HTMLMotionProps,
  type Variants,
} from "framer-motion";
import { useEffect, useRef, useState, type ReactNode } from "react";
import { fadeUp, motionDuration, motionEase, scaleIn, slideIn, stagger } from "@/lib/motion";
import { cn } from "@/lib/utils";

export function Reveal({
  children,
  className,
  variants = fadeUp,
  delay = 0,
  once = true,
}: {
  children: ReactNode;
  className?: string;
  variants?: Variants;
  delay?: number;
  once?: boolean;
}) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      className={className}
      variants={reduce ? undefined : variants}
      initial={reduce ? false : "hidden"}
      whileInView={reduce ? undefined : "visible"}
      viewport={{ once, amount: 0.18 }}
      transition={{ delay, duration: motionDuration.base, ease: motionEase }}
    >
      {children}
    </motion.div>
  );
}

export function Stagger({ children, className, delay = 0 }: { children: ReactNode; className?: string; delay?: number }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      className={className}
      variants={reduce ? undefined : stagger}
      initial={reduce ? false : "hidden"}
      whileInView={reduce ? undefined : "visible"}
      viewport={{ once: true, amount: 0.12 }}
      transition={{ delayChildren: delay }}
    >
      {children}
    </motion.div>
  );
}

export function CountUp({ value, prefix = "", suffix = "", decimals = 0, duration = 1.3, className }: {
  value: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  duration?: number;
  className?: string;
}) {
  const reduce = useReducedMotion();
  const node = useRef<HTMLSpanElement>(null);
  const motionValue = useMotionValue(0);
  const spring = useSpring(motionValue, { duration: reduce ? 0 : duration * 1000, bounce: 0 });
  const rounded = useTransform(spring, (latest) => `${prefix}${latest.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`);
  const [display, setDisplay] = useState(`${prefix}${(reduce ? value : 0).toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`);

  useEffect(() => {
    if (reduce) {
      setDisplay(`${prefix}${value.toLocaleString("en-US", { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`);
      return;
    }
    const unsubscribe = rounded.on("change", setDisplay);
    motionValue.set(value);
    return unsubscribe;
  }, [decimals, motionValue, prefix, reduce, rounded, suffix, value]);

  return <span ref={node} className={className}>{display}</span>;
}

export function MagneticButton({ children, className, strength = 0.16, ...props }: HTMLMotionProps<"button"> & { strength?: number }) {
  const reduce = useReducedMotion();
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { stiffness: 180, damping: 18, mass: 0.45 });
  const springY = useSpring(y, { stiffness: 180, damping: 18, mass: 0.45 });
  const onMove = (event: React.MouseEvent<HTMLButtonElement>) => {
    if (reduce) return;
    const bounds = event.currentTarget.getBoundingClientRect();
    x.set((event.clientX - bounds.left - bounds.width / 2) * strength);
    y.set((event.clientY - bounds.top - bounds.height / 2) * strength);
  };
  const reset = () => { x.set(0); y.set(0); };
  return (
    <motion.button
      {...props}
      style={{ ...props.style, x: reduce ? 0 : springX, y: reduce ? 0 : springY }}
      onMouseMove={onMove}
      onMouseLeave={reset}
      className={cn("will-change-transform", className)}
    >
      {children}
    </motion.button>
  );
}

export function PageTransition({ children, className }: { children: ReactNode; className?: string }) {
  const reduce = useReducedMotion();
  return (
    <AnimatePresence mode="wait">
      <motion.div
        key="agency-grid-page"
        className={className}
        initial={reduce ? false : { opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        exit={reduce ? undefined : { opacity: 0, y: -6 }}
        transition={{ duration: motionDuration.fast, ease: motionEase }}
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}

export function ScrollProgress() {
  const { scrollYProgress } = useScroll();
  return <motion.div className="scroll-progress" style={{ scaleX: scrollYProgress }} />;
}

export function Marquee({ children, reverse = false, className = "" }: { children: ReactNode; reverse?: boolean; className?: string }) {
  const reduce = useReducedMotion();
  return (
    <div className={cn("marquee-clip", className)}>
      <motion.div
        className="marquee-track"
        animate={reduce ? undefined : { x: reverse ? ["-50%", "0%"] : ["0%", "-50%"] }}
        transition={reduce ? undefined : { duration: 34, ease: "linear", repeat: Infinity }}
      >
        <div className="marquee-group">{children}</div>
        <div aria-hidden="true" className="marquee-group">{children}</div>
      </motion.div>
    </div>
  );
}

export function GridPulse({ className, cellCount = 64 }: { className?: string; cellCount?: number }) {
  const reduce = useReducedMotion();
  const cells = Array.from({ length: cellCount }, (_, index) => index);
  return (
    <div aria-hidden="true" className={cn("grid-pulse", className)}>
      <div className="grid-pulse-cells">
        {cells.map((cell) => (
          <motion.span
            key={cell}
            className="grid-pulse-cell"
            animate={reduce ? undefined : { opacity: [0.08, 0.42, 0.08], scale: [1, 1.025, 1] }}
            transition={reduce ? undefined : { duration: 4 + (cell % 5) * 0.65, delay: (cell % 11) * 0.22, repeat: Infinity, ease: "easeInOut" }}
          />
        ))}
      </div>
    </div>
  );
}

export function Parallax({ children, className }: { children: ReactNode; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], [28, -28]);
  const reduce = useReducedMotion();
  return <motion.div ref={ref} className={className} style={reduce ? undefined : { y }}>{children}</motion.div>;
}

export const MotionPresets = { scaleIn, slideIn };
