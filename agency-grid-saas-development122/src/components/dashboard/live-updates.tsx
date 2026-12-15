"use client";

import { useEffect, useRef, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Activity, Wifi, WifiOff } from "lucide-react";

type NotificationItem = {
  id: number;
  read_at: string | null;
  created_at: string;
  category: string;
  title: string;
};

const POLL_INTERVAL_MS = 15_000;

/** Authenticated near-real-time refresh bridge. The same-origin API proxy keeps
 * Supabase access tokens server-side; no credentials are exposed to the client. */
export function LiveUpdates() {
  const router = useRouter();
  const pathname = usePathname();
  const previousFingerprint = useRef<string | null>(null);
  const lastRefreshAt = useRef(0);
  const [connected, setConnected] = useState<boolean | null>(null);
  const [unread, setUnread] = useState(0);
  const [lastChecked, setLastChecked] = useState<Date | null>(null);

  useEffect(() => {
    let active = true;
    let timer: ReturnType<typeof setTimeout> | undefined;

    const poll = async () => {
      try {
        const response = await fetch("/api/agency/notifications?limit=100", {
          method: "GET",
          cache: "no-store",
          headers: { Accept: "application/json" },
        });
        if (!response.ok) throw new Error(`Live update request failed (${response.status})`);
        const payload = await response.json() as { notifications?: NotificationItem[] };
        const items = Array.isArray(payload.notifications) ? payload.notifications : [];
        if (!active) return;
        const fingerprint = items.map((item) => `${item.id}:${item.read_at ?? "unread"}:${item.created_at}`).join("|");
        setUnread(items.filter((item) => !item.read_at).length);
        setConnected(true);
        setLastChecked(new Date());

        if (previousFingerprint.current !== null && fingerprint !== previousFingerprint.current) {
          // Avoid repeatedly refreshing during bursts; the latest server-rendered
          // page data is reloaded once per polling interval at most.
          const now = Date.now();
          if (now - lastRefreshAt.current >= POLL_INTERVAL_MS - 1000) {
            lastRefreshAt.current = now;
            router.refresh();
            window.dispatchEvent(new CustomEvent("agencygrid:live-update", { detail: { count: items.length } }));
          }
        }
        previousFingerprint.current = fingerprint;
      } catch {
        if (active) setConnected(false);
      } finally {
        if (active) timer = setTimeout(poll, POLL_INTERVAL_MS);
      }
    };

    void poll();
    const onFocus = () => { if (active) { if (timer) clearTimeout(timer); void poll(); } };
    window.addEventListener("focus", onFocus);
    return () => {
      active = false;
      if (timer) clearTimeout(timer);
      window.removeEventListener("focus", onFocus);
    };
  }, [router, pathname]);

  return (
    <div className="pointer-events-none fixed bottom-4 right-4 z-[60] hidden sm:block">
      <div className="flex items-center gap-2 rounded-full border border-line bg-white/95 px-3 py-2 text-[9px] font-medium text-muted shadow-lg backdrop-blur">
        {connected === null ? <Activity size={12} /> : connected ? <Wifi size={12} className="text-positive" /> : <WifiOff size={12} className="text-negative" />}
        <span>{connected === null ? "Connecting live updates" : connected ? "Live updates on" : "Reconnecting"}</span>
        {connected && unread > 0 && <span className="rounded-full bg-ink px-1.5 py-0.5 text-[8px] text-white">{unread} unread</span>}
        {lastChecked && <span className="hidden text-[#999] md:inline">· {lastChecked.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>}
      </div>
    </div>
  );
}
