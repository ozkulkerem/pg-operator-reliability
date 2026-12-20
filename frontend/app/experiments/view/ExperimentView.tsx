"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import { api, type RunTimeline, type Tick } from "@/lib/api";
import { useExperiment } from "@/lib/useExperiment";
import { dateTime, seconds, shortImage } from "@/lib/format";
import { FAULTS, STAGES, STATUS, TARGETS, UI } from "@/content/tr";
import WriteChart from "@/components/WriteChart";
import {
  ClusterTimeline, CommentBox, GrafanaPanels, Interpretation, MedianTiles, MetricGlossary, OperationTable, ResultsTable, StageStepper,
} from "@/components/ExperimentParts";

const T = UI.experiment;
const GRAFANA_URL = process.env.NEXT_PUBLIC_GRAFANA_URL ?? "http://127.0.0.1:13000";

/** Outage = from the last success before the first failure to the next success. */
function outageFrom(ticks: Tick[]): { start: number; end: number } | null {
  const firstFail = ticks.findIndex((t) => t.fail > 0 && t.t_s >= 0);
  if (firstFail < 0) return null;
  let start = ticks[firstFail].t_s;
  for (let i = firstFail - 1; i >= 0; i--) if (ticks[i].ok > 0) { start = ticks[i].t_s + 0.25; break; }
  const nextOk = ticks.findIndex((t, i) => i > firstFail && t.ok > 0 && t.t_s > ticks[firstFail].t_s);
  if (nextOk < 0) return null;
  // the bucket that holds the first success after the outage
  return { start, end: ticks[nextOk].t_s };
}

export default function ExperimentView() {
  const id = useSearchParams().get("id") ?? "";
  if (!id) {
    return (
      <p className="text-ink-2">
        Deney seçilmedi. <Link href="/experiments" className="underline">Deneyler listesine dön</Link>
      </p>
    );
  }
  return <ExperimentBody key={id} id={id} />;
}

function ExperimentBody({ id }: { id: string }) {
  const x = useExperiment(id);
  const [selectedRun, setSelectedRun] = useState<number | null>(null);
  const [loaded, setLoaded] = useState<{ key: string; data: RunTimeline } | null>(null);
  const [cancelling, setCancelling] = useState(false);

  const runNo = selectedRun ?? x.currentRun;
  const run = runNo !== null ? x.runs[runNo] : undefined;
  const finishedRun = run?.result != null;

  // For a finished run, use the exact timeline computed from attempts.csv.
  const timelineKey = runNo !== null && finishedRun ? `${id}/${runNo}` : null;
  useEffect(() => {
    if (timelineKey === null || runNo === null) return;
    let alive = true;
    api.timeline(id, runNo).then((t) => alive && setLoaded({ key: timelineKey, data: t })).catch(() => undefined);
    return () => { alive = false; };
  }, [id, runNo, timelineKey]);
  const timeline = loaded && loaded.key === timelineKey ? loaded.data : null;

  const ticks = useMemo(() => timeline?.ticks ?? run?.ticks ?? [], [timeline, run]);
  // a long warm-up (300-600 s) would squeeze the interesting part: show its last minute only
  const chartTicks = useMemo(() => ticks.filter((t) => t.t_s >= -60), [ticks]);
  const outage = useMemo(() => outageFrom(ticks), [ticks]);

  if (x.error) return <p className="text-critical">✕ {x.error}</p>;
  if (!x.detail) return <p className="text-ink-2">{T.waiting}</p>;

  const d = x.detail;
  const cfg = d.meta.config;
  // Experiments run from the CLI have no event log: derive the Grafana range from the runs'
  // fault times (T0 wall clock) and their recovery times.
  const runTimes = d.runs
    .map((r) => ({ t0: Date.parse(r.timestamp), end: (r.full_recovery_s ?? 0) + (cfg.post_fault_s ?? 5) }))
    .filter((r) => !Number.isNaN(r.t0));
  const runRange = runTimes.length
    ? {
        from: Math.min(...runTimes.map((r) => r.t0)) - ((cfg.warmup_max_s ?? cfg.warmup_s ?? 10) + 5) * 1000,
        to: Math.max(...runTimes.map((r) => r.t0 + r.end * 1000)) + 10000,
      }
    : null;
  const status = x.live ? "running" : d.status;
  const runsDone = d.runs.length;
  const fault = FAULTS[cfg.fault];

  return (
    <div className="space-y-6">
      {/* header */}
      <section className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <Link href="/experiments" className="text-sm text-ink-2 underline">← {UI.list.title}</Link>
          <h1 className="mt-1 text-2xl font-semibold">{TARGETS[cfg.target]?.label ?? cfg.target} × {fault?.short ?? cfg.fault}</h1>
          <p className="mt-1 text-sm text-ink-2">
            <span className="font-mono">{d.id}</span> · {dateTime(d.meta.started_at)} · {STATUS[status]?.icon} {STATUS[status]?.label}
            {" · "}{T.run} {Math.min(x.currentRun ?? runsDone, cfg.repetitions)} / {cfg.repetitions}
          </p>
          {d.error && <p className="mt-1 text-sm text-critical">✕ {d.error}</p>}
        </div>
        {x.live && (
          <button onClick={async () => { setCancelling(true); await api.cancel(d.id).catch(() => undefined); }}
            disabled={cancelling} className="rounded-lg border border-[var(--border)] px-4 py-2 text-sm font-medium disabled:opacity-50">
            ■ {T.cancel}
          </button>
        )}
      </section>

      {/* explanation of what this experiment does */}
      <section className="card text-sm">
        <h2 className="text-base font-semibold">Bu deney ne yapıyor?</h2>
        <p className="mt-2">{fault?.description}</p>
        <p className="mt-2 text-ink-2">
          {`Yazıcı her ${Math.round(cfg.interval_s * 1000)} ms'de bir numaralı tek bir satır yazar.`} {cfg.warmup_max_s ? `${cfg.warmup_s}–${cfg.warmup_max_s} s arasında rastgele seçilen` : `${cfg.warmup_s} s`} ısınmadan sonra arıza verilir (T0).
          Küme yeniden sağlıklı olana kadar her değişiklik kaydedilir, sonra {cfg.post_fault_s} s daha yazılır ve onaylanmış her yazmanın tabloda olup olmadığı kontrol edilir.
          {d.meta.versions && <> Sürümler: <span className="font-mono">{shortImage(d.meta.versions.operator_image)}</span>, <span className="font-mono">{shortImage(d.meta.versions.postgres_image)}</span>.</>}
        </p>
        {d.meta.migrated_from && <p className="mt-2 text-ink-2">{T.migrated}</p>}
      </section>

      {/* stages */}
      <section className="card">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold">{T.stages}{runNo !== null && ` — ${T.run} ${runNo}`}</h2>
          {run?.stage && <span className="text-sm text-ink-2">● {STAGES[run.stage]?.label}: {STAGES[run.stage]?.description}</span>}
        </div>
        <div className="mt-3"><StageStepper run={run} fault={cfg.fault} /></div>
      </section>

      {/* live chart + cluster timeline */}
      <section className="card">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold">{T.liveChart}</h2>
          {Object.keys(x.runs).length > 1 && (
            <div className="flex gap-1 text-sm">
              {Object.keys(x.runs).map(Number).map((n) => (
                <button key={n} onClick={() => setSelectedRun(n)} className="rounded-md border px-2.5 py-1"
                  style={{ borderColor: n === runNo ? "var(--accent)" : "var(--border)" }}>{T.run} {n}</button>
              ))}
            </div>
          )}
        </div>
        <p className="mt-1 text-xs text-ink-2">{T.liveChartHelp}</p>
        <div className="mt-3"><WriteChart ticks={chartTicks} milestones={run?.milestones ?? []} outage={outage} /></div>
        <h3 className="mt-6 text-sm font-semibold">{T.timeline}</h3>
        <div className="mt-2">
          {run && run.clusterEvents.length > 0 ? <ClusterTimeline events={run.clusterEvents} /> : (
            timeline ? (
              <ol className="space-y-1 text-sm">
                {timeline.events.map((e, i) => (
                  <li key={i} className="grid grid-cols-[4.5rem_1fr] gap-3">
                    <span className="num text-right text-ink-2">{seconds(Number(e.t_s), 2)}</span>
                    <span className="font-mono text-[13px]">{e.event} {e.detail}</span>
                  </li>
                ))}
              </ol>
            ) : <p className="text-sm text-ink-2">{T.waiting}</p>
          )}
        </div>
      </section>

      {/* grafana */}
      <section className="card">
        <h2 className="text-base font-semibold">{T.grafana}</h2>
        <p className="mt-1 text-xs text-ink-2">{T.grafanaHelp}</p>
        <div className="mt-3">
          <GrafanaPanels grafanaUrl={GRAFANA_URL} live={x.live}
            from={x.firstEventTs ? x.firstEventTs * 1000 - 5000 : runRange?.from ?? null}
            to={x.lastEventTs ? x.lastEventTs * 1000 + 5000 : runRange?.to ?? null} />
        </div>
      </section>

      {/* results */}
      <section className="card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold">{T.results}</h2>
          {runsDone > 0 && (
            <div className="flex gap-3 text-sm">
              <a className="underline" href={api.downloadUrl(d.id, "summary.csv")}>{T.download}: summary.csv</a>
              {runNo !== null && finishedRun && (
                <a className="underline" href={api.downloadUrl(d.id, `run-${String(runNo).padStart(2, "0")}/attempts.csv`)}>attempts.csv ({T.run} {runNo})</a>
              )}
            </div>
          )}
        </div>
        {runsDone === 0 ? <p className="text-sm text-ink-2">{T.waiting}</p> : (
          <>
            <div>
              <h3 className="mb-2 text-xs text-ink-2">{T.medians}</h3>
              <MedianTiles medians={d.medians} />
            </div>
            <ResultsTable runs={d.runs} selected={runNo} onSelect={setSelectedRun} />
            <OperationTable runs={d.runs} />
          </>
        )}
      </section>

      {/* interpretation + comment */}
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card">
          <h2 className="text-base font-semibold">{T.interpretation}</h2>
          <p className="mt-1 text-xs text-ink-2">{T.interpretationHelp}</p>
          <div className="mt-3"><Interpretation notes={d.interpretation} /></div>
        </section>
        <section className="card">
          <h2 className="text-base font-semibold">{T.comment}</h2>
          <div className="mt-3"><CommentBox key={d.id} id={d.id} initial={d.comments} /></div>
        </section>
      </div>

      {/* glossary */}
      <details className="card">
        <summary className="cursor-pointer text-base font-semibold">Ölçülen değerler ve neden ölçtüğümüz</summary>
        <div className="mt-4"><MetricGlossary compact /></div>
      </details>
    </div>
  );
}
