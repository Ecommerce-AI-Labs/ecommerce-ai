import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";
import "./ecommerce-dashboard.css";

export const metadata: Metadata = {
  title: "AgencyGrid — One intelligent command centre for commerce",
  description: "Unify e-commerce analytics, inventory, financial intelligence and AI business insights with AgencyGrid.",
  applicationName: "AgencyGrid",
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000"),
  openGraph: {
    title: "AgencyGrid — One intelligent command centre for commerce",
    description: "Analytics, inventory and business intelligence in one unified workspace.",
    type: "website",
  },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-slate-100 text-slate-900 antialiased">{children}</body>
    </html>
  );
}
