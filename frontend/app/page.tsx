"use client";

import Link from "next/link";
import ClusterCard, { useCluster } from "@/components/ClusterCard";
import StartForm from "@/components/StartForm";
import { useT } from "@/lib/i18n";

export default function HomePage() {
  const { info, error } = useCluster();
  const { METHOD, TEXT } = useT();
  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-semibold">{TEXT.home.title}</h1>
        <p className="mt-2 max-w-3xl text-sm text-ink-2">
          {METHOD.purpose.paragraphs[0]}{" "}
          <Link href="/overview" className="underline">{TEXT.home.overviewLink}</Link>{" · "}
          <Link href="/method" className="underline">{TEXT.home.methodLink}</Link>
        </p>
      </section>
      <ClusterCard info={info} error={error} />
      <StartForm cluster={info} />
    </div>
  );
}
