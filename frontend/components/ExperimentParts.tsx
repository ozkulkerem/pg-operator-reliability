"use client";

import { useState } from "react";
import { api, type ExperimentDetail, type Note, type RunResult, type Stat } from "@/lib/api";
import type { ClusterEvent, RunState } from "@/lib/useExperiment";
import { count, dateTime, seconds } from "@/lib/format";
import { BACKUP_FAULTS, METRICS, STAGE_ORDER, STAGES, UI, UPGRADE_FAULTS } from "@/content/tr";

const T = UI.experiment;

/* ------------------------------------------------------------ stages */
export function StageStepper({ run, fault }: { run: RunState | undefined; fault: string }) {
  // Operations rebuild the cluster before every run; that stage takes minutes, so it is shown.
  const hasReset = UPGRADE_FAULTS.includes(fault) || BACKUP_FAULTS.includes(fault);
  const order = hasReset ? ["reset", ...STAGE_ORDER] : STAGE_ORDER;
  return (
    <>
    <ol className={`grid gap-2 sm:grid-cols-4 ${hasReset ? "lg:grid-cols-9" : "lg:grid-cols-8"}`}>
      {order.map((key, i) => {
        const done = run?.result != null || (run?.completedStages.includes(key) ?? false);
        const active = run?.result == null && run?.stage === key;
        const state = active ? "active" : done ? "done" : "todo";
        return (
          <li key={key} title={STAGES[key].description}
            className="rounded-lg border px-2.5 py-2 text-xs"
            style={{
              borderColor: active ? "var(--accent)" : "var(--border)",
              background: active ? "color-mix(in srgb, var(--accent) 10%, transparent)" : undefined,
              opacity: state === "todo" ? 0.55 : 1,
            }}>
            <div className="flex items-center gap-1.5 font-medium">
              <span aria-hidden className="num">{state === "done" ? "✓" : active ? "●" : i + 1}</span>
              {STAGES[key].label}
            </div>
            <div className="mt-1 hidden text-[11px] leading-snug text-ink-2 lg:block">{STAGES[key].description}</div>
          </li>
        );
      })}
    </ol>
    {run?.stage === "reset" && run.resetDetail && (
      <p className="mt-2 text-xs text-ink-2">{T.resetNow}: <span className="font-mono">{run.resetDetail}</span></p>
    )}
    </>
  );
}

/* ------------------------------------------------------------ cluster timeline */
export function ClusterTimeline({ events }: { events: ClusterEvent[] }) {
  if (events.length === 0) return <p className="text-sm text-ink-2">{T.waiting}</p>;
  return (
    <ol className="space-y-1.5 text-sm">
      {events.map((e, i) => (
        <li key={i} className="grid grid-cols-[4.5rem_1fr] gap-3">
          <span className="num text-right text-ink-2">{e.t_s === null ? "önce" : seconds(e.t_s, 2)}</span>
          <span>
            <span className="font-mono text-[13px]">{e.status.primary}</span>
            {e.status.target_primary && e.status.target_primary !== e.status.primary && (
              <span className="font-mono text-[13px] text-ink-2"> → {e.status.target_primary}</span>
            )}
            <span className="text-ink-2"> · {e.status.ready}/{e.status.desired} hazır · {e.status.phase}</span>
          </span>
        </li>
      ))}
    </ol>
  );
}

/* ------------------------------------------------------------ results */
const COLUMNS: { key: keyof RunResult; label: string; kind: "s" | "n" }[] = [
  { key: "first_error_s", label: "İlk hata", kind: "s" },
  { key: "rto_write_s", label: "RTO (yazma)", kind: "s" },
  { key: "outage_window_s", label: "Kesinti penceresi", kind: "s" },
  { key: "max_commit_gap_s", label: "En uzun commit boşluğu", kind: "s" },
  { key: "longest_attempt_s", label: "En uzun tek deneme", kind: "s" },
  { key: "target_selected_s", label: "Aday seçildi", kind: "s" },
  { key: "primary_switched_s", label: "Primary değişti", kind: "s" },
  { key: "healthy_reported_s", label: "Sağlıklı göründü", kind: "s" },
  { key: "full_recovery_s", label: "Tam toparlanma", kind: "s" },
  { key: "confirmed_writes", label: "Onaylı", kind: "n" },
  { key: "failed_writes", label: "Hatalı", kind: "n" },
  { key: "rpo_lost_count", label: "RPO kayıp", kind: "n" },
  { key: "split_brain_writes", label: "Çift primary yazması", kind: "n" },
  { key: "ambiguous_writes", label: "Belirsiz", kind: "n" },
];

export function ResultsTable({ runs, selected, onSelect }: { runs: RunResult[]; selected: number | null; onSelect: (n: number) => void }) {
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
            <th className="py-2 pr-3 font-medium">Tekrar</th>
            <th className="py-2 pr-3 font-medium">Eski → yeni primary</th>
            {COLUMNS.map((c) => <th key={c.key} className="py-2 pr-3 text-right font-medium">{c.label}</th>)}
          </tr>
        </thead>
        <tbody>
          {runs.map((r) => (
            <tr key={r.run} onClick={() => onSelect(r.run)}
              className="cursor-pointer border-b border-[var(--border)] last:border-0 hover:bg-[color-mix(in_srgb,var(--accent)_6%,transparent)]"
              style={{ background: selected === r.run ? "color-mix(in srgb, var(--accent) 10%, transparent)" : undefined }}>
              <td className="py-2 pr-3">{r.run}</td>
              <td className="py-2 pr-3 font-mono text-[13px]">{r.old_primary} → {r.new_primary}</td>
              {COLUMNS.map((c) => (
                <td key={c.key} className={`num py-2 pr-3 text-right ${c.key === "rto_write_s" || c.key === "rpo_lost_count" ? "font-semibold" : ""}`}>
                  {c.kind === "s" ? seconds(r[c.key] as number | null, 2) : count(r[c.key] as number)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* Operation-specific values (backup/restore, pgrel/backup_ops.py extra_metrics). Shown only for
   the columns that at least one run has. */
const OPERATION_COLUMNS: { key: string; label: string; kind: "s" | "n" | "ms" | "bytes" | "bool" | "text" | "action" }[] = [
  { key: "warmup_s", label: "Arızadan önce yazma", kind: "s" },
  { key: "replica_stuck", label: "Geride kalan kopya", kind: "bool" },
  { key: "detection_s", label: "Fark etme süresi (ayar)", kind: "s" },
  { key: "reaction_s", label: "Müdahaleye başlama (ayar)", kind: "s" },
  { key: "outage_detected_s", label: "Alarm anı (T0'dan)", kind: "s" },
  { key: "runbook_action", label: "Nöbetçi ne yaptı", kind: "action" },
  { key: "runbook_script_s", label: "Betik süresi (promote'a kadar)", kind: "s" },
  { key: "backup_duration_s", label: "Yedek süresi", kind: "s" },
  { key: "backup_size_bytes", label: "Yedek boyutu", kind: "bytes" },
  { key: "backup_instance", label: "Yedeği alan sunucu", kind: "text" },
  { key: "latency_before_p99_ms", label: "Gecikme p99 (önce)", kind: "ms" },
  { key: "latency_during_p99_ms", label: "Gecikme p99 (yedek sırasında)", kind: "ms" },
  { key: "latency_during_max_ms", label: "En uzun gecikme (yedek sırasında)", kind: "ms" },
  { key: "lost_before_crash_s", label: "Kaybın kapsadığı süre", kind: "s" },
  { key: "delete_duration_s", label: "Silme süresi", kind: "s" },
  { key: "restore_duration_s", label: "Geri yükleme süresi", kind: "s" },
  { key: "probe_table_restored", label: "Ölçüm tablosu geri geldi", kind: "bool" },
  { key: "pitr_target_time", label: "PITR hedefi", kind: "text" },
  { key: "pitr_missing_before_target", label: "Hedeften önce olup gelmeyen", kind: "n" },
  { key: "pitr_present_after_target", label: "Hedeften sonra olup gelen", kind: "n" },
];

export const RUNBOOK_ACTIONS: Record<string, string> = {
  "no-alarm": "alarm çalmadı", "recovered-before-action": "müdahale gerekmedi", failover: "failover",
};

function operationValue(v: unknown, kind: string): string {
  if (v === null || v === undefined) return "—";
  if (kind === "s") return seconds(v as number, 2);
  if (kind === "ms") return `${(v as number).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} ms`;
  if (kind === "bytes") return `${((v as number) / 1024 / 1024).toLocaleString("tr-TR", { maximumFractionDigits: 1 })} MB`;
  if (kind === "action") return RUNBOOK_ACTIONS[v as string] ?? String(v);
  if (kind === "bool") return v ? "evet" : "hayır";
  if (kind === "n") return count(v as number);
  return String(v);
}

export function OperationTable({ runs }: { runs: RunResult[] }) {
  const rows = runs as unknown as Record<string, unknown>[];
  const cols = OPERATION_COLUMNS.filter((c) => rows.some((r) => r[c.key] !== undefined));
  if (cols.length === 0) return null;
  return (
    <div className="overflow-x-auto">
      <h3 className="mb-2 text-xs text-ink-2">{T.operationValues}</h3>
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
            <th className="py-2 pr-3 font-medium">Tekrar</th>
            {cols.map((c) => <th key={c.key} className="py-2 pr-3 text-right font-medium">{c.label}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={String(r.run)} className="border-b border-[var(--border)] last:border-0">
              <td className="py-2 pr-3">{String(r.run)}</td>
              {cols.map((c) => (
                <td key={c.key} className={`py-2 pr-3 text-right ${c.kind === "text" ? "font-mono text-[13px]" : "num"}`}>
                  {operationValue(r[c.key], c.kind)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function MedianTiles({ medians }: { medians: Record<string, Stat | null> }) {
  const tiles: { key: string; label: string; unit: "s" | "n" }[] = [
    { key: "rto_write_s", label: "RTO (yazma)", unit: "s" },
    { key: "max_commit_gap_s", label: "En uzun commit boşluğu", unit: "s" },
    { key: "full_recovery_s", label: "Tam toparlanma (T2)", unit: "s" },
    { key: "rpo_lost_count", label: "RPO kayıp yazma", unit: "n" },
  ];
  return (
    <div className="grid gap-3 sm:grid-cols-4">
      {tiles.map((t) => {
        const m = medians[t.key];
        const fmt = (v: number) => (t.unit === "s" ? seconds(v) : count(v));
        return (
          <div key={t.key} className="rounded-lg border border-[var(--border)] p-3">
            <div className="text-xs text-ink-2">{t.label}</div>
            <div className="num mt-1 text-2xl font-semibold">{m ? fmt(m.median) : "—"}</div>
            <div className="num text-xs text-ink-2">{m ? `${fmt(m.min)} – ${fmt(m.max)}` : ""}</div>
          </div>
        );
      })}
    </div>
  );
}

/* ------------------------------------------------------------ interpretation */
export function Interpretation({ notes }: { notes: Note[] }) {
  if (notes.length === 0) return <p className="text-sm text-ink-2">{T.noInterpretation}</p>;
  return (
    <ul className="space-y-3">
      {notes.map((n, i) => (
        <li key={i} className="flex gap-3 text-sm">
          <span aria-hidden className="mt-0.5 font-semibold" style={{ color: n.level === "warning" ? "var(--critical)" : "var(--accent)" }}>
            {n.level === "warning" ? "!" : "i"}
          </span>
          <div>
            <span className="font-medium">{n.title}</span> {n.text}
            {n.source && (
              <> <a href={n.source} target="_blank" rel="noreferrer" className="text-ink-2 underline">({T.source})</a></>
            )}
          </div>
        </li>
      ))}
    </ul>
  );
}

/* ------------------------------------------------------------ comments */
export function CommentBox({ id, initial }: { id: string; initial: ExperimentDetail["comments"] }) {
  const [text, setText] = useState(initial.text);
  const [savedAt, setSavedAt] = useState(initial.updated_at);
  const [state, setState] = useState<"idle" | "saving" | "saved" | "error">("idle");
  async function save() {
    setState("saving");
    try {
      const r = await api.saveComment(id, text);
      setSavedAt(r.updated_at);
      setState("saved");
    } catch {
      setState("error");
    }
  }
  return (
    <div>
      <textarea className="input min-h-32" value={text} placeholder={T.commentPlaceholder}
        onChange={(e) => { setText(e.target.value); setState("idle"); }} />
      <div className="mt-2 flex items-center gap-3 text-sm">
        <button onClick={save} disabled={state === "saving"} className="rounded-lg px-4 py-1.5 font-medium text-white disabled:opacity-50" style={{ background: "var(--accent)" }}>
          {T.save}
        </button>
        {state === "saved" && <span className="text-good-text">✓ {T.saved}</span>}
        {state === "error" && <span className="text-critical">✕ kaydedilemedi</span>}
        {savedAt && <span className="text-xs text-ink-2">son kayıt: {dateTime(savedAt)}</span>}
      </div>
    </div>
  );
}

/* ------------------------------------------------------------ grafana */
const PANELS = [
  { id: 1, title: "Yazıcı: başarılı / hatalı yazma" },
  { id: 3, title: "PostgreSQL rolü" },
  { id: 4, title: "Replikasyon gecikmesi" },
  { id: 5, title: "Deney aşaması" },
];

export function GrafanaPanels({ grafanaUrl, from, to, live }: { grafanaUrl: string; from: number | null; to: number | null; live: boolean }) {
  if (!live && from === null) {
    return <p className="text-sm text-ink-2">{T.noGrafanaData}</p>;
  }
  const range = (live || from === null ? "from=now-3m&to=now&refresh=1s" : `from=${Math.round(from)}&to=${Math.round(to ?? from + 600000)}`) + "&theme=light";
  const dashboard = `${grafanaUrl}/d/pgrel-experiment/x?orgId=1&${range}`;
  return (
    <div>
      <div className="grid gap-3 lg:grid-cols-2">
        {PANELS.map((p) => (
          <iframe key={p.id} title={p.title} loading="lazy" className="h-56 w-full rounded-lg border border-[var(--border)]"
            src={`${grafanaUrl}/d-solo/pgrel-experiment/x?orgId=1&panelId=${p.id}&${range}`} />
        ))}
      </div>
      <a href={dashboard} target="_blank" rel="noreferrer" className="mt-3 inline-block text-sm underline">{T.openGrafana} ↗</a>
    </div>
  );
}

/* ------------------------------------------------------------ glossary */
export function MetricGlossary({ compact = false }: { compact?: boolean }) {
  return (
    <dl className={`grid gap-4 ${compact ? "sm:grid-cols-2" : "md:grid-cols-2"}`}>
      {METRICS.map((m) => (
        <div key={m.key} className="rounded-lg border border-[var(--border)] p-3 text-sm">
          <dt className="font-medium">{m.label} <code className="text-xs text-ink-2">{m.key}</code></dt>
          <dd className="mt-1">{m.definition}</dd>
          <dd className="mt-1 text-ink-2"><span className="font-medium">Neden ölçüyoruz?</span> {m.why}</dd>
        </div>
      ))}
    </dl>
  );
}
