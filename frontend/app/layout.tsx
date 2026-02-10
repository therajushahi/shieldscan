import type { Metadata } from "next";
import { DM_Sans, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const dmSans = DM_Sans({
  subsets: ["latin"],
  variable: "--font-dm-sans",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains-mono",
  display: "swap",
});

export const metadata: Metadata = {
  metadataBase: new URL("https://shieldscan.dev"),
  title: "ShieldScan — Find vulnerabilities before attackers do",
  description:
    "Scan any web app for 35+ common vulnerabilities across OWASP Top 10 categories. Simple UI. Actionable fixes. One-time payment.",
  openGraph: {
    title: "ShieldScan — Find vulnerabilities before attackers do",
    description:
      "Scan any web app for 35+ common vulnerabilities across OWASP Top 10 categories. Simple UI. Actionable fixes. One-time payment.",
    type: "website",
    url: "https://shieldscan.dev",
    images: [{ url: "/og-image.png", width: 1200, height: 630 }],
  },
  twitter: {
    card: "summary_large_image",
    title: "ShieldScan — Find vulnerabilities before attackers do",
    description:
      "Scan any web app for 35+ common vulnerabilities across OWASP Top 10 categories.",
    images: ["/og-image.png"],
  },
};

import { AuthProvider } from "@/lib/auth-context";

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body
        className={`${dmSans.variable} ${jetbrainsMono.variable} font-sans antialiased bg-bg text-text min-h-screen`}
      >
        <AuthProvider>{children}</AuthProvider>
      </body>
    </html>
  );
}
