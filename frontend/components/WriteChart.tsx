"use client";

import { useMemo, useState } from "react";
import type { Tick } from "@/lib/api";
import type { Milestone } from "@/lib/useExperiment";
import { seconds } from "@/lib/format";
import { useT } from "@/lib/i18n";

const TICK = 0.25;
const H = 220;
const M = { top: 26, right: 16, bottom: 30, left: 36 };

/** Stacked bars per 0.25 s bucket: successful (good) at the base, failed (critical) on top.
 *  One y-axis (attempts per bucket). T0 and milestones are vertical reference lines;
 *  the outage window is a light wash behind the bars. Hover shows the bucket's numbers. */
export default function WriteChart({ ticks, milestones, outage }: {
  ticks: Tick[];
  milestones: Milestone[];
  outage?: { start: number; end: number } | null;
}) {
  const { MILESTONES, UI, TEXT } = useT();
  const T = UI.experiment;
  const E = TEXT.experiment;
  const [hover, setHover] = useState<number | null>(null);
  const [width, setWidth] = useState(900);

  const geo = useMemo(() => {
    const xs = ticks.map((t) => t.t_s);
    const xMin = Math.min(-2, ...xs);
    const xMax = Math.max(5, ...xs.map((x) => x + TICK), ...milestones.map((m) => m.t_s + 1));
    const yMax = Math.max(1, ...ticks.map((t) => t.ok + t.fail));
    const innerW = width - M.left - M.right;
    const innerH = H - M.top - M.bottom;
    const x = (v: number) => M.left + ((v - xMin) / (xMax - xMin)) * innerW;
    const y = (v: number) => M.top + innerH - (v / yMax) * innerH;
    const step = xMax - xMin > 120 ? 20 : xMax - xMin > 50 ? 10 : 5;
    const xTicks: number[] = [];
    for (let v = Math.ceil(xMin / step) * step; v <= xMax; v += step) xTicks.push(v);
    return { xMin, xMax, yMax, x, y, innerH, xTicks, barW: Math.max(1, x(TICK) - x(0) - 1) };
  }, [ticks, milestones, width]);

  if (ticks.length === 0) {
    return <p className="py-10 text-center text-sm text-ink-2">{T.waiting}</p>;
  }
  const { x, y, yMax, xTicks, barW } = geo;
  const hovered = hover !== null ? ticks[hover] : null;

  return (
    <div className="relative" ref={(el) => { if (el && Math.abs(el.clientWidth - width) > 4) setWidth(el.clientWidth); }}>
      <svg width={width} height={H} role="img" aria-label={T.liveChart} className="block">
        {/* gridlines + y labels (recessive) */}
        {[0, 0.5, 1].map((f) => (
          <g key={f}>
            <line x1={M.left} x2={width - M.right} y1={y(yMax * f)} y2={y(yMax * f)} stroke="var(--grid)" strokeWidth={1} />
            <text x={M.left - 6} y={y(yMax * f) + 4} textAnchor="end" fontSize={11} fill="var(--ink-2)">{Math.round(yMax * f)}</text>
          </g>
        ))}
        {/* outage wash */}
        {outage && (
          <g>
            <rect x={x(outage.start)} y={M.top} width={Math.max(1, x(outage.end) - x(outage.start))} height={geo.innerH} fill="var(--critical-wash)" />
            <text x={(x(outage.start) + x(outage.end)) / 2} y={M.top + 14} textAnchor="middle" fontSize={11} fill="var(--ink-2)">
              {E.outage} {seconds(outage.end - outage.start)}
            </text>
          </g>
        )}
        {/* bars */}
        {ticks.map((t, i) => {
          const x0 = x(t.t_s);
          return (
            <g key={i}>
              {t.ok > 0 && <rect x={x0} y={y(t.ok)} width={barW} height={y(0) - y(t.ok)} fill="var(--good)" />}
              {t.fail > 0 && <rect x={x0} y={y(t.ok + t.fail)} width={barW} height={y(t.ok) - y(t.ok + t.fail)} fill="var(--critical)" />}
              <rect x={x0 - 1} y={M.top} width={barW + 2} height={geo.innerH} fill="transparent"
                onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)} />
            </g>
          );
        })}
        {/* baseline + x axis */}
        <line x1={M.left} x2={width - M.right} y1={y(0)} y2={y(0)} stroke="var(--axis)" />
        {xTicks.map((v) => (
          <text key={v} x={x(v)} y={H - 10} textAnchor="middle" fontSize={11} fill="var(--ink-2)">{v}</text>
        ))}
        <text x={width - M.right} y={H - 10} textAnchor="end" fontSize={11} fill="var(--ink-2)" dx={-2} dy={-12}>s (T0 = 0)</text>
        {/* T0 */}
        <line x1={x(0)} x2={x(0)} y1={M.top - 8} y2={y(0)} stroke="var(--ink)" strokeWidth={1.5} />
        <text x={x(0) + 4} y={M.top - 12} fontSize={11} fill="var(--ink)">{E.t0}</text>
        {/* milestones: numbered markers, names listed below to avoid label collisions */}
        {milestones.map((m, i) => (
          <g key={m.name + i}>
            <line x1={x(m.t_s)} x2={x(m.t_s)} y1={M.top - 2} y2={y(0)} stroke="var(--ink-2)" strokeDasharray="3 3" />
            <circle cx={x(m.t_s)} cy={M.top - 8} r={7} fill="var(--surface)" stroke="var(--ink-2)" />
            <text x={x(m.t_s)} y={M.top - 4.5} textAnchor="middle" fontSize={9.5} fill="var(--ink)">{i + 1}</text>
          </g>
        ))}
        {hovered && <rect x={x(hovered.t_s) - 1} y={M.top} width={barW + 2} height={geo.innerH} fill="none" stroke="var(--ink-2)" />}
      </svg>
      {hovered && (
        <div className="pointer-events-none absolute rounded-md border border-[var(--border)] bg-surface px-2.5 py-1.5 text-xs shadow-sm"
          style={{ left: Math.min(x(hovered.t_s) + 10, width - 170), top: 30 }}>
          <div className="font-medium num">{seconds(hovered.t_s, 2)} … {seconds(hovered.t_s + TICK, 2)}</div>
          <div className="num">✓ {T.success}: {hovered.ok}</div>
          <div className="num">✕ {T.failure}: {hovered.fail}</div>
          <div className="num text-ink-2">{E.longestAttempt}: {hovered.max_latency_ms} ms</div>
        </div>
      )}
      <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-xs text-ink-2">
        <span><Swatch color="var(--good)" /> ✓ {T.success}</span>
        <span><Swatch color="var(--critical)" /> ✕ {T.failure}</span>
        {milestones.map((m, i) => (
          <span key={m.name + i} className="num">({i + 1}) {MILESTONES[m.name] ?? m.name}: {seconds(m.t_s)}</span>
        ))}
      </div>
    </div>
  );
}

function Swatch({ color }: { color: string }) {
  return <span className="mr-1 inline-block h-2.5 w-2.5 rounded-sm align-middle" style={{ background: color }} />;
}
