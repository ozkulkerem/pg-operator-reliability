import ComponentStatus from "@/components/ComponentStatus";
import { GUIDE, PROGRESS, type Progress } from "@/content/tr";

function Badge({ status }: { status: Progress }) {
  const p = PROGRESS[status];
  return (
    <span className="inline-flex items-center gap-1 whitespace-nowrap text-xs font-medium" style={{ color: p.color }}>
      <span aria-hidden>{p.icon}</span>
      <span className="text-ink">{p.label}</span>
    </span>
  );
}

const IMPACT = {
  yes: "✓ Evet, etkilenmez",
  cli: "✓ Komut satırıyla",
  no: "✕ Hayır",
};

export default function GuidePage() {
  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-semibold">{GUIDE.title}</h1>
        <p className="mt-2 max-w-3xl text-sm text-ink-2">{GUIDE.intro}</p>
      </section>

      {/* live state */}
      <section className="card">
        <h2 className="text-base font-semibold">{GUIDE.liveTitle}</h2>
        <p className="mt-1 text-xs text-ink-2">{GUIDE.liveHelp}</p>
        <div className="mt-3"><ComponentStatus /></div>
      </section>

      {/* layers */}
      <section className="card">
        <h2 className="text-base font-semibold">Katmanlar</h2>
        <ol className="mt-3 space-y-1.5 text-sm">
          {GUIDE.layers.map((l) => (
            <li key={l.n} className="grid grid-cols-[2rem_1fr] items-center gap-3 sm:grid-cols-[2rem_18rem_1fr_8rem]">
              <span className="num flex h-7 w-7 items-center justify-center rounded-full border border-[var(--border)] text-xs">{l.n}</span>
              <span className="font-medium">{l.name}</span>
              <span className="text-ink-2">{l.role}</span>
              <span className="font-mono text-xs text-ink-2">{l.by}</span>
            </li>
          ))}
        </ol>
      </section>

      {/* scripts */}
      <section className="card space-y-5">
        <h2 className="text-base font-semibold">Başlatma komutları: hangisi neyi başlatır, neden?</h2>
        {GUIDE.scripts.map((s) => (
          <div key={s.name}>
            <h3 className="font-mono text-sm font-semibold">{s.name}</h3>
            <p className="mt-1 text-sm text-ink-2">{s.when}</p>
            <table className="mt-2 w-full text-sm">
              <thead>
                <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
                  <th className="w-1/2 py-1.5 pr-3 font-medium">Ne başlatır / kurar</th>
                  <th className="py-1.5 font-medium">Neden önemli</th>
                </tr>
              </thead>
              <tbody>
                {s.steps.map(([what, why]) => (
                  <tr key={what} className="border-b border-[var(--border)] align-top last:border-0">
                    <td className="py-1.5 pr-3 font-mono text-[12.5px]">{what}</td>
                    <td className="py-1.5">{why}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ))}
      </section>

      {/* impact */}
      <section className="card">
        <h2 className="text-base font-semibold">{GUIDE.impact.title}</h2>
        <table className="mt-3 w-full text-sm">
          <thead>
            <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
              <th className="py-1.5 pr-3 font-medium">Kapalı olan</th>
              <th className="py-1.5 pr-3 font-medium">Ne olur</th>
              <th className="py-1.5 font-medium">Ölçüm yapılabilir mi?</th>
            </tr>
          </thead>
          <tbody>
            {GUIDE.impact.rows.map(([what, effect, can]) => (
              <tr key={what} className="border-b border-[var(--border)] last:border-0">
                <td className="py-1.5 pr-3 font-medium">{what}</td>
                <td className="py-1.5 pr-3">{effect}</td>
                <td className="py-1.5" style={{ color: can === "no" ? "var(--critical)" : "var(--good-text)" }}>{IMPACT[can]}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="mt-3 text-sm text-ink-2">{GUIDE.impact.note}</p>
      </section>

      {/* daily */}
      <section className="card">
        <h2 className="text-base font-semibold">{GUIDE.daily.title}</h2>
        <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm">
          {GUIDE.daily.steps.map((s) => <li key={s}>{s}</li>)}
        </ol>
      </section>

      {/* roadmap */}
      <section className="card">
        <h2 className="text-base font-semibold">{GUIDE.roadmapTitle}</h2>
        <p className="mt-1 text-xs text-ink-2">{GUIDE.roadmapHelp}</p>
        <table className="mt-3 w-full text-sm">
          <thead>
            <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
              <th className="py-1.5 pr-3 font-medium">Örnek</th>
              <th className="py-1.5 pr-3 font-medium">İçerik</th>
              <th className="py-1.5 font-medium">Durum</th>
            </tr>
          </thead>
          <tbody>
            {GUIDE.roadmap.map((r) => (
              <tr key={r.n} className="border-b border-[var(--border)] align-top last:border-0">
                <td className="num py-2 pr-3 font-medium">{r.n}</td>
                <td className="py-2 pr-3"><span className="font-medium">{r.title}</span><div className="text-ink-2">{r.detail}</div></td>
                <td className="py-2"><Badge status={r.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {/* forms */}
      <section className="card">
        <h2 className="text-base font-semibold">{GUIDE.formsTitle}</h2>
        <p className="mt-1 text-xs text-ink-2">{GUIDE.formsHelp}</p>
        <table className="mt-3 w-full text-sm">
          <thead>
            <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
              <th className="py-1.5 pr-3 font-medium">Formda yazan</th>
              <th className="py-1.5 pr-3 font-medium">Durum</th>
              <th className="py-1.5 font-medium">Not</th>
            </tr>
          </thead>
          <tbody>
            {GUIDE.forms.map((f) => (
              <tr key={f.item} className="border-b border-[var(--border)] align-top last:border-0">
                <td className="py-2 pr-3">{f.item}</td>
                <td className="py-2 pr-3"><Badge status={f.status} /></td>
                <td className="py-2 text-ink-2">{f.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}
