"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { api, experimentHref, type Comparison, type ComparisonScenario, type Describe, type Tick } from "@/lib/api";
import { count, seconds } from "@/lib/format";
import { COMPARE } from "@/content/tr";
import { RUNBOOK_ACTIONS } from "@/components/ExperimentParts";

const T = COMPARE;
type Metrics = Comparison["metrics"];

/** Identity color of a target (categorical slots 1-3); a second variant of the same target is dashed. */
export function seriesColor(target: string): string {
  return `var(--series-${target}, var(--ink-2))`;
}

function dashOf(scenarios: ComparisonScenario[], s: ComparisonScenario): string | undefined {
  const same = scenarios.filter((x) => x.target === s.target);
  return same.indexOf(s) > 0 ? "5 3" : undefined;
}

export function SeriesKey({ s, dash }: { s: ComparisonScenario; dash?: string }) {
  return (
    <svg width={18} height={10} className="mr-1.5 inline-block align-middle" aria-hidden>
      <line x1={1} x2={17} y1={5} y2={5} stroke={seriesColor(s.target)} strokeWidth={2.5} strokeDasharray={dash} strokeLinecap="round" />
    </svg>
  );
}

function fmt(v: number | null | undefined, kind: string): string {
  if (v === null || v === undefined) return "—";
  if (kind === "s") return seconds(v);
  if (kind === "ms") return `${v.toLocaleString("tr-TR", { maximumFractionDigits: 1 })} ms`;
  return count(Math.round(v));
}

function StatCell({ stat, kind }: { stat: ComparisonScenario["stats"][string]; kind: string }) {
  if (!stat) return <span className="text-ink-2">—</span>;
  if (kind === "yes") {
    const s = stat as { count: number; n: number };
    return <span className="num">{s.count}/{s.n} koşu</span>;
  }
  if (kind === "text") {
    const s = stat as Record<string, number>;
    return <span>{Object.entries(s).map(([k, n]) => `${RUNBOOK_ACTIONS[k] ?? k} (${n})`).join(", ")}</span>;
  }
  const d = stat as Describe;
  return (
    <div className="num">
      <div className="font-medium">{fmt(d.mean, kind)}{d.sd !== null && <span className="font-normal text-ink-2"> ± {fmt(d.sd, kind)}</span>}</div>
      {d.ci95_low !== null && <div className="text-xs text-ink-2">[{fmt(d.ci95_low, kind)}; {fmt(d.ci95_high, kind)}]</div>}
      <div className="text-xs text-ink-2">ortanca {fmt(d.median, kind)} · {fmt(d.min, kind)}–{fmt(d.max, kind)}</div>
    </div>
  );
}

export function MetricTable({ group, metrics }: { group: Comparison["groups"][number]; metrics: Metrics }) {
  const rows = group.metrics.filter((m) => group.scenarios.some((s) => s.stats[m]));
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[640px] text-sm">
        <thead>
          <tr className="border-b border-[var(--border)] text-left align-bottom">
            <th className="py-2 pr-3 font-medium text-ink-2">{T.metric}</th>
            {group.scenarios.map((s) => (
              <th key={s.key} className="py-2 pr-3 font-semibold">
                <SeriesKey s={s} dash={dashOf(group.scenarios, s)} />{s.label}
                <div className="text-xs font-normal">
                  <Link className="text-ink-2 underline" href={experimentHref(s.experiment_id)}>{T.openExperiment}</Link>
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((m) => (
            <tr key={m} className="border-b border-[var(--border)] align-top last:border-0">
              <th scope="row" className="py-2 pr-3 text-left font-normal" title={metrics[m].help}>
                <span className="underline decoration-dotted decoration-[var(--axis)] underline-offset-4">{metrics[m].label}</span>
              </th>
              {group.scenarios.map((s) => (
                <td key={s.key} className="py-2 pr-3"><StatCell stat={s.stats[m]} kind={metrics[m].kind} /></td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const DOT = { rowH: 34, left: 150, right: 20, top: 8, bottom: 30 };

/** One row per scenario, one dot per run, a vertical tick at the median. Hover: run and value.
 *  Click: that run's write chart below. */
export function RunDots({ group, metric, kind, onPick, picked }: {
  group: Comparison["groups"][number]; metric: string; kind: string; onPick: (run: number) => void; picked: number;
}) {
  const [width, setWidth] = useState(800);
  const [hover, setHover] = useState<{ x: number; y: number; text: string } | null>(null);
  const all = group.scenarios.flatMap((s) => (s.values[metric] ?? []).filter((v): v is number => v !== null));
  const positive = all.filter((v) => v > 0);
  const canLog = positive.length === all.length && all.length > 0 && Math.max(...all) / Math.min(...all) > 20;
  const [log, setLog] = useState(true);
  const useLog = canLog && log;
  const H = DOT.top + DOT.rowH * group.scenarios.length + DOT.bottom;
  const innerW = width - DOT.left - DOT.right;

  const scale = useMemo(() => {
    const all = group.scenarios.flatMap((s) => (s.values[metric] ?? []).filter((v): v is number => v !== null));
    if (!all.length) return null;
    let lo = Math.min(...all), hi = Math.max(...all);
    if (useLog) {
      lo = Math.pow(10, Math.floor(Math.log10(lo)));
      hi = Math.pow(10, Math.ceil(Math.log10(hi)));
      const ticks: number[] = [];
      for (let v = lo; v <= hi * 1.001; v *= 10) ticks.push(v);
      return { x: (v: number) => DOT.left + ((Math.log10(v) - Math.log10(lo)) / (Math.log10(hi) - Math.log10(lo))) * innerW, ticks };
    }
    lo = Math.min(0, lo);
    const span = hi - lo || 1;
    const step = Math.pow(10, Math.floor(Math.log10(span / 4)));
    const nice = [1, 2, 5, 10].map((f) => f * step).find((s) => span / s <= 6) ?? step * 10;
    hi = Math.ceil(hi / nice) * nice || nice;
    const ticks: number[] = [];
    for (let v = lo; v <= hi + 1e-9; v += nice) ticks.push(v);
    return { x: (v: number) => DOT.left + ((v - lo) / (hi - lo)) * innerW, ticks };
  }, [group, metric, useLog, innerW]);

  return (
    <div className="relative" ref={(el) => { if (el && Math.abs(el.clientWidth - width) > 4) setWidth(el.clientWidth); }}>
      {canLog && (
        <div className="mb-1 flex gap-3 text-xs">
          {[true, false].map((v) => (
            <button key={String(v)} onClick={() => setLog(v)}
              className={`rounded px-2 py-0.5 ${log === v ? "bg-[var(--grid)] text-ink" : "text-ink-2"}`}>
              {v ? T.logScale : T.linScale}
            </button>
          ))}
        </div>
      )}
      <svg width={width} height={H} role="img" aria-label={T.dots} className="block">
        {scale?.ticks.map((v) => (
          <g key={v}>
            <line x1={scale.x(v)} x2={scale.x(v)} y1={DOT.top} y2={H - DOT.bottom} stroke="var(--grid)" />
            <text x={scale.x(v)} y={H - 10} textAnchor="middle" fontSize={11} fill="var(--ink-2)">
              {v.toLocaleString("tr-TR", { maximumFractionDigits: 3 })}
            </text>
          </g>
        ))}
        {group.scenarios.map((s, i) => {
          const cy = DOT.top + DOT.rowH * i + DOT.rowH / 2;
          const vs = s.values[metric] ?? [];
          const d = s.stats[metric] as Describe | null;
          const known = vs.filter((v) => v !== null);
          return (
            <g key={s.key}>
              <text x={DOT.left - 10} y={cy + 4} textAnchor="end" fontSize={12} fill="var(--ink)">{s.label}</text>
              {!known.length && (
                <text x={DOT.left + 4} y={cy + 4} fontSize={11} fontStyle="italic" fill="var(--ink-2)">{T.noValue}</text>
              )}
              {scale && d && (
                <line x1={scale.x(d.median)} x2={scale.x(d.median)} y1={cy - 12} y2={cy + 12} stroke="var(--ink)" strokeWidth={2} />
              )}
              {scale && vs.map((v, k) => {
                if (v === null) return null;
                const run = s.runs[k];
                const cx = scale.x(v);
                const y = cy + (-8 + (16 * k) / Math.max(vs.length - 1, 1));
                return (
                  <g key={k} className="cursor-pointer" onClick={() => onPick(run)}
                    onMouseEnter={() => setHover({ x: cx, y, text: `${s.label} · ${T.run} ${run}: ${fmt(v, kind)}` })}
                    onMouseLeave={() => setHover(null)}>
                    <circle cx={cx} cy={y} r={10} fill="transparent" />
                    <circle cx={cx} cy={y} r={run === picked ? 6 : 4.5} fill={seriesColor(s.target)}
                      stroke={run === picked ? "var(--ink)" : "var(--surface)"} strokeWidth={run === picked ? 1.5 : 2} />
                  </g>
                );
              })}
            </g>
          );
        })}
      </svg>
      {hover && (
        <div className="pointer-events-none absolute whitespace-nowrap rounded-md border border-[var(--border)] bg-surface px-2.5 py-1.5 text-xs shadow-sm num"
          style={{ left: Math.min(hover.x + 12, width - 240), top: hover.y + (canLog ? 30 : 4) }}>
          {hover.text}
        </div>
      )}
    </div>
  );
}

const W = { H: 260, left: 40, right: 16, top: 14, bottom: 30, bin: 1 };

/** Successful writes per second of the picked run, every scenario of the group on one time axis. */
export function WriteOverlay({ group, run }: { group: Comparison["groups"][number]; run: number }) {
  // Loaded data is tagged with the run and group it belongs to; anything else counts as still loading.
  const want = `${group.key}#${run}`;
  const [loaded, setLoaded] = useState<{ key: string; data: Record<string, { t: number; ok: number }[]> } | null>(null);
  const series = loaded?.key === want ? loaded.data : null;
  const [width, setWidth] = useState(900);
  const [hoverT, setHoverT] = useState<number | null>(null);

  useEffect(() => {
    let alive = true;
    Promise.all(group.scenarios.map((s) =>
      api.timeline(s.experiment_id, run).then((tl) => [s.key, perSecond(tl.ticks)] as const).catch(() => [s.key, []] as const),
    )).then((pairs) => { if (alive) setLoaded({ key: `${group.key}#${run}`, data: Object.fromEntries(pairs) }); });
    return () => { alive = false; };
  }, [group, run]);

  if (!series) return <p className="py-10 text-center text-sm text-ink-2">{T.loading}</p>;
  const pts = Object.values(series).flat();
  if (!pts.length) return <p className="py-10 text-center text-sm text-ink-2">{T.noValue}</p>;
  const xMin = -10;
  const xMax = Math.max(10, ...pts.map((p) => p.t + 1));
  const yMax = Math.max(1, ...pts.map((p) => p.ok));
  const innerW = width - W.left - W.right;
  const innerH = W.H - W.top - W.bottom;
  const x = (v: number) => W.left + ((v - xMin) / (xMax - xMin)) * innerW;
  const y = (v: number) => W.top + innerH - (v / yMax) * innerH;
  const step = xMax - xMin > 400 ? 60 : xMax - xMin > 150 ? 30 : xMax - xMin > 60 ? 10 : 5;
  const xTicks: number[] = [];
  for (let v = Math.ceil(xMin / step) * step; v <= xMax; v += step) xTicks.push(v);

  return (
    <div className="relative" ref={(el) => { if (el && Math.abs(el.clientWidth - width) > 4) setWidth(el.clientWidth); }}>
      <div className="mb-2 flex flex-wrap gap-x-5 gap-y-1 text-xs">
        {group.scenarios.map((s) => (
          <span key={s.key}><SeriesKey s={s} dash={dashOf(group.scenarios, s)} />{s.label}</span>
        ))}
      </div>
      <svg width={width} height={W.H} role="img" aria-label={T.writes} className="block"
        onMouseMove={(e) => {
          const r = (e.currentTarget as SVGSVGElement).getBoundingClientRect();
          const t = xMin + ((e.clientX - r.left - W.left) / innerW) * (xMax - xMin);
          setHoverT(t >= xMin && t <= xMax ? Math.floor(t) : null);
        }}
        onMouseLeave={() => setHoverT(null)}>
        {[0, 0.5, 1].map((f) => (
          <g key={f}>
            <line x1={W.left} x2={width - W.right} y1={y(yMax * f)} y2={y(yMax * f)} stroke="var(--grid)" />
            <text x={W.left - 6} y={y(yMax * f) + 4} textAnchor="end" fontSize={11} fill="var(--ink-2)">{Math.round(yMax * f)}</text>
          </g>
        ))}
        <line x1={W.left} x2={width - W.right} y1={y(0)} y2={y(0)} stroke="var(--axis)" />
        {xTicks.map((v) => (
          <text key={v} x={x(v)} y={W.H - 10} textAnchor="middle" fontSize={11} fill="var(--ink-2)">{v}</text>
        ))}
        <text x={width - W.right} y={W.H - 22} textAnchor="end" fontSize={11} fill="var(--ink-2)">s (T0 = 0)</text>
        <line x1={x(0)} x2={x(0)} y1={W.top} y2={y(0)} stroke="var(--ink)" strokeWidth={1.5} />
        <text x={x(0) + 4} y={W.top + 10} fontSize={11} fill="var(--ink)">T0</text>
        {group.scenarios.map((s) => {
          const data = (series[s.key] ?? []).filter((p) => p.t >= xMin);
          if (!data.length) return null;
          const d = data.map((p, i) => `${i ? "L" : "M"}${x(p.t + 0.5).toFixed(1)},${y(p.ok).toFixed(1)}`).join("");
          return <path key={s.key} d={d} fill="none" stroke={seriesColor(s.target)} strokeWidth={2}
            strokeDasharray={dashOf(group.scenarios, s)} strokeLinejoin="round" />;
        })}
        {hoverT !== null && <line x1={x(hoverT + 0.5)} x2={x(hoverT + 0.5)} y1={W.top} y2={y(0)} stroke="var(--ink-2)" strokeDasharray="2 3" />}
      </svg>
      {hoverT !== null && (
        <div className="pointer-events-none absolute rounded-md border border-[var(--border)] bg-surface px-2.5 py-1.5 text-xs shadow-sm"
          style={{ left: Math.min(x(hoverT) + 14, width - 230), top: 36 }}>
          <div className="num font-medium">{hoverT} … {hoverT + 1} s</div>
          {group.scenarios.map((s) => {
            const p = (series[s.key] ?? []).find((q) => q.t === hoverT);
            return (
              <div key={s.key} className="num">
                <SeriesKey s={s} dash={dashOf(group.scenarios, s)} />{s.label}: {p ? p.ok : 0} {T.perSecond}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

/** 0.25 s buckets → whole seconds; seconds without any successful write become explicit zeros. */
function perSecond(ticks: Tick[]): { t: number; ok: number }[] {
  if (!ticks.length) return [];
  const m = new Map<number, number>();
  for (const k of ticks) {
    const t = Math.floor(k.t_s / W.bin) * W.bin;
    m.set(t, (m.get(t) ?? 0) + k.ok);
  }
  const keys = [...m.keys()];
  const lo = Math.min(...keys), hi = Math.max(...keys);
  const out: { t: number; ok: number }[] = [];
  for (let t = lo; t <= hi; t += W.bin) out.push({ t, ok: m.get(t) ?? 0 });
  return out;
}
