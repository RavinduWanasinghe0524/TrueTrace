import type { Metadata } from "next";
import { Space_Grotesk, Inter } from "next/font/google";
import "./globals.css";

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-heading",
  weight: ["400", "500", "600", "700"],
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-body",
  display: "swap",
});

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
    <html lang="en" suppressHydrationWarning>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="theme-color" content="#030712" />
      </head>
      <body
        className={`${spaceGrotesk.variable} ${inter.variable} antialiased`}
        style={{ fontFamily: "var(--font-body, Inter), sans-serif" }}
        suppressHydrationWarning
      >
        {children}
      </body>
    </html>
  );
}
