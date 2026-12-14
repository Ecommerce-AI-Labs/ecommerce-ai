import type { Metadata } from "next";
import type { ReactNode } from "react";
import { MotionConfig } from "framer-motion";
import { brand } from "@/config/brand";
import { ToastProvider } from "@/components/providers";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: brand.name, template: `%s | ${brand.name}` },
  description: brand.tagline,
  applicationName: brand.name,
  metadataBase: new URL(brand.siteUrl),
  openGraph: {
    title: brand.name,
    description: brand.tagline,
    siteName: brand.name,
    type: "website",
    images: [{ url: "/opengraph-image", width: 1200, height: 630, alt: `${brand.name} — ${brand.tagline}` }],
  },
  twitter: { card: "summary_large_image", title: brand.name, description: brand.tagline, images: ["/opengraph-image"] },
  icons: { icon: "/favicon.svg", shortcut: "/favicon.svg" },
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-white text-ink antialiased"><MotionConfig reducedMotion="user"><ToastProvider>{children}</ToastProvider></MotionConfig></body>
    </html>
  );
}
