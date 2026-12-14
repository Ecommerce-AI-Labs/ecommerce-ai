import { AppShell } from "@/components/app-shell";

/**
 * E-commerce AI dashboard interface mounted inside AgencyGrid's existing
 * authenticated /dashboard route. The existing dashboard/layout.tsx remains
 * responsible for AgencyGrid session and workspace checks.
 */
export default function DashboardPage() {
  return <AppShell />;
}
