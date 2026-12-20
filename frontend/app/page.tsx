"use client";

import Link from "next/link";
import ClusterCard, { useCluster } from "@/components/ClusterCard";
import StartForm from "@/components/StartForm";
import { METHOD } from "@/content/tr";

export default function HomePage() {
  const { info, error } = useCluster();
  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-semibold">Deney kontrol paneli</h1>
        <p className="mt-2 max-w-3xl text-sm text-ink-2">
          {METHOD.purpose.paragraphs[0]}{" "}
          <Link href="/overview" className="underline">Genel resim ve kavramlar →</Link>{" · "}
          <Link href="/method" className="underline">
            Amaç, yöntem ve ölçülen değerler →
          </Link>
        </p>
      </section>
      <ClusterCard info={info} error={error} />
      <StartForm cluster={info} />
    </div>
  );
}
