import { Suspense } from "react";
import ExperimentView from "./ExperimentView";

// useParams() is runtime data: it must stream in under <Suspense> (Next.js 16 with cacheComponents).
export default function ExperimentPage() {
  return (
    <Suspense fallback={<p className="text-ink-2">Yükleniyor…</p>}>
      <ExperimentView />
    </Suspense>
  );
}
