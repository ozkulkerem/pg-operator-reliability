"use client";

import { Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { api, type Comparison } from "@/lib/api";
import { MetricTable, RunDots, WriteOverlay } from "@/components/CompareParts";
import { useLang, useT } from "@/lib/i18n";

/** Comparison page: one scenario group of a campaign, every approach side by side.
 *  The choice of campaign and group is kept in the query string (?campaign=&group=). */
export default function ComparePage() {
  const T = useT().COMPARE;
  // useSearchParams() must stream in under <Suspense> (Next.js 16 with cacheComponents).
  return (
    <Suspense fallback={<p className="text-ink-2">{T.loading}</p>}>
      <CompareView />
    </Suspense>
  );
}

function CompareView() {
  const lang = useLang();
  const T = useT().COMPARE;
  const params = useSearchParams();
  const [data, setData] = useState<Comparison | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [campaign, setCampaign] = useState(() => params.get("campaign") ?? "");
  const [groupKey, setGroupKey] = useState<string | null>(() => params.get("group"));
  const [metric, setMetric] = useState("max_commit_gap_s");
  const [run, setRun] = useState(1);

  useEffect(() => {
    let alive = true;
    api.comparison(lang, campaign || undefined).then((d) => {
      if (!alive) return;
      setData(d);
      setGroupKey((g) => (g && d.groups.some((x) => x.key === g) ? g : d.groups[0]?.key ?? null));
      setError(null);
    }).catch((e: Error) => alive && setError(e.message));
    return () => { alive = false; };
  }, [campaign, lang]);

  const group = data?.groups.find((g) => g.key === groupKey) ?? null;
  const numeric = group ? group.metrics.filter((m) => group.scenarios.some((s) => s.values[m]?.some((v) => v !== null))) : [];
  const shownMetric = numeric.includes(metric) ? metric : numeric[0];

  useEffect(() => {
    if (!data || !groupKey) return;
    const q = new URLSearchParams({ campaign: data.name, group: groupKey });
    window.history.replaceState(null, "", `?${q}`);
  }, [data, groupKey]);

  return (
    <div className="space-y-6">
      <section>
        <h1 className="text-2xl font-semibold">{T.title}</h1>
        <p className="mt-2 max-w-3xl text-sm text-ink-2">{T.intro}</p>
      </section>
      {error && <p className="text-critical">✕ {error}</p>}
      {!data && !error && <p className="text-ink-2">{T.loading}</p>}
      {data && (
        <div className="flex flex-wrap items-end gap-4 text-sm">
          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-2">{T.campaign}</span>
            <select className="rounded-md border border-[var(--border)] bg-surface px-2 py-1.5" value={data.name}
              onChange={(e) => setCampaign(e.target.value)}>
              {data.campaigns.map((c) => <option key={c} value={c}>{c}{c === "campaign-01" ? ` (${T.pretest})` : ""}</option>)}
            </select>
          </label>
          <label className="flex flex-col gap-1">
            <span className="text-xs text-ink-2">{T.group}</span>
            <select className="rounded-md border border-[var(--border)] bg-surface px-2 py-1.5" value={groupKey ?? ""}
              onChange={(e) => setGroupKey(e.target.value)}>
              {data.groups.map((g) => <option key={g.key} value={g.key}>{g.title}</option>)}
            </select>
          </label>
        </div>
      )}
      {data && group && (
        <>
          {(group.what || group.why) && (
            <section className="card text-sm">
              <h2 className="text-base font-semibold">{group.title}</h2>
              {group.what && <p className="mt-2"><span className="font-medium">{T.what}</span> {group.what}</p>}
              {group.why && <p className="mt-1 text-ink-2"><span className="font-medium text-ink">{T.why}</span> {group.why}</p>}
            </section>
          )}

          <section className="card">
            <h2 className="text-base font-semibold">{T.table}</h2>
            <p className="mt-1 text-xs text-ink-2">{T.tableHelp}</p>
            <Purpose aim={T.tableAim} look={T.tableLook} />
            <div className="mb-3" />
            <MetricTable group={group} metrics={data.metrics} />
          </section>

          {shownMetric && (
            <section className="card">
              <div className="flex flex-wrap items-end justify-between gap-3">
                <div>
                  <h2 className="text-base font-semibold">{T.dots}</h2>
                  <p className="mt-1 text-xs text-ink-2">{T.dotsHelp}</p>
                  <Purpose aim={T.dotsAim} look={T.dotsLook} />
                </div>
                <label className="flex flex-col gap-1 text-sm">
                  <span className="text-xs text-ink-2">{T.metric}</span>
                  <select className="rounded-md border border-[var(--border)] bg-surface px-2 py-1.5" value={shownMetric}
                    onChange={(e) => setMetric(e.target.value)}>
                    {numeric.map((m) => <option key={m} value={m}>{data.metrics[m].label}</option>)}
                  </select>
                </label>
              </div>
              <p className="mt-2 text-xs text-ink-2">{data.metrics[shownMetric].help}</p>
              <div className="mt-2">
                <RunDots key={group.key + shownMetric} group={group} metric={shownMetric}
                  kind={data.metrics[shownMetric].kind} onPick={setRun} picked={run} />
              </div>
            </section>
          )}

          <section className="card">
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold">{T.writes}</h2>
                <p className="mt-1 text-xs text-ink-2">{T.writesHelp}</p>
                <Purpose aim={T.writesAim} look={T.writesLook} />
              </div>
              <label className="flex flex-col gap-1 text-sm">
                <span className="text-xs text-ink-2">{T.run}</span>
                <select className="rounded-md border border-[var(--border)] bg-surface px-2 py-1.5" value={run}
                  onChange={(e) => setRun(Number(e.target.value))}>
                  {(group.scenarios[0]?.runs ?? []).map((r) => <option key={r} value={r}>{r}</option>)}
                </select>
              </label>
            </div>
            <div className="mt-3"><WriteOverlay group={group} run={run} /></div>
          </section>
        </>
      )}
    </div>
  );
}

function Purpose({ aim, look }: { aim: string; look: string[] }) {
  const T = useT().COMPARE;
  return (
    <div className="mt-2 rounded-md border border-[var(--border)] p-2 text-xs">
      <p><span className="font-medium">{T.aim}</span> {aim}</p>
      <p className="mt-1 font-medium">{T.look}</p>
      <ul className="ml-4 list-disc text-ink-2">
        {look.map((l) => <li key={l}>{l}</li>)}
      </ul>
    </div>
  );
}
