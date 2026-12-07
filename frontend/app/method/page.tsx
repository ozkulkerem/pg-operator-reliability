import { MetricGlossary } from "@/components/ExperimentParts";
import { CHECKED_ON, FAULTS, METHOD, SOURCES, STAGE_ORDER, STAGES } from "@/content/tr";

export default function MethodPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold">{METHOD.title}</h1>

      <section className="card prose-tr text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.purpose.heading}</h2>
        {METHOD.purpose.paragraphs.map((p) => <p key={p}>{p}</p>)}
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.setup.heading}</h2>
        <pre className="overflow-x-auto rounded-lg bg-page p-3 font-mono text-[12px] leading-relaxed">{`Tarayıcı ─► Arayüz (Next.js) ──► API (FastAPI) ──► Deney motoru (Python)
                                                     │
              Yazıcı ── NodePort 127.0.0.1:15432 ────┼──► Kind kümesi: PostgreSQL (1 primary + 2 standby, CNPG)
                                                     │
              Prometheus ◄── /metrics ───────────────┘     Grafana ◄── Prometheus ◄── CNPG metrikleri`}</pre>
        <ul className="mt-3 list-disc space-y-1 pl-5">
          {METHOD.setup.items.map((i) => <li key={i}>{i}</li>)}
        </ul>
        <p className="mt-3 text-ink-2">
          Kaynaklar: <a className="underline" href={SOURCES.cnpgServices.url}>{SOURCES.cnpgServices.label}</a>,{" "}
          <a className="underline" href={SOURCES.cnpgReplication.url}>{SOURCES.cnpgReplication.label}</a>,{" "}
          <a className="underline" href={SOURCES.cnpgMonitoring.url}>{SOURCES.cnpgMonitoring.label}</a> (kontrol: {CHECKED_ON}).
        </p>
      </section>

      <section className="card text-sm">
        <h2 className="mb-2 text-base font-semibold">{METHOD.steps.heading}</h2>
        <ol className="list-decimal space-y-1 pl-5">
          {STAGE_ORDER.map((k) => (
            <li key={k}><span className="font-medium">{STAGES[k].label}:</span> {STAGES[k].description}</li>
          ))}
        </ol>
        <h3 className="mt-4 font-semibold">Arıza türleri</h3>
        <ul className="mt-1 list-disc space-y-1 pl-5">
          {Object.entries(FAULTS).map(([k, f]) => (
            <li key={k}><span className="font-medium">{f.label}</span> (<code>{k}</code>): {f.description}</li>
          ))}
        </ul>
        <p className="mt-2 text-ink-2">
          {"Chaos Mesh'in pod-kill işleminde de bekleme süresi (gracePeriod) varsayılan olarak 0'dır;"}{" "}
          <a className="underline" href={SOURCES.chaosMeshPodChaos.url}>{SOURCES.chaosMeshPodChaos.label}</a> (kontrol: {CHECKED_ON}).
        </p>
        <h3 className="mt-4 font-semibold">{METHOD.whyNodePort.heading}</h3>
        <p className="mt-1">{METHOD.whyNodePort.text}</p>
      </section>

      <section className="card">
        <h2 className="mb-3 text-base font-semibold">Ölçülen değerler ve neden ölçtüğümüz</h2>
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
