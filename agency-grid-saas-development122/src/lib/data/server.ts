import { getFeatures, getPlans, type Feature, type Plan } from "@/lib/data";
import { createClient } from "@/lib/supabase/server";

export async function getPlanCatalog(): Promise<Plan[]> {
  const supabase = await createClient();
  if (!supabase) return getPlans();

  const { data: rows, error } = await supabase.from("plans").select("id, key, name, price_monthly, price_yearly, is_popular, sort_order").order("sort_order");
  if (error || !rows?.length) return getPlans();
  const planIds = rows.map((row) => row.id);
  const [{ data: assignments }, { data: limits }, { data: featureRows }] = await Promise.all([
    supabase.from("plan_features").select("plan_id, feature_id").in("plan_id", planIds),
    supabase.from("plan_limits").select("plan_id, limit_key, value").in("plan_id", planIds),
    supabase.from("features").select("id, key"),
  ]);
  const featureKeys = new Map((featureRows ?? []).map((feature) => [feature.id, feature.key]));

  return rows.map((row) => ({
    id: row.id,
    key: row.key,
    name: row.name,
    priceMonthly: Number(row.price_monthly),
    priceYearly: Number(row.price_yearly),
    isPopular: Boolean(row.is_popular),
    sortOrder: Number(row.sort_order),
    featureKeys: (assignments ?? []).filter((assignment) => assignment.plan_id === row.id).map((assignment) => featureKeys.get(assignment.feature_id)).filter((key): key is string => Boolean(key)),
    limits: Object.fromEntries((limits ?? []).filter((limit) => limit.plan_id === row.id).map((limit) => [limit.limit_key, Number(limit.value)])),
  }));
}

export async function getFeatureCatalog(): Promise<Feature[]> {
  const supabase = await createClient();
  if (!supabase) return getFeatures();
  const [{ data: rows, error }, plans] = await Promise.all([
    supabase.from("features").select("id, key, name, description, category, status").order("category").order("name"),
    getPlanCatalog(),
  ]);
  if (error || !rows?.length) return getFeatures();
  const { data: assignments } = await supabase.from("plan_features").select("plan_id, feature_id");
  const planById = new Map((await supabase.from("plans").select("id, key")).data?.map((plan) => [plan.id, plan.key]) ?? []);
  return rows.map((row) => ({
    key: row.key,
    name: row.name,
    description: row.description ?? "",
    category: row.category,
    status: row.status,
    tiers: (assignments ?? []).filter((assignment) => assignment.feature_id === row.id).map((assignment) => planById.get(assignment.plan_id)).filter((key): key is string => Boolean(key)),
  }));
}

export async function savePlanCatalog(updates: Plan[]) {
  const supabase = await createClient();
  if (!supabase) return { ok: true, persisted: false };
  const savedPlans: { id: string; key: string; featureKeys: string[]; limits: Record<string, number> }[] = [];

  for (const plan of updates) {
    const { data, error } = await supabase.from("plans").upsert({
      key: plan.key,
      name: plan.name,
      price_monthly: plan.priceMonthly,
      price_yearly: plan.priceYearly,
      is_popular: plan.isPopular,
      sort_order: plan.sortOrder,
    }, { onConflict: "key" }).select("id, key").single();
    if (error || !data) throw new Error(error?.message ?? `Could not save ${plan.name}`);
    savedPlans.push({ id: data.id, key: data.key, featureKeys: plan.featureKeys, limits: plan.limits });
  }

  const allFeatureKeys = [...new Set(savedPlans.flatMap((plan) => plan.featureKeys))];
  const { data: featureRows, error: featureError } = allFeatureKeys.length
    ? await supabase.from("features").select("id, key").in("key", allFeatureKeys)
    : { data: [], error: null };
  if (featureError) throw new Error(featureError.message);
  const featureIdByKey = new Map((featureRows ?? []).map((feature) => [feature.key, feature.id]));

  for (const plan of savedPlans) {
    const { error: featureDeleteError } = await supabase.from("plan_features").delete().eq("plan_id", plan.id);
    const { error: limitDeleteError } = await supabase.from("plan_limits").delete().eq("plan_id", plan.id);
    if (featureDeleteError || limitDeleteError) throw new Error(featureDeleteError?.message ?? limitDeleteError?.message);
    const featureRowsForPlan = plan.featureKeys.flatMap((key) => {
      const featureId = featureIdByKey.get(key);
      return featureId ? [{ plan_id: plan.id, feature_id: featureId }] : [];
    });
    const limitRows = Object.entries(plan.limits).map(([limit_key, value]) => ({ plan_id: plan.id, limit_key, value }));
    if (featureRowsForPlan.length) {
      const { error } = await supabase.from("plan_features").insert(featureRowsForPlan);
      if (error) throw new Error(error.message);
    }
    if (limitRows.length) {
      const { error } = await supabase.from("plan_limits").insert(limitRows);
      if (error) throw new Error(error.message);
    }
  }
  return { ok: true, persisted: true };
}
