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


class Fault:
    key = ""
    duration_s: float | None = None
    uses_chaos_mesh = False

    def inject(self, target, primary: str) -> None:
        raise NotImplementedError

    def cleanup(self, target) -> None:
        pass


class KubectlPodDelete(Fault):
    def __init__(self, hard: bool):
        self.hard = hard
        self.key = "primary-pod-kill" if hard else "primary-pod-delete-graceful"

    def inject(self, target, primary: str) -> None:
        target.kill_primary(primary, hard=self.hard)


class ChaosPodKill(Fault):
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
            _chaos("NetworkChaos", "pgrel-partition-operator", target.namespace, {
                "action": "partition", "mode": "all", "selector": selector, "direction": "both",
                "duration": duration,
                "target": {"mode": "all", "selector": target.operator_selector()},
            }),
        ]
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


FAULT_KEYS = [
    "primary-pod-kill",
    "primary-pod-delete-graceful",
    "chaos-pod-kill",
    "chaos-partition-peers",
    "chaos-partition-full",
    "node-freeze",
]


def make_fault(key: str, duration_s: float = 60) -> Fault:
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
    raise ValueError(f"unknown fault: {key}")


def cleanup_leftovers(namespace: str) -> None:
    """Removes chaos objects left by an interrupted run."""
    for kind in ("podchaos", "networkchaos"):
        kubectl("-n", namespace, "delete", kind, "-l", f"{CHAOS_LABEL}=true", "--ignore-not-found", "--wait=false")
