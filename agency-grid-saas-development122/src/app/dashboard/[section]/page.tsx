import type { Metadata } from "next";
import { cookies } from "next/headers";
import { DashboardSection } from "@/components/dashboard/dashboard-section";
import { getPlanCatalog } from "@/lib/data/server";

export async function generateMetadata({ params }: { params: Promise<{ section: string }> }): Promise<Metadata> {
  const { section } = await params;
  return { title: section.replaceAll("-", " ").replace(/\b\w/g, (letter) => letter.toUpperCase()) };
}

export default async function DashboardSectionPage({ params }: { params: Promise<{ section: string }> }) {
  const [{ section }, plans, cookieStore] = await Promise.all([
    params,
    getPlanCatalog(),
    cookies(),
  ]);

  const mode = cookieStore.get("agency_grid_demo")?.value === "1" ? "demo" : "live";

  return <DashboardSection section={section} plans={plans} mode={mode} />;
}
