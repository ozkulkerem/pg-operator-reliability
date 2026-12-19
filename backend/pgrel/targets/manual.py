"""Manual target: PostgreSQL in a plain StatefulSet, no operator (deploy/manual/cluster.yaml).

Kubernetes restarts pods; nothing in the cluster promotes a standby. The `Runbook`
(pgrel/runbook.py) acts as the person on call. Which pod is the primary is recorded in the
ConfigMap pg-exp-topology and in the selector of the Service pg-exp-primary (NodePort 30432).
"""
import base64
import json
import secrets
import threading
import time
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
        return {"smart_shutdown_timeout_s": None, "synchronous": self.synchronous(),
                "lease_duration_s": None, "lease_holder": None}

    def synchronous(self) -> dict | None:
        """synchronous_standby_names of the primary (None = asynchronous)."""
        try:
            with psycopg.connect(**self.admin_conninfo(), autocommit=True) as c:
                value = c.execute("SHOW synchronous_standby_names").fetchone()[0]
        except psycopg.Error:
            return None
        return {"standby_names": value} if value else None

    def set_synchronous(self, stanza: dict | None) -> None:
        """Quorum of `number` standbys, as on the operators. Written on all three instances, so it
        still holds after a failover (ALTER SYSTEM works on a standby; tried 2026-12-19)."""
        value = ""
        if stanza:
            names = ", ".join(f'"{self.cluster}-{i}"' for i in range(3))
            value = stanza.get("standby_names") or f"ANY {stanza.get('number', 1)} ({names})"
        for i in range(3):
            pod = f"{self.cluster}-{i}"
            # Two calls: ALTER SYSTEM cannot run inside the transaction of a multi-statement -c.
            self.pod_sql(pod, f"ALTER SYSTEM SET synchronous_standby_names = '{value}'")
            self.pod_sql(pod, "SELECT pg_reload_conf()")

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

    def runbook(self, detection_s: float, reaction_s: float, fault_duration_s: float | None):
        from ..runbook import Runbook
        return Runbook(self, detection_s, reaction_s, fault_duration_s)

    def upgrade_runbook(self, image: str, method: str | None):
        from ..runbook import UpgradeRunbook
        return UpgradeRunbook(self, image, method)

    # ---- lifecycle (pgrel.lifecycle) --------------------------------------
    def set_image(self, image: str) -> None:
        kubectl("-n", self.namespace, "set", "image", f"statefulset/{self.cluster}", f"{self.container}={image}")

    def customize(self, obj: dict, image: str | None, extra: dict) -> None:
        """image and extra (see backup_setup) sit in the pod template of the StatefulSet."""
        spec = obj["spec"]["template"]["spec"]
        c = spec["containers"][0]
        if image:
            c["image"] = image
        if not extra:
            return
        c["env"] = c["env"] + extra["env"]
        # rclone (one static binary) is the S3 client; the PostgreSQL image has none.
        spec["initContainers"] = [{
            "name": "rclone", "image": self.RCLONE_IMAGE, "command": ["cp", "/usr/local/bin/rclone", "/tools/rclone"],
            "volumeMounts": [{"name": "tools", "mountPath": "/tools"}]}]
        spec["volumes"] += [{"name": "tools", "emptyDir": {}},
                            {"name": "store-ca", "secret": {"secretName": "backup-store-ca"}}]
        c["volumeMounts"] += [{"name": "tools", "mountPath": "/tools"},
                              {"name": "store-ca", "mountPath": "/store-ca", "readOnly": True}]

    # ---- backup and restore -----------------------------------------------
    # pg_basebackup + archive_command, as in postgresql.org/docs/18/continuous-archiving.html; files
    # go to the same RustFS store as the operators' backups. start.sh does the archiving and the
    # recovery (ARCHIVE_PATH, RESTORE_PATH, RESTORE_TARGET).
    RCLONE_IMAGE = "docker.io/rclone/rclone:1.76.1"
    _checkpoint = "spread"          # pg_basebackup's default
    _backups: dict = {}

    def _store_secrets(self) -> list[dict]:
        out = []
        for src, name, keys in (("rustfs-credentials", "rustfs-credentials", ("ACCESS_KEY_ID", "ACCESS_SECRET_KEY")),
                                ("rustfs-tls", "backup-store-ca", ("ca.crt",))):
            data = kubectl_json("-n", "backup-store", "get", "secret", src)["data"]
            out.append({"apiVersion": "v1", "kind": "Secret",
                        "metadata": {"name": name, "namespace": self.namespace},
                        "data": {k: data[k] for k in keys}})
        return out

    @staticmethod
    def _store_env() -> list[dict]:
        plain = {"RCLONE_CONFIG": "/dev/null", "RCLONE_CA_CERT": "/store-ca/ca.crt",
                 "RCLONE_CONFIG_STORE_TYPE": "s3", "RCLONE_CONFIG_STORE_PROVIDER": "Other",
                 "RCLONE_CONFIG_STORE_ENDPOINT": "https://rustfs.backup-store.svc:9000",
                 "RCLONE_CONFIG_STORE_REGION": "us-east-1", "RCLONE_CONFIG_STORE_FORCE_PATH_STYLE": "true",
                 "RCLONE_CONFIG_STORE_NO_CHECK_BUCKET": "true"}
        keys = {"RCLONE_CONFIG_STORE_ACCESS_KEY_ID": "ACCESS_KEY_ID",
                "RCLONE_CONFIG_STORE_SECRET_ACCESS_KEY": "ACCESS_SECRET_KEY"}
        return ([{"name": k, "value": v} for k, v in plain.items()]
                + [{"name": k, "valueFrom": {"secretKeyRef": {"name": "rustfs-credentials", "key": v}}}
                   for k, v in keys.items()])

    def backup_setup(self, tag: str, immediate_checkpoint: bool = False) -> tuple[list[dict], dict]:
        self._checkpoint = "fast" if immediate_checkpoint else "spread"
        return self._store_secrets(), {"env": self._store_env() + [
            {"name": "ARCHIVE_PATH", "value": f"store:manual-backups/{tag}"}]}

    def restore_setup(self, tag: str, target_time: str | None) -> tuple[list[dict], dict]:
        objects, extra = self.backup_setup(f"{tag}-restored")
        extra["env"].append({"name": "RESTORE_PATH", "value": f"store:manual-backups/{tag}"})
        if target_time:
            extra["env"].append({"name": "RESTORE_TARGET", "value": target_time})
        return objects, extra

    def wait_initial_backup(self, cancel=None, timeout: float = 120) -> None:
        """No backup is taken by itself; waits until a first WAL segment has been archived."""
        primary = self.service_pod()
        self.pod_sql(primary, "SELECT pg_create_restore_point('archive-check')")
        self.pod_sql(primary, "SELECT pg_switch_wal()")
        deadline = time.perf_counter() + timeout
        while time.perf_counter() < deadline:
            if int(self.pod_sql(primary, "SELECT archived_count FROM pg_stat_archiver")) > 0:
                return
            if cancel is not None and cancel.wait(1):
                from ..experiment import Cancelled
                raise Cancelled()
            elif cancel is None:
                time.sleep(1)
        raise TimeoutError("WAL archiving did not start in time")

    def start_backup(self, name: str, tag: str) -> None:
        """pg_basebackup on the primary, streamed as a compressed tar to the store. The .done marker
        is written last; the restore only uses backups that have it (a broken stream would still
        leave a truncated object behind)."""
        pod = self.service_pod()
        path = f"store:manual-backups/{tag}/base/{name}"
        state = {"phase": "running", "done": None, "instance": pod, "size_bytes": None, "error": None,
                 "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "stopped": None}
        self._backups = {**self._backups, name: state}
        script = (f"set -euo pipefail; pg_basebackup -U postgres -D - -Ft -X fetch -c {self._checkpoint} -l {name}"
                  f" | gzip -1 | /tools/rclone rcat {path}.tar.gz; echo ok | /tools/rclone rcat {path}.done; "
                  f"/tools/rclone size {path}.tar.gz --json")

        def work():
            try:
                out = kubectl("-n", self.namespace, "exec", pod, "-c", self.container, "--", "bash", "-c", script,
                              timeout=1500)
                state["size_bytes"] = json.loads(out.strip().splitlines()[-1])["bytes"]
                state["stopped"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                state.update(phase="completed", done=True)
            except Exception as e:  # noqa: BLE001 - reported through backup_state
                state.update(phase="failed", error=str(e)[-300:], done=False)
        threading.Thread(target=work, daemon=True).start()

    def backup_state(self, name: str) -> dict:
        return dict(self._backups[name])

    def cleanup_backup_objects(self) -> None:
        """Nothing in the cluster to remove; the files stay in the store under the run's tag."""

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
