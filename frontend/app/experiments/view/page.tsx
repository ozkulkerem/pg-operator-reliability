"use client";

import { Suspense } from "react";
import ExperimentView from "./ExperimentView";
import { useT } from "@/lib/i18n";

// The experiment id travels in the query string (/experiments/view?id=...), not in a dynamic
// path segment: on this Windows setup the Next.js dev server could not start the separate
// "static paths worker" process that dynamic segments need (exit code 0xC0000142).
// useSearchParams() must stream in under <Suspense> (Next.js 16 with cacheComponents).
export default function ExperimentPage() {
  const { TEXT } = useT();
  return (
    <Suspense fallback={<p className="text-ink-2">{TEXT.loading}</p>}>
      <ExperimentView />
    </Suspense>
  );
}
