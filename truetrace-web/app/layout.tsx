import type { Metadata, Viewport } from "next";
import "./globals.css";

export const viewport: Viewport = { themeColor: "#f5f2e9" };

export const metadata: Metadata = {
  title: "TrueTrace — Image Investigation | IronLogix",
  description:
    "Check a JPEG or PNG image for signs of editing. Review the findings and supporting forensic checks without creating an account.",
  keywords:
    "image investigation, photo forensics, editing signals, IronLogix, TrueTrace, ELA analysis",
  openGraph: {
    title: "TrueTrace — Image Investigation",
    description:
      "Upload a JPEG or PNG image and review possible signs of editing.",
    type: "website",
    siteName: "TrueTrace by IronLogix",
  },
  twitter: {
    card: "summary_large_image",
    title: "TrueTrace — Image Investigation",
    description:
      "Review image findings and the evidence behind them.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
