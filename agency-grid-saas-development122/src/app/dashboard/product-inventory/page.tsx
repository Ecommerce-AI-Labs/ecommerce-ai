import type { Metadata } from "next";
import { ProductInventoryIntelligence } from "@/components/dashboard/product-inventory-intelligence";
export const metadata: Metadata = { title: "Product & Inventory Intelligence" };
export default function ProductInventoryPage() { return <ProductInventoryIntelligence />; }
