import type { ReactNode } from "react";
import { DashboardShell } from "@/components/dashboard/dashboard-shell";
import { LiveUpdates } from "@/components/dashboard/live-updates";
import { EntitlementsProvider } from "@/hooks/use-entitlements";
import { getEntitlementsForUser } from "@/lib/entitlements";
import { createClient } from "@/lib/supabase/server";

export default async function DashboardLayout({ children }: { children: ReactNode }) {
  const supabase = await createClient();
  let name = "Alex Morgan";
  let email = "alex@northstarsupply.com";
  let userId: string | undefined;
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    if (user) {
      userId = user.id;
      email = user.email ?? email;
      name = user.user_metadata?.full_name ?? user.email?.split("@")[0] ?? name;
    }
  }
  const entitlements = await getEntitlementsForUser(userId);
  return <EntitlementsProvider initialPlanKey={entitlements.planKey}><DashboardShell user={{ name, email }} initialPlanKey={entitlements.planKey}>{children}</DashboardShell><LiveUpdates /></EntitlementsProvider>;
}
