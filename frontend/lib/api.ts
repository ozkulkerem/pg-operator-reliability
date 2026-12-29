// Typed client for the FastAPI backend (backend/pgrel/api/main.py).
import type { Lang } from "@/content";
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

/** Link to an experiment page (id in the query string, see app/experiments/view/page.tsx). */
export function experimentHref(id: string): string {
  return `/experiments/view?id=${encodeURIComponent(id)}`;
}

export type FaultKey =
  | "primary-pod-kill"
  | "primary-pod-delete-graceful"
  | "chaos-pod-kill"
  | "chaos-partition-peers"
  | "chaos-partition-full"
  | "node-freeze"
  | "minor-upgrade"
  | "minor-upgrade-switchover"
  | "backup-under-load"
  | "restore-latest"
  | "restore-latest-crash"
  | "restore-pitr";

export interface ClusterStatus {
  primary: string;
  target_primary: string;
  ready: number;
  desired: number;
  phase: string;
  healthy: boolean;
}

export interface ClusterInfo {
  target: string;
  active_target: string | null;
  available_targets: string[];
  switch: { running: boolean; target: string | null; log: string[]; error: string | null };
  cluster: string;
  namespace: string;
  status: ClusterStatus | null;
  settings: { smart_shutdown_timeout_s: number | null; lease_duration_s: number | null; lease_holder: string | null } | null;
  versions: { operator_image: string; postgres_image: string; patroni_version?: string } | null;
  error: string | null;
  busy: boolean;
  active_experiment: string | null;
  campaign_running?: string | null;
  links: { grafana: string; prometheus: string; dashboard_uid: string };
}

export interface ExperimentConfig {
  target: string;
  fault: FaultKey;
  repetitions: number;
  interval_s: number;
  warmup_s: number;
  warmup_max_s?: number | null;
  post_fault_s: number;
  rest_s: number;
  fault_duration_s?: number;
  smart_shutdown_timeout_s?: number | null;
  sync_replicas?: number | null;
  client_timeout_s?: number | null;
  dataset_mb?: number;
  pitr_after_s?: number;
  detection_s?: number;
  reaction_s?: number;
  group?: string;
}

export interface RunResult {
  run: number;
  timestamp: string;
  target: string;
  fault: FaultKey;
  old_primary: string;
  new_primary: string;
  target_selected_s: number | null;
  primary_switched_s: number | null;
  full_recovery_s: number | null;
  attempt_count: number;
  confirmed_writes: number;
  failed_writes: number;
  first_error_s: number | null;
  rto_write_s: number | null;
  outage_window_s: number | null;
  max_commit_gap_s?: number | null;
  longest_attempt_s?: number;
  rpo_lost_count: number;
  rpo_lost_span_s: number;
  ambiguous_writes: number;
  fault_healed_s?: number | null;
  healthy_reported_s?: number | null;
  replica_stuck?: boolean;
  stuck_replicas?: string[];
  warmup_s?: number;
  lost_before_switch?: number;
  split_brain_writes?: number;
  split_brain_window_s?: number;
  metrics_max_primaries?: number | null;
  error_types: Record<string, number>;
}

export interface Stat {
  median: number;
  min: number;
  max: number;
}

export interface Note {
  level: "info" | "warning";
  title: string;
  text: string;
  source?: string;
}

export interface ExperimentDetail {
  id: string;
  status: "running" | "done" | "failed" | "cancelled" | "incomplete";
  error: string | null;
  meta: {
    config: ExperimentConfig;
    started_at?: string;
    versions?: { operator_image: string; postgres_image: string };
    settings?: { smart_shutdown_timeout_s: number | null; lease_duration_s: number | null };
    migrated_from?: string;
  };
  runs: RunResult[];
  medians: Record<string, Stat | null>;
  interpretation: Note[];
  comments: { text: string; updated_at: string | null };
  live: boolean;
}

export interface ExperimentListItem {
  id: string;
  group: string;
  started_at: string | null;
  target: string;
  fault: FaultKey;
  repetitions: number;
  runs_done: number;
  status: ExperimentDetail["status"];
  median_rto_write_s: number | null;
  median_outage_window_s: number | null;
  lost_writes: number;
}

export interface StreamEvent {
  seq: number;
  ts: number;
  kind: string;
  run?: number;
  stage?: string;
  name?: string;
  t_s?: number | null;
  t_run_s?: number;
  detail?: string;
  status?: ClusterStatus | string;
  result?: RunResult;
  ok?: number;
  fail?: number;
  max_latency_ms?: number;
  error?: string | null;
  [key: string]: unknown;
}

export interface Tick {
  t_s: number; // seconds relative to T0
  ok: number;
  fail: number;
  max_latency_ms: number;
}

export interface RunTimeline {
  ticks: Tick[];
  events: { t_s: string; event: string; detail: string }[];
  summary: RunResult | null;
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, { cache: "no-store", ...init });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {
      /* body was not JSON */
    }
    throw new Error(`${res.status}: ${detail}`);
  }
  return res.json() as Promise<T>;
}

export interface ComponentCheck {
  key: string;
  ok: boolean;
  detail: string;
}

export interface CampaignScenario {
  key: string;
  label: string;
  target: string;
  fault: FaultKey;
  extra: Partial<Pick<ExperimentConfig, "fault_duration_s" | "sync_replicas" | "detection_s" | "reaction_s"
    | "warmup_s" | "warmup_max_s" | "dataset_mb" | "client_timeout_s">>;
  est_min: number;
  status: string;
  runs_done: number;
  errors: number;
  experiment_id: string | null;
}

export interface CampaignInfo {
  name: string;
  repetitions: number;
  running: boolean;
  groups: { key: string; title: string; what: string; why: string; scenarios: CampaignScenario[] }[];
}

/** One metric's statistics over the runs (backend stats.describe). */
export interface Describe {
  n: number; mean: number; median: number; min: number; max: number;
  sd: number | null; ci95_low: number | null; ci95_high: number | null;
}

export interface ComparisonScenario {
  key: string;
  label: string;
  target: string;
  experiment_id: string;
  runs: number[];
  /** kind s/n/ms: Describe; kind yes: {count, n}; kind text: {value: runs} */
  stats: Record<string, Describe | { count: number; n: number } | Record<string, number> | null>;
  values: Record<string, (number | null)[]>;
}

export interface Comparison {
  name: string;
  campaigns: string[];
  metrics: Record<string, { label: string; kind: "s" | "n" | "ms" | "yes" | "text"; help: string }>;
  groups: { key: string; title: string; what: string; why: string; metrics: string[]; scenarios: ComparisonScenario[] }[];
}

export const api = {
  comparison: (lang: Lang, campaign?: string) =>
    request<Comparison>(`/api/comparison?lang=${lang}${campaign ? `&campaign=${encodeURIComponent(campaign)}` : ""}`),
  campaign: (lang: Lang) => request<CampaignInfo>(`/api/campaign?lang=${lang}`),
  cluster: () => request<ClusterInfo>("/api/cluster"),
  components: (lang: Lang) =>
    request<{ api: { ok: boolean; busy: boolean }; components: ComponentCheck[] }>(`/api/components?lang=${lang}`),
  experiments: () => request<ExperimentListItem[]>("/api/experiments"),
  experiment: (id: string, lang: Lang) => request<ExperimentDetail>(`/api/experiments/${id}?lang=${lang}`),
  savedEvents: (id: string) => request<StreamEvent[]>(`/api/experiments/${id}/events`),
  timeline: (id: string, run: number) => request<RunTimeline>(`/api/experiments/${id}/runs/${run}/timeline`),
  start: (cfg: Omit<ExperimentConfig, "group">) =>
    request<{ id: string }>("/api/experiments", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cfg),
    }),
  activateTarget: (name: string) =>
    request<{ ok: boolean }>(`/api/targets/${name}/activate`, { method: "POST" }),
  cancel: (id: string) => request<{ ok: boolean }>(`/api/experiments/${id}/cancel`, { method: "POST" }),
  saveComment: (id: string, text: string) =>
    request<{ text: string; updated_at: string }>(`/api/experiments/${id}/comments`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    }),
  streamUrl: (id: string, after = 0) => `${API_URL}/api/experiments/${id}/stream?after=${after}`,
  downloadUrl: (id: string, file: string) =>
    `${API_URL}/api/experiments/${id}/download?file=${encodeURIComponent(file)}`,
};
