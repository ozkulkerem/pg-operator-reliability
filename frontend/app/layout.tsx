import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import { NAV } from "@/content/tr";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin", "latin-ext"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin", "latin-ext"] });

export const metadata: Metadata = {
  title: "pgrel — PostgreSQL operatör güvenilirliği",
  description: "Tez deney paneli: failover sırasında RTO ve RPO ölçümü",
};

const GRAFANA_URL = process.env.NEXT_PUBLIC_GRAFANA_URL ?? "http://127.0.0.1:13000";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="tr" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="min-h-full flex flex-col font-sans">
        <header className="border-b border-[var(--border)] bg-surface">
          <nav className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-5 py-3 text-sm">
            <Link href="/" className="font-semibold text-ink">
              {NAV.brand}
            </Link>
            <div className="flex flex-wrap gap-4 text-ink-2">
              <Link href="/" className="hover:text-ink">{NAV.home}</Link>
              <Link href="/overview" className="hover:text-ink">{NAV.overview}</Link>
              <Link href="/experiments" className="hover:text-ink">{NAV.experiments}</Link>
              <Link href="/compare" className="hover:text-ink">{NAV.compare}</Link>
              <Link href="/method" className="hover:text-ink">{NAV.method}</Link>
              <Link href="/guide" className="hover:text-ink">{NAV.guide}</Link>
              <a href={`${GRAFANA_URL}/d/pgrel-experiment`} target="_blank" rel="noreferrer" className="hover:text-ink">
                {NAV.grafana} ↗
              </a>
            </div>
          </nav>
        </header>
        <main className="mx-auto w-full max-w-6xl flex-1 px-5 py-6">{children}</main>
      </body>
    </html>
  );
}
