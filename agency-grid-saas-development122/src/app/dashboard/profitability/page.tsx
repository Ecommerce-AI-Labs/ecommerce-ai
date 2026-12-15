import type { Metadata } from "next";
import { ProfitabilityIntelligence } from "@/components/dashboard/profitability-intelligence";
export const metadata: Metadata = { title: "Revenue & Profitability" };
export default function ProfitabilityPage() { return <ProfitabilityIntelligence />; }
