"""Percona Operator for PostgreSQL (v3.1.1) target adapter.

Same interface as CnpgTarget. High availability is done by Patroni, which uses the Kubernetes
API as its store: the leader key lives as annotations on the "<cluster>-ha" Endpoints object
(observed: leader, ttl, renewTime), and Patroni labels the primary pod
postgres-operator.crunchydata.com/role=primary.

Mapping onto ClusterStatus:
  primary        - the leader recorded by Patroni (Endpoints annotation "leader")
  target_primary - the pod labelled role=primary ("pending" if none, "multiple" if more than one)
  ready/desired  - status.postgres.ready / status.postgres.size
  phase          - status.state (e.g. "ready", "initializing")
Patroni has no separate "candidate chosen" step like CNPG's targetPrimary, so the
target_primary_selected milestone fires when the new primary is labelled.
"""
import base64
import json

from ..kube import kubectl, kubectl_json
from .cnpg import ClusterStatus

DATA_LABELS = "postgres-operator.crunchydata.com/data=postgres"


class PerconaStatus(ClusterStatus):
    @property
    def healthy(self) -> bool:
        return (
            self.phase == "ready"
            and self.ready == self.desired
            and bool(self.primary)
            and self.primary == self.target_primary
        )


class PerconaTarget:
    name = "percona"
    # Cluster lifecycle (see pgrel.lifecycle). 18.7.1-2 is the image certified for operator 3.1.1
    # (docs 3.1.1/images.md, 2026-12-09); 18.6.1-4 exists in the registry but is not certified for
    # 3.1.1 ("Other versions may also work but have not been tested", release notes 3.1.1).
    cr_kind = "perconapgcluster"
    cr_kind_full = "PerconaPGCluster"
    manifest = "deploy/percona/cluster.yaml"
    image_field = "image"
    pod_selector = f"postgres-operator.crunchydata.com/cluster=pg-exp,{DATA_LABELS}"
    pvc_selector = "postgres-operator.crunchydata.com/cluster=pg-exp"
    container = "database"
    upgrade_images = ("docker.io/percona/percona-distribution-postgresql:18.6.1-4",
                      "docker.io/percona/percona-distribution-postgresql:18.7.1-2")

    def __init__(self, cluster: str = "pg-exp", namespace: str = "percona-exp",
                 host: str = "127.0.0.1", port: int = 15432):
        self.cluster = cluster
        self.namespace = namespace
        self.host = host
        self.port = port

    # ---- connection and state ------------------------------------------
    def conninfo(self) -> dict:
        secret = kubectl_json("-n", self.namespace, "get", "secret", f"{self.cluster}-pguser-{self.cluster}")
        data = {k: base64.b64decode(v).decode() for k, v in secret["data"].items()}
        return {"host": self.host, "port": self.port, "user": data["user"],
                "password": data["password"], "dbname": data["dbname"]}

    def _leader(self) -> str:
        ep = kubectl_json("-n", self.namespace, "get", "endpoints", f"{self.cluster}-ha")
        return ep["metadata"].get("annotations", {}).get("leader", "")

    def _labelled_primaries(self) -> list[str]:
        pods = kubectl_json("-n", self.namespace, "get", "pods", "-l",
                            f"postgres-operator.crunchydata.com/cluster={self.cluster},{DATA_LABELS},"
                            "postgres-operator.crunchydata.com/role=primary")["items"]
        return [p["metadata"]["name"] for p in pods]

    def status(self) -> PerconaStatus:
        c = kubectl_json("-n", self.namespace, "get", "perconapgcluster", self.cluster)
        s = c.get("status", {})
        primaries = self._labelled_primaries()
        labelled = primaries[0] if len(primaries) == 1 else ("pending" if not primaries else "multiple")
        # status.postgres.size alone is not enough: while a cluster restores from a backup it
        # reports size 1 (one instance restores first, 2026-12-09 trial 20261209-150249), which
        # would count as "healthy" before the replicas exist. The spec's replica count is the goal.
        spec_size = sum(int(i.get("replicas", 1)) for i in c.get("spec", {}).get("instances", []))
        return PerconaStatus(
            primary=self._leader(),
            target_primary=labelled,
            ready=int(s.get("postgres", {}).get("ready", 0)),
            desired=max(int(s.get("postgres", {}).get("size", 0)), spec_size),
            phase=s.get("state", ""),
        )

    def kill_primary(self, pod: str, hard: bool = True) -> None:
        args = ["-n", self.namespace, "delete", "pod", pod, "--wait=false"]
        if hard:
            args += ["--grace-period=0", "--force"]
        kubectl(*args)

    # ---- selectors used by network faults ---------------------------------
    def replica_selector(self) -> dict:
        return {"namespaces": [self.namespace],
                "labelSelectors": {"postgres-operator.crunchydata.com/cluster": self.cluster,
                                   "postgres-operator.crunchydata.com/data": "postgres",
                                   "postgres-operator.crunchydata.com/role": "replica"}}

    def operator_selector(self) -> dict:
        return {"namespaces": [self.namespace],
                "labelSelectors": {"app.kubernetes.io/name": "percona-postgresql-operator"}}

    # ---- settings, logs, versions ------------------------------------------
    def patroni_config(self) -> dict:
        ep = kubectl_json("-n", self.namespace, "get", "endpoints", f"{self.cluster}-ha-config")
        raw = ep["metadata"].get("annotations", {}).get("config", "{}")
        return json.loads(raw)

    def settings(self) -> dict:
        out = {"lease_duration_s": None, "lease_holder": None, "loop_wait_s": None,
               "smart_shutdown_timeout_s": None, "synchronous": None}
        try:
            cfg = self.patroni_config()
            out["lease_duration_s"] = cfg.get("ttl")          # Patroni leader key TTL
            out["loop_wait_s"] = cfg.get("loop_wait")
            out["retry_timeout_s"] = cfg.get("retry_timeout")
            mode = cfg.get("synchronous_mode")
            out["synchronous"] = ({k: cfg.get(k) for k in self.SYNC_KEYS}
                                  if mode not in (None, "off", False) else None)
            out["lease_holder"] = self._leader()
        except Exception:  # noqa: BLE001
            pass
        return out

    def operator_log(self, since_seconds: int) -> str:
        return kubectl("-n", self.namespace, "logs", "deployment/percona-postgresql-operator",
                       f"--since={since_seconds}s")

    def versions(self) -> dict:
        dep = kubectl_json("-n", self.namespace, "get", "deployment", "percona-postgresql-operator")
        c = kubectl_json("-n", self.namespace, "get", "perconapgcluster", self.cluster)
        out = {
            "operator_image": dep["spec"]["template"]["spec"]["containers"][0]["image"],
            "postgres_image": c["spec"].get("image", ""),
            "patroni_version": c.get("status", {}).get("patroniVersion"),
        }
        try:
            cm = kubectl_json("-n", "chaos-mesh", "get", "deployment", "chaos-controller-manager")
            out["chaos_mesh_image"] = cm["spec"]["template"]["spec"]["containers"][0]["image"]
        except Exception:  # noqa: BLE001
            pass
        return out

    # ---- per-experiment cluster settings: not supported for this target yet ----
    def set_smart_shutdown_timeout(self, seconds: int) -> None:
        raise NotImplementedError("smartShutdownTimeout is a CloudNativePG setting")

    SYNC_KEYS = ("synchronous_mode", "synchronous_node_count", "synchronous_mode_strict")

    def synchronous(self) -> dict | None:
        """Synchronous settings in the CR's Patroni dynamic configuration (None = asynchronous)."""
        c = kubectl_json("-n", self.namespace, "get", "perconapgcluster", self.cluster)
        dyn = (c["spec"].get("patroni") or {}).get("dynamicConfiguration") or {}
        sync = {k: dyn[k] for k in self.SYNC_KEYS if k in dyn}
        return sync if sync.get("synchronous_mode") not in (None, "off", False) else None

    def set_synchronous(self, stanza: dict | None) -> None:
        """Maps the CNPG-style stanza onto Patroni (patroni/docs/replication_modes.rst, v4.1.5):
        method "any" -> synchronous_mode "quorum", "first" -> "on"; number -> synchronous_node_count;
        synchronous_mode_strict true blocks writes without a synchronous standby, like CNPG's
        dataDurability "required". None -> synchronous_mode "off"."""
        if stanza is None:
            dyn = {"synchronous_mode": "off", "synchronous_mode_strict": False}
        elif "synchronous_mode" in stanza:          # restoring a previously read Patroni value
            dyn = dict(stanza)
        else:
            dyn = {"synchronous_mode": "quorum" if stanza.get("method", "any") == "any" else "on",
                   "synchronous_node_count": int(stanza.get("number", 1)),
                   "synchronous_mode_strict": True}
        body = json.dumps({"spec": {"patroni": {"dynamicConfiguration": dyn}}})
        kubectl("-n", self.namespace, "patch", "perconapgcluster", self.cluster, "--type", "merge", "-p", body)

    # ---- backup and restore (pgBackRest to S3; see deploy/backup/) -----------------------------
    # Docs 3.1.1 checked 2026-12-09: backups-storage-s3.md, backups-ondemand.md, backups-clone.md,
    # backups-pitr.md. The secret pg-exp-pgbackrest-secrets (s3.conf with repo1 keys, ca.crt) is
    # created by deploy/setup.ps1; configuration secrets appear under /etc/pgbackrest/conf.d.
    BACKUP_LABEL = "pgrel.io/backup-run"
    PGBACKREST_IMAGE = "docker.io/percona/percona-pgbackrest:2.60.1-2"

    def _repo_global(self, tag: str) -> dict:
        return {"repo1-path": f"/pgbackrest/pg-exp/{tag}", "repo1-s3-uri-style": "path",
                "repo1-storage-port": "9000", "repo1-storage-ca-file": "/etc/pgbackrest/conf.d/ca.crt"}

    def _repo(self) -> dict:
        return {"name": "repo1", "s3": {"bucket": "percona-backups", "endpoint": "rustfs.backup-store.svc",
                                         "region": "us-east-1"}}

    def backup_setup(self, tag: str, immediate_checkpoint: bool = False) -> tuple[list[dict], dict]:
        """immediate_checkpoint: pgBackRest start-fast=y. Default n: "the backup will start after
        the next regular checkpoint" (pgbackrest.org/configuration.html, 2026-12-18)."""
        repo_global = self._repo_global(tag)
        if immediate_checkpoint:
            repo_global["start-fast"] = "y"
        return ([], {"backups": {"enabled": True, "pgbackrest": {
            "image": self.PGBACKREST_IMAGE,
            "configuration": [{"secret": {"name": "pg-exp-pgbackrest-secrets"}}],
            "global": repo_global,
            "repos": [self._repo()]}}})

    def restore_setup(self, tag: str, target_time: str | None) -> tuple[list[dict], dict]:
        """New cluster from the pgBackRest repo of `tag` (dataSource.pgbackrest, backups-clone.md).
        target_time None: replay all archived WAL (pgBackRest default); else --type=time."""
        # The target is quoted as in the docs example (`--target="2025-11-30 15:12:11+03"`,
        # 3.1.1 backups-pitr-cluster-clone, 2026-12-18): the value contains a space. Without the
        # quotes the first PITR trial (2026-12-18) never became ready.
        options = ["--type=time", f'--target="{target_time}"'] if target_time else []
        # The operator rejects a dataSource without spec.backups.pgbackrest.image ("spec.backups.
        # pgbackrest.image or RELATED_IMAGE_PGBACKREST is required when spec.dataSource is set",
        # operator 3.1.1 log, 2026-12-09). The recovered cluster archives to its own path so it
        # never writes into the repository it restores from.
        _, backups = self.backup_setup(f"{tag}-restored")
        return ([], {**backups, "dataSource": {"pgbackrest": {
            "stanza": "db",
            "configuration": [{"secret": {"name": "pg-exp-pgbackrest-secrets"}}],
            "global": self._repo_global(tag),
            "options": options,
            "repo": self._repo()}}})

    def start_backup(self, name: str, tag: str) -> None:
        kubectl("apply", "-f", "-", stdin=json.dumps({
            "apiVersion": "pgv2.percona.com/v2", "kind": "PerconaPGBackup",
            "metadata": {"name": name, "namespace": self.namespace, "labels": {self.BACKUP_LABEL: tag}},
            "spec": {"pgCluster": self.cluster, "repoName": "repo1", "options": ["--type=full"]}}))

    def backup_state(self, name: str) -> dict:
        b = kubectl_json("-n", self.namespace, "get", "perconapgbackup", name).get("status", {})
        state = b.get("state", "")
        return {"phase": state, "done": True if state == "Succeeded" else (False if state == "Failed" else None),
                "started": None, "stopped": b.get("completed"), "size_bytes": b.get("size"),
                "instance": None, "error": b.get("error")}

    def wait_initial_backup(self, cancel=None, timeout: float = 600) -> None:
        """Percona takes a full backup by itself when a cluster with backups is created
        (backups-pitr.md); experiments start only after it has finished."""
        import time as _t
        deadline = _t.perf_counter() + timeout
        while _t.perf_counter() < deadline:
            items = kubectl_json("-n", self.namespace, "get", "perconapgbackup")["items"]
            states = [i.get("status", {}).get("state") for i in items
                      if i["spec"].get("pgCluster") == self.cluster]
            if "Succeeded" in states and "Running" not in states and "Starting" not in states:
                return
            if cancel is not None and cancel.wait(3):
                from ..experiment import Cancelled
                raise Cancelled()
            elif cancel is None:
                _t.sleep(3)
        raise TimeoutError("the initial Percona backup did not finish in time")

    # Secrets the operator leaves behind when the cluster resource is deleted (no owner). With
    # cert-manager installed the operator issues the TLS certificates through it
    # (status: "certManagementPolicy is auto"); an old certificate secret kept from an earlier
    # cluster is then reused although it was signed by a different CA, and the standbys fail with
    # "SSL error: certificate verify failed" (seen 2026-12-09). Deleted after every cluster delete.
    KEEP_SECRETS = {"pg-exp-pgbackrest-secrets"}

    def after_delete(self) -> None:
        secrets = kubectl_json("-n", self.namespace, "get", "secrets")["items"]
        names = [s["metadata"]["name"] for s in secrets
                 if s["metadata"]["name"].startswith(f"{self.cluster}-")
                 and s["metadata"]["name"] not in self.KEEP_SECRETS
                 and not s["metadata"].get("ownerReferences")]
        if names:
            kubectl("-n", self.namespace, "delete", "secret", *names, "--ignore-not-found")

    def cleanup_backup_objects(self) -> None:
        kubectl("-n", self.namespace, "delete", "perconapgbackup", "--all", "--ignore-not-found", "--wait=false")
