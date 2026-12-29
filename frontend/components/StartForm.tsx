"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { api, experimentHref, type ClusterInfo, type FaultKey } from "@/lib/api";
import { BACKUP_FAULTS, NOT_FOR_PERCONA_FAULTS, PARTITION_FAULTS, UPGRADE_FAULTS } from "@/content/tr";
import MeasurementDiagram from "@/components/MeasurementDiagram";
import { useT } from "@/lib/i18n";

export default function StartForm({ cluster }: { cluster: ClusterInfo | null }) {
  const { FAULTS, TARGETS, UI, TEXT } = useT();
  const T = UI.startForm;
  const router = useRouter();
  const [chosenTarget, setChosenTarget] = useState<string | null>(null);
  const target = chosenTarget ?? cluster?.active_target ?? "cnpg";
  const switching = cluster?.switch?.running ?? false;
  const targetActive = cluster?.active_target === target;
  const [fault, setFault] = useState<FaultKey>("primary-pod-kill");
  const [repetitions, setRepetitions] = useState(1);
  const [intervalMs, setIntervalMs] = useState(50);
  const [warmup, setWarmup] = useState(10);
  const [warmupMax, setWarmupMax] = useState("");
  const [postFault, setPostFault] = useState(5);
  const [rest, setRest] = useState(20);
  const [faultDuration, setFaultDuration] = useState(60);
  const [smartShutdown, setSmartShutdown] = useState("");
  const [syncReplicas, setSyncReplicas] = useState("");
  const [clientTimeout, setClientTimeout] = useState("");
  const [datasetMb, setDatasetMb] = useState(200);
  const [pitrAfter, setPitrAfter] = useState(20);
  const [detection, setDetection] = useState(30);
  const [reaction, setReaction] = useState(30);
  const isPartition = PARTITION_FAULTS.includes(fault);
  const isBackup = BACKUP_FAULTS.includes(fault);
  // operations that rebuild the cluster before every run: no cluster settings
  const isUpgrade = UPGRADE_FAULTS.includes(fault) || isBackup;
  const isManual = target === "manual";
  const allowed = (key: string) => target !== "percona" || !NOT_FOR_PERCONA_FAULTS.includes(key);
  const faultAllowed = allowed(fault);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const campaign = cluster?.campaign_running ?? null;
  const busy = (cluster?.busy ?? false) || campaign !== null;
  // Rough estimate from Example 1 (hard kill ~31 s, graceful ~195 s until healthy) — a guide only.
  // Rough guide from Examples 1 and 4: kill ~31 s, graceful ~195 s, full partition ~220 s to healthy.
  // Upgrade: guess before the first measurement (cluster rebuild + rolling update of 3 pods).
  // Backup (dev trials 2026-12-09, 50 MB): reset ~3 min, base backup ~4.5 min, backup ~4.5 min,
  // restore 60-100 s.
  const perRun = (warmupMax === "" ? warmup : (warmup + Number(warmupMax)) / 2) + postFault + 10 + (isManual && !isUpgrade ? detection + reaction : 0) + (
    fault === "backup-under-load" ? 460
      : fault === "restore-pitr" ? 560 + pitrAfter
      : isBackup ? 560
      : isUpgrade ? 360
      : fault === "primary-pod-delete-graceful" ? 200
      : fault === "chaos-partition-full" ? Math.max(faultDuration, 225)
      : isPartition ? faultDuration + 5
      : 35);
  const estimateMin = Math.ceil((perRun * repetitions + rest * repetitions) / 60);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const { id } = await api.start({
        target,
        fault,
        repetitions,
        interval_s: intervalMs / 1000,
        warmup_s: warmup,
        warmup_max_s: warmupMax === "" ? null : Number(warmupMax),
        post_fault_s: postFault,
        rest_s: rest,
        fault_duration_s: faultDuration,
        smart_shutdown_timeout_s: isUpgrade || target !== "cnpg" || smartShutdown === "" ? null : Number(smartShutdown),
        sync_replicas: isUpgrade || syncReplicas === "" ? null : Number(syncReplicas),
        client_timeout_s: clientTimeout === "" ? null : Number(clientTimeout),
        dataset_mb: datasetMb,
        pitr_after_s: pitrAfter,
        detection_s: detection,
        reaction_s: reaction,
      });
      router.push(experimentHref(id));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      // Next 16 keeps this page's state when navigating away (Activity), so always reset.
      setSubmitting(false);
    }
  }

  return (
    <section className="card">
      <h2 className="text-base font-semibold">{T.title}</h2>
      <MeasurementDiagram fault={fault} />
      <form onSubmit={submit} className="mt-4 space-y-5">
        <Field label={T.target} help={TARGETS[target]?.description}>
          <select className="input" value={target} onChange={(e) => setChosenTarget(e.target.value)} disabled={switching}>
            {(cluster?.available_targets ?? ["cnpg"]).map((t) => (
              <option key={t} value={t}>{TARGETS[t]?.label ?? t}</option>
            ))}
          </select>
        </Field>
        {cluster && !targetActive && (
          <div className="rounded-lg border border-[var(--border)] p-3 text-sm">
            <p>{T.notActive}</p>
            <button type="button" disabled={switching || busy}
              onClick={() => api.activateTarget(target).catch((e: Error) => setError(e.message))}
              className="mt-2 rounded-lg border border-[var(--border)] px-3 py-1.5 font-medium disabled:opacity-50">
              {switching ? T.switching : `↻ ${T.activate}`}
            </button>
            {cluster.switch?.log?.length > 0 && (
              <p className="mt-2 font-mono text-xs text-ink-2">{cluster.switch.log.join(" → ")}</p>
            )}
            {cluster.switch?.error && <p className="mt-1 text-xs text-critical">✕ {cluster.switch.error}</p>}
          </div>
        )}

        <fieldset>
          <legend className="text-sm font-medium">{T.fault}</legend>
          <div className="mt-2 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {(Object.keys(FAULTS) as FaultKey[]).map((key) => {
              const disabled = !allowed(key);
              return (
              <label
                key={key}
                className={`rounded-lg border p-3 text-sm ${disabled ? "cursor-not-allowed opacity-50" : "cursor-pointer"}`}
                style={{ borderColor: fault === key ? "var(--accent)" : "var(--border)" }}
              >
                <input type="radio" name="fault" value={key} checked={fault === key} disabled={disabled} onChange={() => setFault(key)} className="mr-2" />
                <span className="font-medium">{FAULTS[key].label}</span>
                {disabled && <span className="ml-1 text-xs text-ink-2">({T.notForPercona})</span>}
                <span className="mt-1 block text-xs text-ink-2">{FAULTS[key].description}</span>
              </label>
              );
            })}
          </div>
        </fieldset>

        <div className="grid gap-4 sm:grid-cols-3">
          <Field label={T.repetitions} help={T.repetitionsHelp}>
            <input className="input" type="number" min={1} max={20} value={repetitions} onChange={(e) => setRepetitions(Number(e.target.value))} />
          </Field>
          <Field label={T.interval} help={T.intervalHelp}>
            <input className="input" type="number" min={10} max={1000} step={10} value={intervalMs} onChange={(e) => setIntervalMs(Number(e.target.value))} />
          </Field>
          <Field label={T.warmup} help={T.warmupHelp}>
            <input className="input" type="number" min={3} max={900} value={warmup} onChange={(e) => setWarmup(Number(e.target.value))} />
          </Field>
          <Field label={T.warmupMax} help={T.warmupMaxHelp}>
            <input className="input" type="number" min={warmup} max={900} placeholder="—" value={warmupMax} onChange={(e) => setWarmupMax(e.target.value)} />
          </Field>
          <Field label={T.postFault} help={T.postFaultHelp}>
            <input className="input" type="number" min={1} max={60} value={postFault} onChange={(e) => setPostFault(Number(e.target.value))} />
          </Field>
          <Field label={T.rest} help={T.restHelp}>
            <input className="input" type="number" min={5} max={300} value={rest} onChange={(e) => setRest(Number(e.target.value))} />
          </Field>
          {isPartition && (
            <Field label={T.faultDuration} help={T.faultDurationHelp}>
              <input className="input" type="number" min={10} max={600} value={faultDuration} onChange={(e) => setFaultDuration(Number(e.target.value))} />
            </Field>
          )}
          {isManual && (
            <>
              <Field label={T.detection} help={isUpgrade ? T.plannedNoHuman : T.detectionHelp}>
                <input className="input" type="number" min={0} max={3600} value={detection} disabled={isUpgrade} onChange={(e) => setDetection(Number(e.target.value))} />
              </Field>
              <Field label={T.reaction} help={isUpgrade ? T.plannedNoHuman : T.reactionHelp}>
                <input className="input" type="number" min={0} max={3600} value={reaction} disabled={isUpgrade} onChange={(e) => setReaction(Number(e.target.value))} />
              </Field>
              {!isUpgrade && (
                <div className="text-sm">
                  <span className="font-medium">{T.teamProfiles}</span>
                  <div className="mt-1 flex flex-wrap gap-2">
                    <button type="button" className="rounded-lg border border-[var(--border)] px-3 py-2" onClick={() => { setDetection(30); setReaction(30); }}>{T.teamFast}</button>
                    <button type="button" className="rounded-lg border border-[var(--border)] px-3 py-2" onClick={() => { setDetection(60); setReaction(240); }}>{T.teamSlow}</button>
                  </div>
                </div>
              )}
            </>
          )}
          {isBackup && (
            <Field label={T.datasetMb} help={T.datasetMbHelp}>
              <input className="input" type="number" min={1} max={2000} value={datasetMb} onChange={(e) => setDatasetMb(Number(e.target.value))} />
            </Field>
          )}
          {fault === "restore-pitr" && (
            <Field label={T.pitrAfter} help={T.pitrAfterHelp}>
              <input className="input" type="number" min={5} max={300} value={pitrAfter} onChange={(e) => setPitrAfter(Number(e.target.value))} />
            </Field>
          )}
          <Field label={T.clientTimeout} help={T.clientTimeoutHelp}>
            <input className="input" type="number" min={0.5} max={60} step={0.5} placeholder="—" value={clientTimeout} onChange={(e) => setClientTimeout(e.target.value)} />
          </Field>
          <Field label={T.replication} help={isUpgrade ? T.upgradeNoSettings : T.replicationHelp}>
            <select className="input" value={syncReplicas} disabled={isUpgrade} onChange={(e) => setSyncReplicas(e.target.value)}>
              <option value="">{T.replicationKeep}</option>
              <option value="0">{T.replicationAsync}</option>
              <option value="1">{T.replicationSync1}</option>
            </select>
          </Field>
          <Field label={T.smartShutdown} help={isUpgrade ? T.upgradeNoSettings : target === "cnpg" ? T.smartShutdownHelp : T.cnpgOnly}>
            <input className="input" type="number" min={0} max={1800} placeholder="180" value={smartShutdown} disabled={isUpgrade || target !== "cnpg"} onChange={(e) => setSmartShutdown(e.target.value)} />
          </Field>
        </div>

        <div className="flex flex-wrap items-center gap-4">
          <button
            type="submit"
            disabled={busy || submitting || !cluster?.status || !targetActive || switching || !faultAllowed}
            className="rounded-lg px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-40"
            style={{ background: "var(--accent)" }}
          >
            {submitting ? T.starting : `▶ ${T.start}`}
          </button>
          <span className="text-sm text-ink-2">
            {T.estimate}: ~{estimateMin} {TEXT.experiment.minutes}
          </span>
          {campaign && <span className="text-sm">{T.campaignRunning}</span>}
          {busy && cluster?.active_experiment && (
            <span className="text-sm">
              {T.busy}{" "}
              <Link className="underline" href={experimentHref(cluster.active_experiment)}>
                {T.goToActive}
              </Link>
            </span>
          )}
        </div>
        {error && <p className="text-sm text-critical">✕ {error}</p>}
      </form>
    </section>
  );
}

function Field({ label, help, children }: { label: string; help?: string; children: React.ReactNode }) {
  return (
    <label className="block text-sm">
      <span className="font-medium">{label}</span>
      <div className="mt-1">{children}</div>
      {help && <span className="mt-1 block text-xs text-ink-2">{help}</span>}
    </label>
  );
}
