"use client";

import { createContext, useCallback, useContext, useRef, useState, type ReactNode } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Check, CircleAlert, Info, X } from "lucide-react";

type ToastTone = "default" | "success" | "error";
type ToastItem = { id: number; title: string; description?: string; tone?: ToastTone };
type ToastContextValue = { toast: (toast: Omit<ToastItem, "id">) => void };
const ToastContext = createContext<ToastContextValue | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [items, setItems] = useState<ToastItem[]>([]);
  const nextId = useRef(1);
  const timers = useRef(new Map<number, ReturnType<typeof setTimeout>>());
  const dismiss = useCallback((id: number) => {
    setItems((current) => current.filter((item) => item.id !== id));
    const timer = timers.current.get(id);
    if (timer) clearTimeout(timer);
    timers.current.delete(id);
  }, []);
  const toast = useCallback((item: Omit<ToastItem, "id">) => {
    const id = nextId.current++;
    setItems((current) => [...current, { ...item, id }]);
    timers.current.set(id, setTimeout(() => dismiss(id), 4200));
  }, [dismiss]);

  return (
    <ToastContext.Provider value={{ toast }}>
      {children}
      <div className="pointer-events-none fixed bottom-5 right-5 z-[120] flex w-[min(360px,calc(100vw-40px))] flex-col gap-2" aria-live="polite" aria-relevant="additions">
        <AnimatePresence initial={false}>
          {items.map((item) => {
            const Icon = item.tone === "success" ? Check : item.tone === "error" ? CircleAlert : Info;
            return (
              <motion.div key={item.id} initial={{ opacity: 0, y: 16, scale: .98 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 8, scale: .98 }} transition={{ duration: .22 }} className="pointer-events-auto flex items-start gap-3 rounded-2xl border border-line bg-white p-4 shadow-float">
                <span className={`mt-0.5 grid h-7 w-7 shrink-0 place-items-center rounded-full ${item.tone === "error" ? "bg-[#fbf4f3] text-negative" : item.tone === "success" ? "bg-soft text-positive" : "bg-soft text-ink"}`}><Icon size={14} /></span>
                <div className="min-w-0 flex-1"><p className="text-sm font-semibold tracking-tight">{item.title}</p>{item.description && <p className="mt-1 text-xs leading-5 text-muted">{item.description}</p>}</div>
                <button onClick={() => dismiss(item.id)} aria-label="Dismiss notification" className="rounded-full p-1 text-muted transition hover:bg-soft hover:text-ink"><X size={14} /></button>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const value = useContext(ToastContext);
  if (!value) throw new Error("useToast must be used inside ToastProvider");
  return value.toast;
}
