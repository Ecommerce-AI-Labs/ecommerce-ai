import type { Metadata } from "next";
import { DashboardSection } from "@/components/dashboard/dashboard-section";
import { getPlanCatalog } from "@/lib/data/server";

export async function generateMetadata({ params }: { params: Promise<{ section: string }> }): Promise<Metadata> {
  const { section } = await params;
  return { title: section.replaceAll("-", " ").replace(/\b\w/g, (letter) => letter.toUpperCase()) };
}

export default async function DashboardSectionPage({ params }: { params: Promise<{ section: string }> }) {
  const [{ section }, plans] = await Promise.all([params, getPlanCatalog()]);
  return <DashboardSection section={section} plans={plans} />;
}
