import type { Metadata, Viewport } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import MotionRoot from "@/components/MotionRoot";

const SITE = {
  name: "STELLA",
  title: "STELLA — Precision automotive mechanics",
  description:
    "Precision machined car parts, drawn and built to tolerance. Held to one hundredth of a millimetre — and explorable in the browser as live 3D demos.",
  url: "https://stella-mechanics.example",
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE.url),
  title: {
    default: SITE.title,
    template: "%s — STELLA",
  },
  description: SITE.description,
  applicationName: SITE.name,
  keywords: [
    "precision machining",
    "automotive parts",
    "5-axis CNC",
    "brake caliper",
    "supercar parts",
    "GD&T",
  ],
  authors: [{ name: "STELLA" }],
  openGraph: {
    type: "website",
    siteName: SITE.name,
    title: SITE.title,
    description: SITE.description,
    url: SITE.url,
    images: [{ url: "/og.png", width: 1200, height: 630, alt: "STELLA — Built to spec." }],
  },
  twitter: {
    card: "summary_large_image",
    title: SITE.title,
    description: SITE.description,
    images: ["/og.png"],
  },
};

export const viewport: Viewport = {
  themeColor: "#F4F3EF",
  colorScheme: "light",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${GeistSans.variable} ${GeistMono.variable}`}>
      <body>
        <MotionRoot />
        {children}
      </body>
    </html>
  );
}
