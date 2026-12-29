"use client";

import Link from "next/link";
import { useEffect } from "react";
import { LangSwitch, useLang, useT } from "@/lib/i18n";

const GRAFANA_URL = process.env.NEXT_PUBLIC_GRAFANA_URL ?? "http://127.0.0.1:13000";

/** Top bar: page links and the EN | TR switch. */
export default function Nav() {
  const lang = useLang();
  const { NAV } = useT();
  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);
  return (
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
      <div className="ml-auto"><LangSwitch /></div>
    </nav>
  );
}
