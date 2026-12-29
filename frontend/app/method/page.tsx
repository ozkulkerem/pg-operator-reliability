"use client";

import { MetricGlossary } from "@/components/ExperimentParts";
import { useT } from "@/lib/i18n";

export default function MethodPage() {
  const { CHECKED_ON, FAULTS, METHOD, SOURCES, STAGE_ORDER, STAGES, TEXT } = useT();
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">{METHOD.title}</h1>

      <section className="card prose-tr text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.purpose.heading}</h2>
        {METHOD.purpose.paragraphs.map((p) => <p key={p}>{p}</p>)}
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.setup.heading}</h2>
        <pre className="overflow-x-auto rounded-lg bg-page p-3 font-mono text-[12px] leading-relaxed">{TEXT.method.diagram}</pre>
        <ul className="mt-3 list-disc space-y-1 pl-5">
          {METHOD.setup.items.map((i) => <li key={i}>{i}</li>)}
        </ul>
        <p className="mt-3 text-ink-2">
          {TEXT.sources}: <a className="underline" href={SOURCES.cnpgServices.url}>{SOURCES.cnpgServices.label}</a>,{" "}
          <a className="underline" href={SOURCES.cnpgReplication.url}>{SOURCES.cnpgReplication.label}</a>,{" "}
          <a className="underline" href={SOURCES.cnpgMonitoring.url}>{SOURCES.cnpgMonitoring.label}</a> ({TEXT.checked}: {CHECKED_ON}).
        </p>
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.steps.heading}</h2>
        <ol className="list-decimal space-y-1 pl-5">
          {STAGE_ORDER.map((k) => (
            <li key={k}><span className="font-medium">{STAGES[k].label}:</span> {STAGES[k].description}</li>
          ))}
        </ol>
        <h3 className="mt-4 font-semibold">{TEXT.method.faultTypes}</h3>
        <ul className="mt-1 list-disc space-y-1 pl-5">
          {Object.entries(FAULTS).map(([k, f]) => (
            <li key={k}><span className="font-medium">{f.label}</span> (<code>{k}</code>): {f.description}</li>
          ))}
        </ul>
        <p className="mt-2 text-ink-2">
          {TEXT.method.chaosGrace}{" "}
          <a className="underline" href={SOURCES.chaosMeshPodChaos.url}>{SOURCES.chaosMeshPodChaos.label}</a> ({TEXT.checked}: {CHECKED_ON}).
        </p>
        <h3 className="mt-4 font-semibold">{METHOD.whyNodePort.heading}</h3>
        <p className="mt-1">{METHOD.whyNodePort.text}</p>
      </section>

      <section className="card">
        <h2 className="mb-3 text-base font-semibold">{TEXT.method.metricsHeading}</h2>
        <MetricGlossary />
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.findings.heading}</h2>
        <ul className="space-y-3">
          {METHOD.findings.items.map((f) => (
            <li key={f.title}>
              <span className="font-medium">{f.title}.</span> {f.text}{" "}
              <a className="text-ink-2 underline" href={SOURCES[f.source].url}>({SOURCES[f.source].label}, {CHECKED_ON})</a>
            </li>
          ))}
        </ul>
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.limits.heading}</h2>
        <ul className="list-disc space-y-1 pl-5">
          {METHOD.limits.items.map((i) => <li key={i}>{i}</li>)}
        </ul>
      </section>
    </div>
  );
}
