"""Switches which target owns the host port (127.0.0.1:15432 -> NodePort 30432).

Only one PostgreSQL cluster runs at a time (memory) and only one can own NodePort 30432:
  - CNPG off:    remove the additional NodePort service, hibernate (cnpg.io/hibernation=on;
                 pods deleted, PVCs kept - CNPG docs, declarative_hibernation.md)
  - CNPG on:     hibernation off, re-apply deploy/cnpg/cluster.yaml (restores the service)
  - Percona off: expose.type ClusterIP (frees the port), pause: true (docs: "gracefully stops
                 the cluster, scaling workloads to zero")
  - Percona on:  pause: false, re-apply deploy/percona/cluster.yaml (NodePort 30432)
  - Manual off:  delete the NodePort service, scale the StatefulSet to 0 (PVCs kept)
  - Manual on:   re-create the service for the recorded primary, re-apply deploy/manual/cluster.yaml

Usage (from backend/):  python -m pgrel.switch percona     |   python -m pgrel.switch status
"""
import json
import sys
import time

from .experiment import TARGETS, wait_healthy
from .kube import kubectl, kubectl_json
from .paths import REPO_ROOT

NODE_PORT = 30432
NAMESPACES = {"cnpg": "cnpg-exp", "percona": "percona-exp", "manual": "manual-exp"}


def active_target() -> str | None:
    """The target whose service currently owns NodePort 30432."""
    for name, ns in NAMESPACES.items():
        try:
            services = kubectl_json("-n", ns, "get", "svc")["items"]
        except Exception:  # noqa: BLE001 - namespace may not exist
            continue
        for svc in services:
            if any(p.get("nodePort") == NODE_PORT for p in svc["spec"].get("ports", [])):
                return name
    return None


def _cnpg_off() -> None:
    kubectl("-n", "cnpg-exp", "patch", "cluster", "pg-exp", "--type", "merge",
            "-p", json.dumps({"spec": {"managed": {"services": {"additional": []}}}}))
    kubectl("-n", "cnpg-exp", "annotate", "cluster", "pg-exp", "--overwrite", "cnpg.io/hibernation=on")


def _cnpg_on() -> None:
    kubectl("-n", "cnpg-exp", "annotate", "cluster", "pg-exp", "--overwrite", "cnpg.io/hibernation=off")
    kubectl("apply", "-f", str(REPO_ROOT / "deploy" / "cnpg" / "cluster.yaml"))


def _percona_off() -> None:
    kubectl("-n", "percona-exp", "patch", "perconapgcluster", "pg-exp", "--type", "merge",
            "-p", json.dumps({"spec": {"expose": {"type": "ClusterIP", "nodePort": None}, "pause": True}}))


def _percona_on() -> None:
    # apply first: creates the cluster the first time (setup.ps1 installs only the operator)
    kubectl("apply", "-f", str(REPO_ROOT / "deploy" / "percona" / "cluster.yaml"))
    kubectl("-n", "percona-exp", "patch", "perconapgcluster", "pg-exp", "--type", "merge",
            "-p", json.dumps({"spec": {"pause": False}}))


OFF = {"cnpg": _cnpg_off, "percona": _percona_off, "manual": lambda: TARGETS["manual"]().deactivate()}
ON = {"cnpg": _cnpg_on, "percona": _percona_on, "manual": lambda: TARGETS["manual"]().activate()}


def _wait_port_free(timeout: float = 120) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if active_target() is None:
            return
        time.sleep(3)
    raise TimeoutError("NodePort 30432 was not released")


def activate(name: str, log=print, healthy_timeout: float = 900) -> None:
    if name not in ON:
        raise ValueError(f"unknown target: {name}")
    current = active_target()
    if current == name:
        log(f"{name} already owns the port; waiting until healthy")
    else:
        for other in ON:
            if other != name:
                log(f"stopping {other}")
                try:
                    OFF[other]()
                except Exception as e:  # noqa: BLE001 - the other target may not be installed
                    log(f"  ({other}: {str(e)[:120]})")
        _wait_port_free()
        log(f"starting {name}")
        ON[name]()
    wait_healthy(TARGETS[name](), timeout=healthy_timeout)
    log(f"{name} is active and healthy")


def main(argv=None) -> int:
    args = argv or sys.argv[1:]
    if not args or args[0] == "status":
        print(f"active target: {active_target()}")
        return 0
    activate(args[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
