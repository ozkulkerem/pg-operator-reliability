"use client";

import { useT } from "@/lib/i18n";

// Schematic (not to scale) of one run: who measures what, and where each metric starts and ends.
// Positions are fixed x coordinates in a 1000-wide viewBox.
const X = { start: 100, t0: 300, lastOk: 326, firstError: 334, selected: 500, switched: 600, t1: 680, t2: 860, end: 980 };
const WRITER_Y = 70;
const OBSERVER_Y = 132;

function ticks(from: number, to: number, step = 14) {
  const out: number[] = [];
  for (let x = from; x <= to; x += step) out.push(x);
  return out;
}

function Span({ y, from, to, label }: { y: number; from: number; to: number; label: string }) {
  return (
    <g>
      <line x1={from} x2={to} y1={y} y2={y} stroke="var(--ink)" strokeWidth={1.5} />
      <line x1={from} x2={from} y1={y - 6} y2={y + 6} stroke="var(--ink)" strokeWidth={1.5} />
      <line x1={to} x2={to} y1={y - 6} y2={y + 6} stroke="var(--ink)" strokeWidth={1.5} />
      <text x={(from + to) / 2} y={y - 8} textAnchor="middle" fontSize={13} fill="var(--ink)">
        {label}
      </text>
    </g>
  );
}

function Marker({ x, label }: { x: number; label: string }) {
  return (
    <g>
      <line x1={x} x2={x} y1={28} y2={262} stroke="var(--ink-2)" strokeWidth={1} strokeDasharray="4 4" />
      <text x={x} y={20} textAnchor="middle" fontSize={13} fontWeight={600} fill="var(--ink)">
        {label}
      </text>
    </g>
  );
}

function ObserverDot({ x, label }: { x: number; label: string }) {
  return (
    <g>
      <circle cx={x} cy={OBSERVER_Y} r={6} fill="var(--accent)" stroke="var(--surface)" strokeWidth={2} />
      <text x={x} y={OBSERVER_Y + 22} textAnchor="middle" fontSize={12} fill="var(--ink-2)">
        {label}
      </text>
    </g>
  );
}

export default function MeasurementDiagram({ fault }: { fault: string }) {
  const { FAULTS, MEASUREMENT: M } = useT();
  const f = FAULTS[fault];
  return (
    <details open className="mt-3 rounded-lg border border-[var(--border)] p-4">
      <summary className="cursor-pointer text-sm font-semibold">{M.title}</summary>
      <p className="mt-2 max-w-4xl text-sm text-ink-2">{M.intro}</p>

      <ol className="mt-3 grid gap-3 md:grid-cols-2 xl:grid-cols-4">
        {M.actors.map((a) => (
          <li key={a.n} className="rounded-lg border border-[var(--border)] p-3 text-sm">
            <div className="font-semibold">
              <span className="mr-1.5 inline-flex h-5 w-5 items-center justify-center rounded-full bg-[var(--accent)] text-xs text-white">
                {a.n}
              </span>
              {a.name}
            </div>
            <p className="mt-1 text-ink-2">{a.does}</p>
            {a.n === "2" && f && (
              <p className="mt-1">
                <span className="font-medium">{M.selectedFault}:</span> {f.short} — <span className="text-ink-2">{f.description}</span>
              </p>
            )}
            <p className="mt-1 font-mono text-xs text-ink-2">{a.output}</p>
          </li>
        ))}
      </ol>

      <h3 className="mt-4 text-sm font-semibold">{M.timelineTitle}</h3>
      <div className="mt-2 overflow-x-auto">
        <svg viewBox="0 0 1000 272" className="min-w-[640px] w-full" role="img" aria-label={M.timelineTitle}>
          {/* lanes */}
          <text x={8} y={WRITER_Y + 4} fontSize={13} fontWeight={600} fill="var(--ink)">{M.lanes.writer}</text>
          <text x={8} y={OBSERVER_Y + 4} fontSize={13} fontWeight={600} fill="var(--ink)">{M.lanes.observer}</text>

          {/* failure region */}
          <rect x={X.lastOk} y={WRITER_Y - 18} width={X.t1 - X.lastOk} height={36} fill="var(--critical-wash)" rx={4} />

          {/* writer ticks: ok before T0 (and a moment after), failing/hanging, ok again after T1 */}
          {ticks(X.start + 6, X.lastOk).map((x) => (
            <line key={`a${x}`} x1={x} x2={x} y1={WRITER_Y - 12} y2={WRITER_Y + 12} stroke="var(--good)" strokeWidth={2} strokeLinecap="round" />
          ))}
          {ticks(X.firstError, X.t1 - 6).map((x) => (
            <line key={`f${x}`} x1={x} x2={x} y1={WRITER_Y - 6} y2={WRITER_Y + 6} stroke="var(--critical)" strokeWidth={2} strokeLinecap="round" />
          ))}
          {ticks(X.t1, X.end).map((x) => (
            <line key={`b${x}`} x1={x} x2={x} y1={WRITER_Y - 12} y2={WRITER_Y + 12} stroke="var(--good)" strokeWidth={2} strokeLinecap="round" />
          ))}
          <text x={(X.start + X.t0) / 2} y={WRITER_Y + 32} textAnchor="middle" fontSize={12} fill="var(--ink-2)">{M.marks.warmup}</text>
          <text x={X.firstError} y={WRITER_Y + 32} fontSize={12} fill="var(--ink-2)">← {M.marks.firstError}</text>

          {/* observer lane */}
          <line x1={X.start} x2={X.end} y1={OBSERVER_Y} y2={OBSERVER_Y} stroke="var(--axis)" strokeWidth={1} />
          <ObserverDot x={X.selected} label={M.marks.selected} />
          <ObserverDot x={X.switched} label={M.marks.switched} />
          <ObserverDot x={X.t2} label={M.marks.allReady} />

          {/* moments */}
          <Marker x={X.t0} label={M.marks.t0} />
          <Marker x={X.t1} label={M.marks.t1} />
          <Marker x={X.t2} label={M.marks.t2} />

          {/* metrics */}
          <Span y={190} from={X.lastOk} to={X.t1} label={M.spans.gap} />
          <Span y={224} from={X.t0} to={X.t1} label={M.spans.rto} />
          <Span y={258} from={X.t0} to={X.t2} label={M.spans.recovery} />
        </svg>
      </div>
      <div className="mt-1 flex flex-wrap gap-4 text-xs text-ink-2">
        <span><span className="mr-1 inline-block h-3 w-0.5 bg-[var(--good)] align-middle" />{M.legend.ok}</span>
        <span><span className="mr-1 inline-block h-2 w-0.5 bg-[var(--critical)] align-middle" />{M.legend.fail}</span>
        <span><span className="mr-1 inline-block h-2.5 w-2.5 rounded-full bg-[var(--accent)] align-middle" />{M.lanes.observer}</span>
      </div>
      <p className="mt-2 max-w-4xl text-xs text-ink-2">{M.timelineNote}</p>

      <h3 className="mt-4 text-sm font-semibold">{M.verifyTitle}</h3>
      <ul className="mt-2 grid gap-3 md:grid-cols-3">
        {M.verify.map((v) => (
          <li key={v.name} className="rounded-lg border border-[var(--border)] p-3 text-sm">
            <div className="font-medium">{v.name}</div>
            <p className="mt-1 text-ink-2">{v.how}</p>
          </li>
        ))}
      </ul>
      <p className="mt-3 text-xs text-ink-2">{M.limits}</p>
    </details>
  );
}
