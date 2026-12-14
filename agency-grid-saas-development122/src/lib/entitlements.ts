import { plans as mockPlans } from "@/lib/data";
import { createClient } from "@/lib/supabase/server";

export async function hasFeature(userId: string, featureKey: string): Promise<boolean> {
  const supabase = await createClient();
  if (!supabase) {
    return mockPlans.find((plan) => plan.key === "growth")?.featureKeys.includes(featureKey) ?? false;
  }

  const { data: subscription } = await supabase
    .from("subscriptions")
    .select("plan_id")
    .eq("user_id", userId)
    .maybeSingle();
  if (!subscription?.plan_id) return false;

  const { data: planFeatures, error } = await supabase
    .from("plan_features")
    .select("feature_id")
    .eq("plan_id", subscription.plan_id);
  if (error || !planFeatures?.length) return false;

  const { data: granted } = await supabase
    .from("features")
    .select("id")
    .eq("key", featureKey)
    .in("id", planFeatures.map((item) => item.feature_id));
  return Boolean(granted?.length);
}

export async function getEntitlementsForUser(userId?: string) {
  const supabase = await createClient();
  if (!supabase || !userId) {
    const fallback = mockPlans.find((plan) => plan.key === "growth")!;
    return { planKey: fallback.key, featureKeys: fallback.featureKeys, limits: fallback.limits };
  }

  const { data: subscription } = await supabase
    .from("subscriptions")
    .select("plan_id")
    .eq("user_id", userId)
    .maybeSingle();
  if (!subscription?.plan_id) {
    const fallback = mockPlans.find((plan) => plan.key === "starter")!;
    return { planKey: fallback.key, featureKeys: fallback.featureKeys, limits: fallback.limits };
  }

  const [{ data: plan }, { data: assignments }, { data: limits }] = await Promise.all([
    supabase.from("plans").select("key").eq("id", subscription.plan_id).maybeSingle(),
    supabase.from("plan_features").select("feature_id").eq("plan_id", subscription.plan_id),
    supabase.from("plan_limits").select("limit_key, value").eq("plan_id", subscription.plan_id),
  ]);
  const featureIds = assignments?.map((entry) => entry.feature_id) ?? [];
  const { data: featureRows } = featureIds.length
    ? await supabase.from("features").select("key").in("id", featureIds)
    : { data: [] as { key: string }[] };

  return {
    planKey: plan?.key ?? "starter",
    featureKeys: featureRows?.map((feature) => feature.key) ?? [],
    limits: Object.fromEntries((limits ?? []).map((limit) => [limit.limit_key, limit.value])),
  };
}
