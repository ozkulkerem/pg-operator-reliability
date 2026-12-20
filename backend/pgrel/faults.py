"""Fault layer: how a failure is injected into the primary.

Each fault has the same small interface so the measurement code never changes:
  inject(target, primary)  - start the failure (the moment just before this call is T0)
  cleanup(target)          - remove anything the fault created (always called)
  duration_s               - for faults that heal by themselves (network partition), else None

kubectl faults delete the pod directly. Chaos Mesh faults create a chaos object
(PodChaos / NetworkChaos) and let the Chaos Mesh controller inject the failure.
Field names checked against the Chaos Mesh v2.8.9 CRDs and docs (2026-12-07).
"""
import json
import subprocess
import threading
import time

from .kube import kubectl, kubectl_json

CHAOS_LABEL = "pgrel.io/experiment"


def _apply(manifest: dict) -> None:
    kubectl("apply", "-f", "-", stdin=json.dumps(manifest))


def _chaos(kind: str, name: str, namespace: str, spec: dict) -> dict:
    return {
        "apiVersion": "chaos-mesh.org/v1alpha1",
        "kind": kind,
        "metadata": {"name": name, "namespace": namespace, "labels": {CHAOS_LABEL: "true"}},
        "spec": spec,
    }


class OperationFailed(RuntimeError):
    """An operation (backup, restore) failed; ends the run with an error instead of waiting."""


class Fault:
    key = ""
    duration_s: float | None = None
    uses_chaos_mesh = False
    recreates_cluster = False   # True: the cluster is rebuilt before every run (operations)
    watch_extra_s = 0           # added to the watch timeout
    refresh_credentials = False  # True: the writer re-reads credentials after failures (restore)

    def before_run(self, target, emit, cancel) -> None:
        """Brings the cluster into the starting state of a run (default: nothing to do)."""

    def before_inject(self, target, conninfo_provider, emit, cancel) -> None:
        """Runs after the warm-up, with the writer still running (default: nothing)."""

    def inject(self, target, primary: str) -> None:
        raise NotImplementedError

    def extra_metrics(self, attempts, ids, t0, full_recovery_s) -> dict:
        """Operation-specific metrics added to the run result."""
        return {}

    def failure(self) -> Exception | None:
        """An error raised in the background by the operation (checked on every watch poll,
        also while the cluster cannot be read)."""
        return None

    def timeline(self, t0: float) -> list[dict]:
        """Operation-specific events for events.csv (t_s relative to T0)."""
        return []

    def is_over(self, target, status, old_primary: str, fault_healed) -> bool:
        """True when the run is over (T2), given a fresh cluster status."""
        over = (fault_healed is not None) if self.duration_s else (status.primary != old_primary)
        return status.healthy and over

    def progress(self, target) -> str | None:
        """Optional extra state logged to events.csv whenever it changes."""
        return None

    def cleanup(self, target) -> None:
        pass

    def after_experiment(self, target) -> None:
        """Called once when the whole experiment ends (also after a failure or a cancel)."""


class _PodLoss(Fault):
    """Faults that remove the primary's pod. Over when the cluster is healthy and either another
    instance is primary or the same instance is back in a new pod: Percona's killed leader
    sometimes returns and stays leader (2 of 10 runs in campaign-01, again on 2026-12-20)."""
    _uid: str | None = None

    @staticmethod
    def _pod(target, name: str) -> dict:
        return kubectl_json("-n", target.namespace, "get", "pod", name)

    def before_inject(self, target, conninfo_provider, emit, cancel) -> None:
        primary = target.status().primary
        self._uid = self._pod(target, primary)["metadata"]["uid"]

    def is_over(self, target, status, old_primary: str, fault_healed) -> bool:
        if not status.healthy:
            return False
        if status.primary != old_primary:
            return True
        pod = self._pod(target, old_primary)
        ready = any(c["type"] == "Ready" and c["status"] == "True"
                    for c in pod.get("status", {}).get("conditions", []))
        return pod["metadata"]["uid"] != self._uid and ready and "deletionTimestamp" not in pod["metadata"]


class KubectlPodDelete(_PodLoss):
    def __init__(self, hard: bool):
        self.hard = hard
        self.key = "primary-pod-kill" if hard else "primary-pod-delete-graceful"

    def inject(self, target, primary: str) -> None:
        target.kill_primary(primary, hard=self.hard)


class ChaosPodKill(_PodLoss):
    """Chaos Mesh PodChaos, action pod-kill, gracePeriod 0, on the current primary."""
    key = "chaos-pod-kill"
    uses_chaos_mesh = True

    def inject(self, target, primary: str) -> None:
        _apply(_chaos("PodChaos", "pgrel-pod-kill", target.namespace, {
            "action": "pod-kill",
            "mode": "one",
            "gracePeriod": 0,
            "selector": {"pods": {target.namespace: [primary]}},
        }))

    def cleanup(self, target) -> None:
        kubectl("-n", target.namespace, "delete", "podchaos", "pgrel-pod-kill", "--ignore-not-found", "--wait=false")


class ChaosPartition(Fault):
    """Chaos Mesh NetworkChaos, action partition, on the current primary for `duration_s`.

    scope "peers": primary <-> replicas and primary <-> operator are cut.
                   The primary can still reach the Kubernetes API (and renew its lease).
    scope "full":  as "peers", plus primary -> Kubernetes API (10.96.0.1) is cut, so the
                   primary can no longer renew its lease.
    Client traffic from the host (NodePort) is NOT cut: the writer keeps talking to
    the old primary, which is exactly the split-brain risk we want to observe.
    """
    uses_chaos_mesh = True

    def __init__(self, scope: str, duration_s: float):
        assert scope in ("peers", "full")
        self.scope = scope
        self.key = f"chaos-partition-{scope}"
        self.duration_s = duration_s
        self._names: list[tuple[str, str]] = []

    def inject(self, target, primary: str) -> None:
        duration = f"{int(self.duration_s)}s"
        selector = {"pods": {target.namespace: [primary]}}
        objects = [
            _chaos("NetworkChaos", "pgrel-partition-replicas", target.namespace, {
                "action": "partition", "mode": "all", "selector": selector, "direction": "both",
                "duration": duration,
                "target": {"mode": "all", "selector": target.replica_selector()},
            }),
        ]
        if target.operator_selector() is not None:   # None: manual management has no operator
            objects.append(_chaos("NetworkChaos", "pgrel-partition-operator", target.namespace, {
                "action": "partition", "mode": "all", "selector": selector, "direction": "both",
                "duration": duration,
                "target": {"mode": "all", "selector": target.operator_selector()},
            }))
        if self.scope == "full":
            api_ip = json.loads(kubectl("-n", "default", "get", "svc", "kubernetes", "-o", "json"))["spec"]["clusterIP"]
            objects.append(_chaos("NetworkChaos", "pgrel-partition-apiserver", target.namespace, {
                "action": "partition", "mode": "all", "selector": selector,
                "direction": "to",            # externalTargets only work with direction "to"
                "externalTargets": [api_ip],
                "duration": duration,
            }))
        for obj in objects:
            _apply(obj)
            self._names.append(("networkchaos", obj["metadata"]["name"]))

    def cleanup(self, target) -> None:
        # Try every object even if one fails; do not block on Chaos Mesh's finalizer
        # (it completes once the daemons have removed the network rules).
        errors = []
        for kind, name in self._names:
            try:
                kubectl("-n", target.namespace, "delete", kind, name, "--ignore-not-found", "--wait=false")
            except Exception as e:  # noqa: BLE001
                errors.append(str(e)[:200])
        self._names = []
        if errors:
            raise RuntimeError("; ".join(errors))


class DockerNodeFreeze(Fault):
    """Freezes the kind node (a Docker container) that runs the primary: `docker pause`.

    Every process on the node, the kubelet and the PostgreSQL primary included, stops
    answering at once, like a hung machine or a node that lost its network. After
    `duration_s` the node is unfrozen (`docker unpause`). Not Chaos Mesh: Chaos Mesh has no
    node shutdown in Kubernetes mode (only for cloud providers). `pause` is used instead of
    `stop` because a stopped kind node may come back with a different IP address.
    """
    key = "node-freeze"

    def __init__(self, duration_s: float):
        self.duration_s = duration_s
        self.node: str | None = None
        self._timer: threading.Timer | None = None
        self._lock = threading.Lock()

    @staticmethod
    def _docker(*args: str) -> str:
        r = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            raise RuntimeError(f"docker {' '.join(args)}: {r.stderr.strip()}")
        return r.stdout.strip()

    def inject(self, target, primary: str) -> None:
        node = kubectl_json("-n", target.namespace, "get", "pod", primary)["spec"]["nodeName"]
        labels = kubectl_json("get", "node", node)["metadata"].get("labels", {})
        if "node-role.kubernetes.io/control-plane" in labels:
            raise RuntimeError(f"refusing to freeze the control-plane node {node}")
        self.node = node
        self._docker("pause", node)
        self._timer = threading.Timer(self.duration_s, self._unfreeze)
        self._timer.daemon = True
        self._timer.start()

    def _unfreeze(self) -> None:
        with self._lock:
            if self.node and self._docker("inspect", "-f", "{{.State.Paused}}", self.node) == "true":
                self._docker("unpause", self.node)

    def cleanup(self, target) -> None:
        if self._timer is not None:
            self._timer.cancel()
        self._unfreeze()


class MinorUpgrade(Fault):
    """Operation, not a failure: minor PostgreSQL upgrade by changing the image (18.6 -> 18.7).

    Before every run the cluster is deleted and created again on the old image, so each run
    starts from the same state. T0 is the patch that changes the image; the operator then
    replaces the instances one at a time, replicas first and the primary last:
      - CNPG: spec.imageName; the primary is handled by spec.primaryUpdateMethod
        ("restart", the default, or "switchover") (docs release-1.30 rolling_update.md, 2026-12-09)
      - Percona: spec.image; the primary is always switched over by Patroni before its pod is
        deleted (docs 3.1.1 update-db-minor.md; instance.go rolloutInstance at v3.1.1, 2026-12-09)
    The run is over (T2) when the cluster is healthy and every instance runs the new image.
    """
    recreates_cluster = True
    watch_extra_s = 600

    def __init__(self, method: str | None):
        assert method in (None, "switchover")
        self.script = None   # manual target only
        self.method = method
        self.key = "minor-upgrade" if method is None else f"minor-upgrade-{method}"

    def _check_target(self, target) -> None:
        if self.method is not None and target.name == "percona":
            raise ValueError("Percona always switches over; use minor-upgrade")

    def before_run(self, target, emit, cancel) -> None:
        from .lifecycle import recreate
        self._check_target(target)
        old, _ = target.upgrade_images
        extra = {"primaryUpdateMethod": self.method} if self.method and target.name == "cnpg" else None
        recreate(target, old, extra, cancel=cancel,
                 log=lambda msg: emit("reset", detail=msg))

    def inject(self, target, primary: str) -> None:
        from .lifecycle import set_image
        if hasattr(target, "upgrade_runbook"):   # manual target: a script replaces the pods
            self.script = target.upgrade_runbook(target.upgrade_images[1], self.method)
            self.script.start(time.perf_counter(), primary)
        else:
            set_image(target, target.upgrade_images[1])

    def failure(self) -> Exception | None:
        return self.script.error if self.script else None

    def timeline(self, t0: float) -> list[dict]:
        return self.script.timeline() if self.script else []

    def cleanup(self, target) -> None:
        if self.script:
            self.script.stop()

    def is_over(self, target, status, old_primary: str, fault_healed) -> bool:
        from .lifecycle import instance_pods
        if not status.healthy or (self.script and not self.script.finished):
            return False
        new = target.upgrade_images[1]
        pods = [p for p in instance_pods(target) if not p["terminating"]]
        return len(pods) == status.desired and all(p["image"] == new and p["ready"] for p in pods)

    def progress(self, target) -> str | None:
        from .lifecycle import instance_pods
        return " ".join(f"{p['name']}:{p['image'].rsplit(':', 1)[-1]}"
                        f"{'' if p['ready'] else '(not-ready)'}{'(terminating)' if p['terminating'] else ''}"
                        for p in instance_pods(target))

    def after_experiment(self, target) -> None:
        # Back to the deploy file: same image as the upgrade target, experiment-only fields removed.
        from .lifecycle import apply_base
        apply_base(target)


FAULT_KEYS = [
    "primary-pod-kill",
    "primary-pod-delete-graceful",
    "chaos-pod-kill",
    "chaos-partition-peers",
    "chaos-partition-full",
    "node-freeze",
    "minor-upgrade",
    "minor-upgrade-switchover",
    "backup-under-load",
    "restore-latest",
    "restore-latest-crash",
    "restore-pitr",
]


def make_fault(key: str, duration_s: float = 60, cfg=None) -> Fault:
    if key == "primary-pod-kill":
        return KubectlPodDelete(hard=True)
    if key == "primary-pod-delete-graceful":
        return KubectlPodDelete(hard=False)
    if key == "chaos-pod-kill":
        return ChaosPodKill()
    if key == "chaos-partition-peers":
        return ChaosPartition("peers", duration_s)
    if key == "chaos-partition-full":
        return ChaosPartition("full", duration_s)
    if key == "node-freeze":
        return DockerNodeFreeze(duration_s)
    if key == "minor-upgrade":
        return MinorUpgrade(None)
    if key == "minor-upgrade-switchover":
        return MinorUpgrade("switchover")
    if key in ("backup-under-load", "restore-latest", "restore-latest-crash", "restore-pitr"):
        from . import backup_ops
        cls = {"backup-under-load": backup_ops.BackupUnderLoad,
               "restore-latest": backup_ops.RestoreLatest,
               "restore-latest-crash": backup_ops.RestoreLatestCrash,
               "restore-pitr": backup_ops.RestorePitr}[key]
        return cls(cfg)
    raise ValueError(f"unknown fault: {key}")


def cleanup_leftovers(namespace: str) -> None:
    """Removes chaos objects left by an interrupted run."""
    for kind in ("podchaos", "networkchaos"):
        kubectl("-n", namespace, "delete", kind, "-l", f"{CHAOS_LABEL}=true", "--ignore-not-found", "--wait=false")
