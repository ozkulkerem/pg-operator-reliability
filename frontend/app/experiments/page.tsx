"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api, experimentHref, type ExperimentListItem } from "@/lib/api";
import { count, dateTime, seconds } from "@/lib/format";
import { useT } from "@/lib/i18n";

export default function ExperimentsPage() {
  const { FAULTS, STATUS, TARGETS, UI } = useT();
  const T = UI.list;
  const [items, setItems] = useState<ExperimentListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    api.experiments().then(setItems).catch((e: Error) => setError(e.message));
  }, []);

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-semibold">{T.title}</h1>
      {error && <p className="text-critical">✕ {error}</p>}
      {items && items.length === 0 && <p className="text-ink-2">{T.empty}</p>}
      {items && items.length > 0 && (
        <div className="card overflow-x-auto p-0">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-[var(--border)] text-left text-xs text-ink-2">
                <th className="px-4 py-2.5 font-medium">{T.started}</th>
                <th className="px-4 py-2.5 font-medium">{T.target}</th>
                <th className="px-4 py-2.5 font-medium">{T.fault}</th>
                <th className="px-4 py-2.5 text-right font-medium">{T.runs}</th>
                <th className="px-4 py-2.5 font-medium">{T.status}</th>
                <th className="px-4 py-2.5 text-right font-medium">{T.rto}</th>
                <th className="px-4 py-2.5 text-right font-medium">{T.outage}</th>
                <th className="px-4 py-2.5 text-right font-medium">{T.lost}</th>
              </tr>
            </thead>
            <tbody>
              {items.map((x) => (
                <tr key={x.id} className="border-b border-[var(--border)] last:border-0">
                  <td className="px-4 py-2.5">
                    <Link className="underline" href={experimentHref(x.id)}>{dateTime(x.started_at)}</Link>
                    <div className="text-xs text-ink-2">{x.group}</div>
                  </td>
                  <td className="px-4 py-2.5">{TARGETS[x.target]?.label ?? x.target}</td>
                  <td className="px-4 py-2.5">{FAULTS[x.fault]?.short ?? x.fault}</td>
                  <td className="num px-4 py-2.5 text-right">{x.runs_done} / {x.repetitions}</td>
                  <td className="px-4 py-2.5">{STATUS[x.status]?.icon} {STATUS[x.status]?.label}</td>
                  <td className="num px-4 py-2.5 text-right">{seconds(x.median_rto_write_s)}</td>
                  <td className="num px-4 py-2.5 text-right">{seconds(x.median_outage_window_s)}</td>
                  <td className="num px-4 py-2.5 text-right">{count(x.lost_writes)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
