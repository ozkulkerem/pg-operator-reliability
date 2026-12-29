"use client";

import ArchitectureDiagram from "@/components/ArchitectureDiagram";
import ScenarioCatalogue from "@/components/ScenarioCatalogue";
import { seconds } from "@/lib/format";
import { useT } from "@/lib/i18n";

function FreezeBars() {
  const O = useT().OVERVIEW;
  const max = Math.max(...O.freeze.rows.map((r) => r.total));
  return (
    <div className="mt-3 space-y-2 text-sm">
      <div className="flex gap-4 text-xs text-ink-2">
        <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm" style={{ background: "var(--axis)" }} />{O.freeze.decide}</span>
        <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm" style={{ background: "var(--accent)" }} />{O.freeze.act}</span>
      </div>
      {O.freeze.rows.map((r) => (
        <div key={r.label} className="grid grid-cols-[8rem_1fr_5rem] items-center gap-3"
          title={`${r.label}: ${O.freeze.decide} ${seconds(r.decide)}, ${O.freeze.act} ${seconds(r.total - r.decide)}`}>
          <span>{r.label}</span>
          <div className="flex h-4 gap-0.5">
            <div className="rounded-sm" style={{ width: `${(100 * r.decide) / max}%`, background: "var(--axis)" }} />
            <div className="rounded-sm" style={{ width: `${(100 * (r.total - r.decide)) / max}%`, minWidth: 2, background: "var(--accent)" }} />
          </div>
          <span className="num text-right font-medium">{seconds(r.total)}</span>
        </div>
      ))}
    </div>
  );
}

export default function OverviewPage() {
  const { CHECKED_ON, OVERVIEW: O, SOURCES, TARGETS, TEXT } = useT();
  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-semibold">{O.title}</h1>
        <p className="mt-2 max-w-3xl text-lg">{O.question}</p>
        <p className="mt-2 max-w-3xl text-sm text-ink-2">{O.intro}</p>
      </section>

      <section className="card">
        <h2 className="mb-3 text-base font-semibold">{O.architecture.heading}</h2>
        <ArchitectureDiagram />
        <dl className="mt-4 grid gap-x-6 gap-y-3 text-sm md:grid-cols-2">
          {O.architecture.parts.map((p) => (
            <div key={p.name}><dt className="font-medium">{p.name}</dt><dd className="text-ink-2">{p.text}</dd></div>
          ))}
        </dl>
      </section>

      <section className="card text-sm">
        <h2 className="text-base font-semibold">{O.managers.heading}</h2>
        <div className="overflow-x-auto">
          <table className="mt-3 w-full min-w-[640px]">
            <thead>
              <tr className="border-b border-[var(--border)] text-left">
                <th className="py-2 pr-3" />
                {["cnpg", "percona", "manual"].map((t) => <th key={t} className="py-2 pr-3 font-semibold">{TARGETS[t].label}</th>)}
              </tr>
            </thead>
            <tbody>
              {O.managers.rows.map(([head, ...cells]) => (
                <tr key={head} className="border-b border-[var(--border)] align-top last:border-0">
                  <th scope="row" className="py-2 pr-3 text-left font-normal text-ink-2">{head}</th>
                  {cells.map((c, i) => <td key={i} className="py-2 pr-3">{c}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-ink-2">{O.managers.note}</p>
        <p className="mt-2 text-xs text-ink-2">
          {TEXT.sources}: <a className="underline" href={SOURCES.cnpgFailover.url}>{SOURCES.cnpgFailover.label}</a>,{" "}
          <a className="underline" href={SOURCES.patroniHa.url}>{SOURCES.patroniHa.label}</a> ({TEXT.checked}: {CHECKED_ON}).
        </p>
      </section>

      <section className="card text-sm">
        <h2 className="text-base font-semibold">{O.steps.heading}</h2>
        <ol className="mt-3 space-y-2">
          {O.steps.items.map(([name, text], i) => (
            <li key={name} className="grid grid-cols-[1.5rem_1fr] gap-2 sm:grid-cols-[1.5rem_7rem_1fr]">
              <span className="num text-ink-2">{i + 1}.</span>
              <span className="font-medium">{name}</span>
              <span className="col-start-2 text-ink-2 sm:col-start-3">{text}</span>
            </li>
          ))}
        </ol>
      </section>

      <section className="card text-sm">
        <h2 className="text-base font-semibold">{O.freeze.heading}</h2>
        <p className="mt-1 text-xs text-ink-2">{O.freeze.help}</p>
        <FreezeBars />
        <p className="mt-3 text-ink-2">{O.freeze.note}</p>
      </section>

      <section className="card">
        <h2 className="text-base font-semibold">{O.catalogue.heading}</h2>
        <p className="mb-3 mt-1 text-xs text-ink-2">{O.catalogue.help}</p>
        <ScenarioCatalogue />
      </section>

      <section className="card text-sm">
        <h2 className="text-base font-semibold">{O.concepts.heading}</h2>
        <div className="mt-3 grid gap-6 md:grid-cols-3">
          {O.concepts.groups.map((g) => (
            <div key={g.title}>
              <h3 className="border-b border-[var(--border)] pb-1 font-semibold">{g.title}</h3>
              <dl className="mt-2 space-y-2.5">
                {g.items.map(([name, text]) => (
                  <div key={name}><dt className="font-medium">{name}</dt><dd className="text-ink-2">{text}</dd></div>
                ))}
              </dl>
            </div>
          ))}
        </div>
      </section>

      <section className="card text-sm">
        <h2 className="text-base font-semibold">{O.confusions.heading}</h2>
        <dl className="mt-3 space-y-3">
          {O.confusions.items.map(([q, a]) => (
            <div key={q}><dt className="font-medium">{q}</dt><dd className="mt-0.5 max-w-4xl text-ink-2">{a}</dd></div>
          ))}
        </dl>
      </section>
    </div>
  );
}
