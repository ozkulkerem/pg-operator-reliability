"""CloudNativePG target adapter.

Every target (cnpg now; percona and manual later) answers the same questions:
  - conninfo():       where and as whom does the writer connect?
  - status():         who is primary, how many instances are ready, is it healthy?
  - kill_primary():   the fault (example 1: delete the pod with kubectl)
The measurement code only uses this interface, so all targets are measured the same way.
"""
import base64
import json
from dataclasses import asdict, dataclass

from ..kube import kubectl, kubectl_json

HEALTHY_PHASE = "Cluster in healthy state"


@dataclass
class ClusterStatus:
    primary: str          # status.currentPrimary
    target_primary: str   # status.targetPrimary (the primary the operator has chosen)
    ready: int            # status.readyInstances
    desired: int          # spec.instances
    phase: str            # status.phase

    @property
    def healthy(self) -> bool:
        return (
            self.phase == HEALTHY_PHASE
            and self.ready == self.desired
            and self.primary == self.target_primary
        )

    def to_dict(self) -> dict:
        return {**asdict(self), "healthy": self.healthy}


class CnpgTarget:
    name = "cnpg"
    # Cluster lifecycle (see pgrel.lifecycle). Images checked in the registry on 2026-12-09.
    cr_kind = "cluster"
    cr_kind_full = "Cluster"
    manifest = "deploy/cnpg/cluster.yaml"
    image_field = "imageName"
    pod_selector = "cnpg.io/cluster=pg-exp,cnpg.io/podRole=instance"
    pvc_selector = "cnpg.io/cluster=pg-exp"
    container = "postgres"
    upgrade_images = ("ghcr.io/cloudnative-pg/postgresql:18.6-system-trixie",
                      "ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie")

    def __init__(self, cluster: str = "pg-exp", namespace: str = "cnpg-exp",
                 host: str = "127.0.0.1", port: int = 15432):
        self.cluster = cluster
        self.namespace = namespace
        self.host = host
        self.port = port

    def conninfo(self) -> dict:
        secret = kubectl_json("-n", self.namespace, "get", "secret", f"{self.cluster}-app")
        data = {k: base64.b64decode(v).decode() for k, v in secret["data"].items()}
        return {
            "host": self.host,
            "port": self.port,
            "user": data["username"],
            "password": data["password"],
            "dbname": data["dbname"],
        }

    def status(self) -> ClusterStatus:
        c = kubectl_json("-n", self.namespace, "get", "cluster", self.cluster)
        s = c.get("status", {})
        return ClusterStatus(
            primary=s.get("currentPrimary", ""),
            target_primary=s.get("targetPrimary", ""),
            ready=int(s.get("readyInstances", 0)),
            desired=int(c["spec"]["instances"]),
            phase=s.get("phase", ""),
        )

    def kill_primary(self, pod: str, hard: bool = True) -> None:
        """Deletes the primary pod. hard=True: grace period 0, forced."""
        args = ["-n", self.namespace, "delete", "pod", pod, "--wait=false"]
        if hard:
            args += ["--grace-period=0", "--force"]
        kubectl(*args)

    def set_smart_shutdown_timeout(self, seconds: int) -> None:
        """Changes .spec.smartShutdownTimeout (seconds of smart shutdown before a fast shutdown)."""
        kubectl("-n", self.namespace, "patch", "cluster", self.cluster, "--type", "merge",
                "-p", f'{{"spec":{{"smartShutdownTimeout":{int(seconds)}}}}}')

    def synchronous(self) -> dict | None:
        """Current .spec.postgresql.synchronous stanza (None = asynchronous replication)."""
        c = kubectl_json("-n", self.namespace, "get", "cluster", self.cluster)
        return c["spec"].get("postgresql", {}).get("synchronous")

    def set_synchronous(self, stanza: dict | None) -> None:
        """Sets or removes .spec.postgresql.synchronous (applied without restarting pods)."""
        if stanza is None:
            if self.synchronous() is not None:
                kubectl("-n", self.namespace, "patch", "cluster", self.cluster, "--type", "json",
                        "-p", '[{"op":"remove","path":"/spec/postgresql/synchronous"}]')
            return
        body = json.dumps({"spec": {"postgresql": {"synchronous": stanza}}})
        kubectl("-n", self.namespace, "patch", "cluster", self.cluster, "--type", "merge", "-p", body)

    def replica_selector(self) -> dict:
        return {"namespaces": [self.namespace],
                "labelSelectors": {"cnpg.io/cluster": self.cluster, "cnpg.io/instanceRole": "replica"}}

    def operator_selector(self) -> dict:
        return {"namespaces": ["cnpg-system"], "labelSelectors": {"app.kubernetes.io/name": "cloudnative-pg"}}

    def operator_log(self, since_seconds: int) -> str:
        return kubectl("-n", "cnpg-system", "logs", "deployment/cnpg-controller-manager",
                       f"--since={since_seconds}s")

    def settings(self) -> dict:
        """Timing settings that explain failover behaviour (read from the live objects)."""
        c = kubectl_json("-n", self.namespace, "get", "cluster", self.cluster)
        spec = c["spec"]
        out = {
            "smart_shutdown_timeout_s": spec.get("smartShutdownTimeout"),
            "synchronous": spec.get("postgresql", {}).get("synchronous"),
            "lease_duration_s": None,
            "lease_holder": None,
        }
        try:
            lease = kubectl_json("-n", self.namespace, "get", "lease", self.cluster)
            out["lease_duration_s"] = lease["spec"].get("leaseDurationSeconds")
            out["lease_holder"] = lease["spec"].get("holderIdentity")
        except Exception:  # noqa: BLE001
            pass
        return out

    def versions(self) -> dict:
        dep = kubectl_json("-n", "cnpg-system", "get", "deployment", "cnpg-controller-manager")
        c = kubectl_json("-n", self.namespace, "get", "cluster", self.cluster)
        out = {
            "operator_image": dep["spec"]["template"]["spec"]["containers"][0]["image"],
            "postgres_image": c.get("status", {}).get("image", c["spec"].get("imageName", "")),
        }
        try:
            cm = kubectl_json("-n", "chaos-mesh", "get", "deployment", "chaos-controller-manager")
            out["chaos_mesh_image"] = cm["spec"]["template"]["spec"]["containers"][0]["image"]
        except Exception:  # noqa: BLE001 - Chaos Mesh is optional for kubectl faults
            pass
        return out

    # ---- backup and restore (Barman Cloud Plugin v0.16.0; see deploy/backup/) ------------------
    # Docs checked 2026-12-09: plugin usage https://cloudnative-pg.io/plugin-barman-cloud/docs/usage/,
    # recovery release-1.30 docs/src/recovery.md ("recovery is not performed in-place").
    PLUGIN = "barman-cloud.cloudnative-pg.io"
    BACKUP_LABEL = "pgrel.io/backup-run"

    def _object_store(self, tag: str) -> dict:
        return {
            "apiVersion": "barmancloud.cnpg.io/v1", "kind": "ObjectStore",
            "metadata": {"name": f"pgrel-{tag}", "namespace": self.namespace,
                         "labels": {self.BACKUP_LABEL: tag}},
            "spec": {"configuration": {
                "destinationPath": f"s3://cnpg-backups/{tag}/",
                "endpointURL": "https://rustfs.backup-store.svc:9000",
                "endpointCA": {"name": "backup-store-ca", "key": "ca.crt"},
                "s3Credentials": {
                    "accessKeyId": {"name": "rustfs-credentials", "key": "ACCESS_KEY_ID"},
                    "secretAccessKey": {"name": "rustfs-credentials", "key": "ACCESS_SECRET_KEY"}},
                "wal": {"compression": "gzip"}}},
        }

    def backup_setup(self, tag: str, immediate_checkpoint: bool = False) -> tuple[list[dict], dict]:
        """(extra objects, extra spec) for a cluster that archives WAL to s3://cnpg-backups/<tag>/.
        immediate_checkpoint: ObjectStore data.immediateCheckpoint ("false by default": the
        initial checkpoint is spread by checkpoint_completion_target; plugin v0.16.0 CRD)."""
        store = self._object_store(tag)
        if immediate_checkpoint:
            store["spec"]["configuration"]["data"] = {"immediateCheckpoint": True}
        return ([store],
                {"plugins": [{"name": self.PLUGIN, "isWALArchiver": True,
                              "parameters": {"barmanObjectName": f"pgrel-{tag}"}}]})

    def restore_setup(self, tag: str, target_time: str | None) -> tuple[list[dict], dict]:
        """(extra objects, extra spec) for a new cluster recovered from s3://cnpg-backups/<tag>/.
        target_time None: replay all archived WAL.
        The recovered cluster archives its own WAL to <tag>-restored (never into the repository it
        restores from), like a restored production cluster would. Without it the operator restarted
        the new primary right after recovery to drop the plugin volume ("element plugins has been
        removed", operator log of trial 20261218-104625), which took the 180 s smart shutdown while
        the writer was connected."""
        recovery: dict = {"source": "origin"}
        if target_time:
            recovery["recoveryTarget"] = {"targetTime": target_time}
        archive_objects, archive_spec = self.backup_setup(f"{tag}-restored")
        archive_objects[0]["metadata"]["labels"][self.BACKUP_LABEL] = tag   # cleaned up with the run
        return ([self._object_store(tag)] + archive_objects,
                {**archive_spec,
                 "bootstrap": {"recovery": recovery},
                 "externalClusters": [{"name": "origin", "plugin": {
                     "name": self.PLUGIN,
                     "parameters": {"barmanObjectName": f"pgrel-{tag}", "serverName": self.cluster}}}]})

    def start_backup(self, name: str, tag: str) -> None:
        kubectl("apply", "-f", "-", stdin=json.dumps({
            "apiVersion": "postgresql.cnpg.io/v1", "kind": "Backup",
            "metadata": {"name": name, "namespace": self.namespace, "labels": {self.BACKUP_LABEL: tag}},
            "spec": {"cluster": {"name": self.cluster}, "method": "plugin",
                     "pluginConfiguration": {"name": self.PLUGIN}}}))

    def backup_state(self, name: str) -> dict:
        """done: True/False/None (None = still running); timestamps as reported by the operator."""
        b = kubectl_json("-n", self.namespace, "get", "backup", name).get("status", {})
        phase = b.get("phase", "")
        return {"phase": phase, "done": True if phase == "completed" else (False if phase == "failed" else None),
                "started": b.get("startedAt"), "stopped": b.get("stoppedAt"),
                "instance": b.get("instanceID", {}).get("podName"), "error": b.get("error")}

    def wait_initial_backup(self, cancel=None, timeout: float = 300) -> None:
        """CNPG takes no backup on its own; waits until the cluster reports that continuous WAL
        archiving works (condition ContinuousArchiving)."""
        import time as _t
        deadline = _t.perf_counter() + timeout
        while _t.perf_counter() < deadline:
            c = kubectl_json("-n", self.namespace, "get", "cluster", self.cluster)
            cond = {x["type"]: x["status"] for x in c.get("status", {}).get("conditions", [])}
            if cond.get("ContinuousArchiving") == "True":
                return
            if cancel is not None and cancel.wait(3):
                from ..experiment import Cancelled
                raise Cancelled()
            elif cancel is None:
                _t.sleep(3)
        raise TimeoutError("continuous archiving did not start in time")

    def cleanup_backup_objects(self) -> None:
        for kind in ("backup", "objectstore"):
            kubectl("-n", self.namespace, "delete", kind, "-l", self.BACKUP_LABEL,
                    "--ignore-not-found", "--wait=false")
