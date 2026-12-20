"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { OVERVIEW } from "@/content/overview";
import { api, experimentHref, type CampaignInfo, type CampaignScenario } from "@/lib/api";

const T = OVERVIEW.catalogue;
const COLOR: Record<string, string> = { done: "var(--good-text)", failed: "var(--critical)", running: "var(--accent)" };

function settings(extra: CampaignScenario["extra"]): string {
  const out: string[] = [];
  if (extra.fault_duration_s) out.push(`arıza ${extra.fault_duration_s} s`);
  if (extra.sync_replicas !== undefined) out.push(extra.sync_replicas ? "senkron" : "asenkron");
  if (extra.detection_s !== undefined) out.push(`fark etme ${extra.detection_s} s + müdahale ${extra.reaction_s} s`);
  if (extra.warmup_max_s) out.push(`önceki yazma ${extra.warmup_s}–${extra.warmup_max_s} s, rastgele`);
  else if (extra.warmup_s) out.push(`önceki yazma ${extra.warmup_s} s`);
  if (extra.dataset_mb) out.push(`${extra.dataset_mb} MB veri`);
  if (extra.client_timeout_s) out.push(`istemci ${extra.client_timeout_s} s bekler`);
  return out.join(" · ") || "varsayılan ayarlar";
}

/** Scenarios of the main campaign: what, why, settings and progress (from /api/campaign). */
export default function ScenarioCatalogue() {
  const [data, setData] = useState<CampaignInfo | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let alive = true;
    const load = () => api.campaign().then((d) => { if (alive) { setData(d); setFailed(false); } }).catch(() => alive && setFailed(true));
    load();
    const timer = setInterval(load, 15000);
    return () => { alive = false; clearInterval(timer); };
  }, []);

  if (failed && !data) return <p className="text-sm text-critical">✕ {T.failed}</p>;
  if (!data) return <p className="text-sm text-ink-2">…</p>;

  const all = data.groups.flatMap((g) => g.scenarios);
  const done = all.reduce((n, s) => n + s.runs_done, 0);
  const planned = all.length * data.repetitions;
  const hours = Math.round(all.reduce((n, s) => n + s.est_min * data.repetitions, 0) / 60);

  return (
    <div>
      <p className="text-sm">
        <span className="font-medium">{data.name}</span>: {all.length} senaryo × {data.repetitions} koşu · {T.total} ~{hours} saat ·{" "}
        <span className="num font-medium">{done} / {planned}</span> koşu bitti
        {data.running ? <span className="ml-2 font-medium" style={{ color: "var(--accent)" }}>● {T.running}</span>
          : done === 0 ? <span className="text-ink-2"> · {T.notStarted}</span> : null}
      </p>
      <div className="mt-2 h-2 overflow-hidden rounded-full bg-grid" role="progressbar" aria-valuenow={done} aria-valuemin={0} aria-valuemax={planned}>
        <div className="h-full" style={{ width: `${(100 * done) / planned}%`, background: "var(--accent)" }} />
      </div>

      <div className="mt-4 divide-y divide-[var(--border)]">
        {data.groups.map((g) => {
          const n = g.scenarios.reduce((sum, s) => sum + s.runs_done, 0);
          return (
            <details key={g.key} className="py-3">
              <summary className="cursor-pointer text-sm">
                <span className="font-medium">{g.title}</span>
                <span className="num ml-2 text-xs text-ink-2">{n} / {g.scenarios.length * data.repetitions}</span>
                <span className="mt-0.5 block pl-4 text-ink-2">{g.what}</span>
              </summary>
              <div className="pl-4 text-sm">
                <p className="mt-2"><span className="font-medium">{T.why}</span> {g.why}</p>
                <ul className="mt-2 space-y-1.5">
                  {g.scenarios.map((s) => (
                    <li key={s.key} className="grid gap-x-3 sm:grid-cols-[9rem_1fr_9rem]">
                      <span className="font-medium">{s.label}</span>
                      <span className="text-ink-2">{settings(s.extra)}</span>
                      <span className="num sm:text-right" style={{ color: COLOR[s.status] }}>
                        {s.experiment_id && s.runs_done > 0
                          ? <Link href={experimentHref(s.experiment_id)} className="underline">{T.status[s.status]} {s.runs_done}/{data.repetitions}</Link>
                          : `${T.status[s.status]} ${s.runs_done}/${data.repetitions}`}
                        {s.errors > 0 && <span className="text-critical"> · {s.errors} hata</span>}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            </details>
          );
        })}
      </div>
    </div>
  );
}
