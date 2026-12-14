"use client";

import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { plans as mockPlans } from "@/lib/data";

type EntitlementValue = {
  planKey: string;
  featureKeys: string[];
  limits: Record<string, number>;
  hasFeature: (featureKey: string) => boolean;
  isLocked: (featureKey: string) => boolean;
  setPlanKey: (planKey: string) => void;
};

const EntitlementContext = createContext<EntitlementValue | null>(null);

export function EntitlementsProvider({ children, initialPlanKey = "growth" }: { children: ReactNode; initialPlanKey?: string }) {
  const initialPlan = mockPlans.find((plan) => plan.key === initialPlanKey) ?? mockPlans[1];
  const [planKey, setPlanKey] = useState(initialPlan.key);
  const [featureKeys, setFeatureKeys] = useState(initialPlan.featureKeys);
  const [limits, setLimits] = useState(initialPlan.limits);

  useEffect(() => {
    let mounted = true;
    fetch("/api/entitlements", { cache: "no-store" })
      .then((response) => response.ok ? response.json() : null)
      .then((data: { planKey?: string; featureKeys?: string[]; limits?: Record<string, number> } | null) => {
        if (!mounted || !data) return;
        const matched = mockPlans.find((plan) => plan.key === data.planKey);
        if (data.planKey) setPlanKey(data.planKey);
        if (data.featureKeys) setFeatureKeys(data.featureKeys);
        else if (matched) setFeatureKeys(matched.featureKeys);
        if (data.limits) setLimits(data.limits);
        else if (matched) setLimits(matched.limits);
      })
      .catch(() => undefined);
    return () => { mounted = false; };
  }, []);

  const value = useMemo<EntitlementValue>(() => ({
    planKey,
    featureKeys,
    limits,
    hasFeature: (featureKey) => featureKeys.includes(featureKey),
    isLocked: (featureKey) => !featureKeys.includes(featureKey),
    setPlanKey: (key) => {
      const next = mockPlans.find((plan) => plan.key === key);
      if (!next) return;
      setPlanKey(next.key);
      setFeatureKeys(next.featureKeys);
      setLimits(next.limits);
    },
  }), [featureKeys, limits, planKey]);

  return <EntitlementContext.Provider value={value}>{children}</EntitlementContext.Provider>;
}

export function useEntitlements() {
  const value = useContext(EntitlementContext);
  if (!value) throw new Error("useEntitlements must be used inside EntitlementsProvider");
  return value;
}
