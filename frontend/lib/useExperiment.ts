"use client";

import type { Lang } from "@/content";
import { useCallback, useEffect, useRef, useState } from "react";
import { api, type ClusterStatus, type ExperimentDetail, type RunResult, type StreamEvent, type Tick } from "./api";

export interface Milestone {
  name: string;
  t_s: number;
  detail?: string;
}

export interface ClusterEvent {
  t_s: number | null;
  status: ClusterStatus;
}

export interface RunState {
  run: number;
  stage: string | null;
  completedStages: string[];
  resetDetail: string | null; // last step of the reset stage (operations only)
  plannedWarmup: number | null; // this run's warm-up (random warm-ups differ per run)
  faultOffset: number | null; // seconds from writer start to T0
  ticks: Tick[]; // live ticks, relative to T0 (estimated before the fault)
  milestones: Milestone[];
  clusterEvents: ClusterEvent[];
  result: RunResult | null;
}

export interface ExperimentState {
  detail: ExperimentDetail | null;
  runs: Record<number, RunState>;
  currentRun: number | null;
  live: boolean;
  firstEventTs: number | null;
  lastEventTs: number | null;
  error: string | null;
  reload: () => void;
}

const KINDS = [
  "experiment_started",
  "stage",
  "reset",
  "cluster",
  "writer_started",
  "fault_injected",
  "milestone",
  "write_tick",
  "run_result",
  "experiment_finished",
];

function emptyRun(run: number): RunState {
  return { run, stage: null, completedStages: [], resetDetail: null, plannedWarmup: null, faultOffset: null, ticks: [], milestones: [], clusterEvents: [], result: null };
}

function applyEvent(runs: Record<number, RunState>, e: StreamEvent, warmup: number): Record<number, RunState> {
  if (e.run === undefined) return runs;
  const prev = runs[e.run] ?? emptyRun(e.run);
  const r: RunState = { ...prev };
  switch (e.kind) {
    case "stage":
      if (r.stage && r.stage !== e.stage && !r.completedStages.includes(r.stage)) {
        r.completedStages = [...r.completedStages, r.stage];
      }
      r.stage = e.stage ?? null;
      break;
    case "reset":
      r.resetDetail = e.detail ?? null;
      break;
    case "writer_started":
      r.plannedWarmup = typeof e.warmup_s === "number" ? e.warmup_s : null;
      break;
    case "fault_injected":
      r.faultOffset = e.t_run_s ?? null;
      // re-base ticks that were placed with the warm-up estimate
      if (r.faultOffset !== null) {
        const shift = (r.plannedWarmup ?? warmup) - r.faultOffset;
        r.ticks = r.ticks.map((t) => ({ ...t, t_s: Math.round((t.t_s + shift) * 100) / 100 }));
      }
      break;
    case "write_tick": {
      const offset = r.faultOffset ?? r.plannedWarmup ?? warmup;
      r.ticks = [...r.ticks, { t_s: Math.round(((e.t_run_s ?? 0) - offset) * 100) / 100, ok: e.ok ?? 0, fail: e.fail ?? 0, max_latency_ms: e.max_latency_ms ?? 0 }];
      break;
    }
    case "milestone":
      r.milestones = [...r.milestones, { name: e.name ?? "", t_s: e.t_s ?? 0, detail: e.detail }];
      break;
    case "cluster":
      if (typeof e.status === "object" && e.status) r.clusterEvents = [...r.clusterEvents, { t_s: e.t_s ?? null, status: e.status }];
      break;
    case "run_result":
      r.result = e.result ?? null;
      if (r.stage && !r.completedStages.includes(r.stage)) r.completedStages = [...r.completedStages, r.stage];
      r.stage = null;
      break;
  }
  return { ...runs, [e.run]: r };
}

export function useExperiment(id: string, lang: Lang): ExperimentState {
  const [detail, setDetail] = useState<ExperimentDetail | null>(null);
  const [runs, setRuns] = useState<Record<number, RunState>>({});
  const [currentRun, setCurrentRun] = useState<number | null>(null);
  const [live, setLive] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [firstEventTs, setFirst] = useState<number | null>(null);
  const [lastEventTs, setLast] = useState<number | null>(null);
  const [version, setVersion] = useState(0);
  const warmupRef = useRef(10);
  // The interpretation text comes from the API in the panel language.
  const langRef = useRef(lang);

  const reload = useCallback(() => setVersion((v) => v + 1), []);

  useEffect(() => {
    if (langRef.current === lang) return;
    langRef.current = lang;
    let alive = true;
    api.experiment(id, lang).then((d) => alive && setDetail(d)).catch(() => undefined);
    return () => { alive = false; };
  }, [id, lang]);

  useEffect(() => {
    let source: EventSource | null = null;
    let cancelled = false;

    const refresh = () => {
      const asked = langRef.current;
      api.experiment(id, asked).then((d) => !cancelled && asked === langRef.current && setDetail(d)).catch(() => undefined);
    };

    const handle = (e: StreamEvent) => {
      setFirst((f) => f ?? e.ts);
      setLast(e.ts);
      if (e.run !== undefined) setCurrentRun(e.run);
      if (e.kind === "run_result") {
        refresh();
      }
      if (e.kind === "experiment_finished") {
        setLive(false);
        source?.close();
        refresh();
      }
      setRuns((prev) => applyEvent(prev, e, warmupRef.current));
    };

    (async () => {
      try {
        const asked = langRef.current;
        const d = await api.experiment(id, asked);
        if (cancelled) return;
        // If the language changed meanwhile, the language effect has fetched the right text.
        if (asked === langRef.current) setDetail(d);
        warmupRef.current = d.meta.config?.warmup_s ?? 10;
        setRuns({});
        if (d.live) {
          setLive(true);
          source = new EventSource(api.streamUrl(id, 0));
          for (const kind of KINDS) {
            source.addEventListener(kind, (msg) => handle(JSON.parse((msg as MessageEvent).data)));
          }
          source.onerror = () => {
            /* the browser reconnects automatically; Last-Event-ID resumes the log */
          };
        } else {
          const events = await api.savedEvents(id);
          if (cancelled) return;
          let acc: Record<number, RunState> = {};
          for (const e of events) acc = applyEvent(acc, e, warmupRef.current);
          // runs without an event log (migrated results): fill from summaries
          for (const r of d.runs) {
            acc[r.run] = { ...(acc[r.run] ?? emptyRun(r.run)), result: r };
            if (acc[r.run].milestones.length === 0) {
              const m: Milestone[] = [];
              if (r.target_selected_s != null) m.push({ name: "target_primary_selected", t_s: r.target_selected_s });
              if (r.primary_switched_s != null) m.push({ name: "primary_switched", t_s: r.primary_switched_s });
              if (r.full_recovery_s != null) m.push({ name: "cluster_healthy", t_s: r.full_recovery_s });
              acc[r.run] = { ...acc[r.run], milestones: m };
            }
          }
          setRuns(acc);
          setFirst(events[0]?.ts ?? null);
          setLast(events.at(-1)?.ts ?? null);
          setCurrentRun(d.runs.length ? d.runs.length : null);
          setLive(false);
        }
      } catch (err) {
        if (!cancelled) setError((err as Error).message);
      }
    })();

    return () => {
      cancelled = true;
      source?.close();
    };
  }, [id, version]);

  return { detail, runs, currentRun, live, firstEventTs, lastEventTs, error, reload };
}
