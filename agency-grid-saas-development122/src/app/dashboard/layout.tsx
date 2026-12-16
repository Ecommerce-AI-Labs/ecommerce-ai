import type { ReactNode } from "react";
import { cookies } from "next/headers";
import { DashboardShell } from "@/components/dashboard/dashboard-shell";
import { EntitlementsProvider } from "@/hooks/use-entitlements";
import { getEntitlementsForUser } from "@/lib/entitlements";
import { createClient } from "@/lib/supabase/server";

export default async function DashboardLayout({ children }: { children: ReactNode }) {
  const cookieStore = await cookies();
  const isDemoMode = cookieStore.get("agency_grid_demo")?.value === "1";
  const supabase = await createClient();

  let name = isDemoMode ? "Demo account" : "Account";
  let email = "";
  let userId: string | undefined;

  if (!isDemoMode && supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    if (user) {
      userId = user.id;
      email = user.email ?? "";
      name = user.user_metadata?.full_name ?? user.email?.split("@")[0] ?? "Account";
    }
  }

  const entitlements = await getEntitlementsForUser(userId);

  return (
    <EntitlementsProvider initialPlanKey={entitlements.planKey}>
      <DashboardShell
        user={{ name, email }}
        mode={isDemoMode ? "demo" : "live"}
        initialPlanKey={entitlements.planKey}
      >
        {children}
      </DashboardShell>
    </EntitlementsProvider>
  );
}
