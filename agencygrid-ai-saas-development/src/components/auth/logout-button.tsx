"use client";

import { useState } from "react";
import { LogOut, LoaderCircle } from "lucide-react";

export function LogoutButton({ compact = false }: { compact?: boolean }) {
  const [busy, setBusy] = useState(false);

  async function signOut() {
    setBusy(true);
    try {
      const response = await fetch("/auth/logout", { method: "POST" });
      if (!response.ok) throw new Error("Could not sign out.");
      window.location.assign("/signin?status=signed-out");
    } catch {
      setBusy(false);
      window.location.assign("/signin");
    }
  }

  return (
    <button type="button" onClick={signOut} disabled={busy} className="sidebar-link w-full" aria-label="Sign out">
      {busy ? <LoaderCircle size={17} className="animate-spin" /> : <LogOut size={17} />}
      {!compact && <span>Sign out</span>}
    </button>
  );
}
