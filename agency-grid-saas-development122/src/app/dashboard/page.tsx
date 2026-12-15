import type { Metadata } from "next";
import { LiveCommerceOverview } from "@/components/dashboard/live-commerce-overview";
export const metadata: Metadata = { title: "Overview" };
export default function DashboardPage() { return <LiveCommerceOverview />; }
