import type { Metadata } from "next";
import { DashboardOverview } from "@/components/dashboard/dashboard-overview";
import { getDashboardOverview } from "@/lib/data";

export const metadata: Metadata = { title: "Overview" };

export default async function DashboardPage() {
  const data = await getDashboardOverview();
  return <DashboardOverview data={data} />;
}
