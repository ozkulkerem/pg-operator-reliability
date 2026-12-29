"use client";

import { useEffect, useState } from "react";
import { api, type ClusterInfo } from "@/lib/api";
import { shortImage } from "@/lib/format";
import { useT } from "@/lib/i18n";

export function useCluster(intervalMs = 3000) {
  const [info, setInfo] = useState<ClusterInfo | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let alive = true;
    const load = () =>
      api
        .cluster()
        .then((d) => alive && (setInfo(d), setError(null)))
        .catch((e: Error) => alive && setError(e.message));
    load();
    const timer = setInterval(load, intervalMs);
    return () => {
      alive = false;
      clearInterval(timer);
    };
  }, [intervalMs]);
  return { info, error };
}

export default function ClusterCard({ info, error }: { info: ClusterInfo | null; error: string | null }) {
  const { TARGETS, UI } = useT();
  const T = UI.clusterCard;
  const s = info?.status;
  return (
    <section className="card">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-base font-semibold">
          {T.title}
          {info && <span className="ml-2 font-normal text-ink-2">· {T.activeTarget}: {TARGETS[info.target]?.label ?? info.target}</span>}
        </h2>
        {s && (
          <span
            className="rounded-full px-2.5 py-0.5 text-xs font-medium"
            style={{ background: s.healthy ? "var(--good)" : "var(--warning)", color: s.healthy ? "#fff" : "#0b0b0b" }}
          >
            {s.healthy ? `✓ ${T.healthy}` : `! ${T.unhealthy}`}
          </span>
        )}
      </div>
      {(error || info?.error) && <p className="mt-3 text-sm text-critical">{T.unreachable} {error ?? info?.error}</p>}
      {s && (
        <dl className="mt-4 grid grid-cols-2 gap-x-6 gap-y-3 text-sm sm:grid-cols-3">
          <Item label={T.primary} value={s.primary} mono />
          <Item label={T.ready} value={`${s.ready} / ${s.desired}`} />
          <Item label={T.phase} value={s.phase} />
          <Item label={info?.target === "percona" ? T.patroniTtl : T.lease}
            value={info?.settings?.lease_duration_s != null ? `${info.settings.lease_duration_s} s` : "—"} />
          {info?.target === "cnpg" ? (
            <Item label={T.smartShutdown}
              value={info?.settings?.smart_shutdown_timeout_s != null ? `${info.settings.smart_shutdown_timeout_s} s` : "—"} />
          ) : info?.target === "manual" ? (
            <Item label={T.failoverBy} value={T.failoverByHuman} />
          ) : (
            <Item label="Patroni" value={info?.versions?.patroni_version ?? "—"} />
          )}
          <Item
            label={T.versions}
            value={`${shortImage(info?.versions?.operator_image)} · ${shortImage(info?.versions?.postgres_image)}`}
            mono
          />
        </dl>
      )}
    </section>
  );
}

function Item({ label, value, mono }: { label: string; value: string; mono?: boolean }) {
  return (
    <div>
      <dt className="text-xs text-ink-2">{label}</dt>
      <dd className={`mt-0.5 ${mono ? "font-mono text-[13px]" : ""}`}>{value}</dd>
    </div>
  );
}
