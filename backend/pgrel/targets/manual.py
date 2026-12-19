"""Manual target: PostgreSQL in a plain StatefulSet, no operator (deploy/manual/cluster.yaml).

Kubernetes restarts pods; nothing in the cluster promotes a standby. The `Runbook`
(pgrel/runbook.py) acts as the person on call. Which pod is the primary is recorded in the
ConfigMap pg-exp-topology and in the selector of the Service pg-exp-primary (NodePort 30432).
"""
import base64
import json
import secrets
from dataclasses import asdict, dataclass

import psycopg

from ..kube import KubectlError, kubectl, kubectl_json
from ..paths import REPO_ROOT

POD_LABEL = "statefulset.kubernetes.io/pod-name"   # set by the StatefulSet controller, survives restarts
NODE_PORT = 30432


@dataclass
class ManualStatus:
    primary: str          # the pod the Service points at, if it accepts writes, else ""
    target_primary: str   # the pod the Service points at (changed by the runbook)
    ready: int
    desired: int
    phase: str

    @property
    def healthy(self) -> bool:
        return self.phase == "healthy"

    def to_dict(self) -> dict:
        return {**asdict(self), "healthy": self.healthy}


class ManualTarget:
    name = "manual"
    cr_kind = "statefulset"
    cr_kind_full = "StatefulSet"
    manifest = "deploy/manual/cluster.yaml"
    pod_selector = "app=pg-exp"
    pvc_selector = "app=pg-exp"
    container = "postgres"
    upgrade_images = ("docker.io/library/postgres:18.6-trixie", "docker.io/library/postgres:18.7-trixie")

    def __init__(self, cluster: str = "pg-exp", namespace: str = "manual-exp",
                 host: str = "127.0.0.1", port: int = 15432):
        self.cluster = cluster
        self.namespace = namespace
        self.host = host
        self.port = port
        self._auth: dict | None = None

    # ---- access -----------------------------------------------------------
    def auth(self) -> dict:
        if self._auth is None:
            s = kubectl_json("-n", self.namespace, "get", "secret", "pg-exp-auth")["data"]
            self._auth = {k: base64.b64decode(v).decode() for k, v in s.items()}
        return self._auth

    def conninfo(self) -> dict:
        return {"host": self.host, "port": self.port, "user": "app",
                "password": self.auth()["app"], "dbname": "app"}

    def admin_conninfo(self) -> dict:
        return {"host": self.host, "port": self.port, "user": "postgres", "password": self.auth()["postgres"],
                "dbname": "postgres", "connect_timeout": 2, "application_name": "pgrel-observer"}

    def pod_sql(self, pod: str, sql: str, timeout: float = 15) -> str:
        return kubectl("-n", self.namespace, "exec", pod, "-c", self.container, "--", "psql", "-U", "postgres",
                       "-v", "ON_ERROR_STOP=1", "-AtX", "-c", sql, timeout=timeout).strip()

    def service_pod(self) -> str:
        svc = kubectl_json("-n", self.namespace, "get", "svc", "pg-exp-primary")
        return svc["spec"].get("selector", {}).get(POD_LABEL, "")

    # ---- observation ------------------------------------------------------
    def status(self) -> ManualStatus:
        sts = kubectl_json("-n", self.namespace, "get", "statefulset", self.cluster)
        pods = kubectl_json("-n", self.namespace, "get", "pods", "-l", self.pod_selector)["items"]
        ready = sum(1 for p in pods if "deletionTimestamp" not in p["metadata"]
                    and any(c["type"] == "Ready" and c["status"] == "True"
                            for c in p.get("status", {}).get("conditions", [])))
        desired = int(sts["spec"]["replicas"])
        pointed = self.service_pod()
        try:
            with psycopg.connect(**self.admin_conninfo(), autocommit=True) as c:
                in_recovery = c.execute("SELECT pg_is_in_recovery()").fetchone()[0]
                standbys = c.execute("SELECT count(DISTINCT application_name) FROM pg_stat_replication "
                                     "WHERE state = 'streaming' AND application_name LIKE 'pg-exp-%'").fetchone()[0]
        except psycopg.Error:
            return ManualStatus("", pointed, ready, desired, "primary does not answer")
        if in_recovery:
            return ManualStatus("", pointed, ready, desired, "service points at a standby")
        phase = "healthy" if ready == desired and standbys == desired - 1 else f"{standbys} standbys streaming"
        return ManualStatus(pointed, pointed, ready, desired, phase)

    def settings(self) -> dict:
        return {"smart_shutdown_timeout_s": None, "synchronous": None,
                "lease_duration_s": None, "lease_holder": None}

    def versions(self) -> dict:
        sts = kubectl_json("-n", self.namespace, "get", "statefulset", self.cluster)
        out = {"operator_image": "none (StatefulSet + runbook)",
               "postgres_image": sts["spec"]["template"]["spec"]["containers"][0]["image"]}
        try:
            cm = kubectl_json("-n", "chaos-mesh", "get", "deployment", "chaos-controller-manager")
            out["chaos_mesh_image"] = cm["spec"]["template"]["spec"]["containers"][0]["image"]
        except Exception:  # noqa: BLE001 - Chaos Mesh is optional for kubectl faults
            pass
        return out

    def operator_log(self, since_seconds: int) -> str:
        """No operator: the logs of the three pods instead."""
        out = []
        for i in range(3):
            pod = f"{self.cluster}-{i}"
            try:
                log = kubectl("-n", self.namespace, "logs", pod, f"--since={since_seconds}s")
            except KubectlError as e:
                log = str(e)
            out.append(f"=== {pod}\n{log}")
        return "\n".join(out)

    # ---- faults -----------------------------------------------------------
    def kill_primary(self, pod: str, hard: bool = True) -> None:
        args = ["-n", self.namespace, "delete", "pod", pod, "--wait=false"]
        if hard:
            args += ["--grace-period=0", "--force"]
        kubectl(*args)

    def replica_selector(self) -> dict:
        return {"namespaces": [self.namespace], "labelSelectors": {"app": "pg-exp"},
                "expressionSelectors": [{"key": POD_LABEL, "operator": "NotIn", "values": [self.service_pod()]}]}

    def operator_selector(self) -> dict | None:
        return None

    def set_synchronous(self, stanza) -> None:
        raise NotImplementedError("synchronous replication is not implemented for the manual target yet")

    def synchronous(self) -> dict | None:
        return None

    def runbook(self, reaction_s: float):
        from ..runbook import Runbook
        return Runbook(self, reaction_s)

    # ---- activation (pgrel.switch) ----------------------------------------
    def _exists(self, kind: str, name: str) -> bool:
        return bool(kubectl("-n", self.namespace, "get", kind, name, "--ignore-not-found", "-o", "name").strip())

    def point_service(self, pod: str) -> None:
        """The two records of who the primary is (see deploy/manual/cluster.yaml)."""
        for obj in (
            {"apiVersion": "v1", "kind": "ConfigMap",
             "metadata": {"name": "pg-exp-topology", "namespace": self.namespace}, "data": {"primary": pod}},
            {"apiVersion": "v1", "kind": "Service",
             "metadata": {"name": "pg-exp-primary", "namespace": self.namespace},
             "spec": {"type": "NodePort", "selector": {POD_LABEL: pod},
                      "ports": [{"name": "postgres", "port": 5432, "targetPort": 5432, "nodePort": NODE_PORT}]}},
        ):
            kubectl("apply", "-f", "-", stdin=json.dumps(obj))

    def activate(self) -> None:
        kubectl("create", "namespace", self.namespace) if not kubectl(
            "get", "namespace", self.namespace, "--ignore-not-found", "-o", "name").strip() else None
        if not self._exists("secret", "pg-exp-auth"):
            kubectl("apply", "-f", "-", stdin=json.dumps({
                "apiVersion": "v1", "kind": "Secret",
                "metadata": {"name": "pg-exp-auth", "namespace": self.namespace},
                "stringData": {k: secrets.token_hex(16) for k in ("postgres", "replicator", "app")}}))
            self._auth = None
        primary = f"{self.cluster}-0"
        if self._exists("configmap", "pg-exp-topology"):
            primary = kubectl_json("-n", self.namespace, "get", "configmap", "pg-exp-topology")["data"]["primary"]
        self.point_service(primary)
        kubectl("apply", "-f", str(REPO_ROOT / self.manifest))

    def deactivate(self) -> None:
        if self._exists("svc", "pg-exp-primary"):
            kubectl("-n", self.namespace, "delete", "svc", "pg-exp-primary")
        if self._exists("statefulset", self.cluster):
            kubectl("-n", self.namespace, "scale", "statefulset", self.cluster, "--replicas=0")
