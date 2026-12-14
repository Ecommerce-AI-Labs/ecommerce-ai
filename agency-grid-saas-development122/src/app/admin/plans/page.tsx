import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { PlanMatrix } from "@/components/admin/plan-matrix";
import { getFeatureCatalog, getPlanCatalog } from "@/lib/data/server";
import { createClient } from "@/lib/supabase/server";

export const metadata: Metadata = { title: "Plan editor" };

export default async function AdminPlansPage() {
  const supabase = await createClient();
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) redirect("/login?next=/admin/plans");
    const { data: profile } = await supabase.from("profiles").select("role").eq("id", user.id).maybeSingle();
    if (profile?.role !== "admin") redirect("/dashboard");
  }
  const [plans, features] = await Promise.all([getPlanCatalog(), getFeatureCatalog()]);
  return <PlanMatrix initialPlans={plans} features={features} />;
}
