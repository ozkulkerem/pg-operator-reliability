"""Cluster lifecycle helpers used by operations that change the cluster itself (minor upgrade).

Every target describes its cluster with the same small set of attributes:
  cr_kind        - the custom resource ("cluster" for CNPG, "perconapgcluster" for Percona)
  manifest       - the deploy file that creates it (path relative to the repo root)
  image_field    - the spec field that holds the PostgreSQL image
  pod_selector   - label selector of the PostgreSQL instance pods
  pvc_selector   - label selector of the cluster's volumes
  container      - name of the PostgreSQL container in an instance pod
  upgrade_images - (from, to) images of the minor upgrade experiment
"""
import json
import time

from .kube import kubectl, kubectl_json
from .paths import REPO_ROOT


def _sleep(cancel, seconds: float) -> None:
    if cancel is None:
        time.sleep(seconds)
    elif cancel.wait(seconds):
        from .experiment import Cancelled
        raise Cancelled()


def manifest_objects(target) -> list[dict]:
    """The deploy file as JSON objects (kubectl converts the YAML; no YAML library needed)."""
    text = kubectl("create", "--dry-run=client", "-o", "json", "-f", str(REPO_ROOT / target.manifest))
    # A multi-document file comes back as JSON objects one after another.
    decoder, objects, i = json.JSONDecoder(), [], 0
    while i < len(text):
        if text[i].isspace():
            i += 1
            continue
        obj, i = decoder.raw_decode(text, i)
        objects.extend(obj["items"] if obj.get("kind") == "List" else [obj])
    return objects


def _apply(objects: list[dict]) -> None:
    # One object at a time: wrapped in a v1 List, kubectl validated the Percona CR on the client
    # against an incomplete schema ("missing required field querySource" in spec.pmm, 2026-12-09),
    # while the same object on its own passes (server-side validation).
    for obj in objects:
        kubectl("apply", "-f", "-", stdin=json.dumps(obj))


def instance_pods(target) -> list[dict]:
    """PostgreSQL instance pods: name, image of the PostgreSQL container, ready, terminating."""
    pods = kubectl_json("-n", target.namespace, "get", "pods", "-l", target.pod_selector)["items"]
    out = []
    for p in pods:
        image = next((c["image"] for c in p["spec"]["containers"] if c["name"] == target.container), "")
        ready = any(c.get("type") == "Ready" and c.get("status") == "True"
                    for c in p.get("status", {}).get("conditions", []))
        out.append({"name": p["metadata"]["name"], "image": image, "ready": ready,
                    "terminating": "deletionTimestamp" in p["metadata"]})
    return sorted(out, key=lambda x: x["name"])


def delete_cluster(target, cancel=None, log=print, timeout: float = 600, force: bool = False) -> None:
    """Deletes the cluster resource and waits until its pods are gone, then deletes its volumes.

    force: right after the resource, the instance pods are deleted with grace period 0, so no
    instance shuts down cleanly (a sudden loss of the whole cluster). Without it the pods get the
    normal graceful shutdown (CNPG: smart shutdown, up to smartShutdownTimeout)."""
    ns = target.namespace
    log(f"deleting {target.cr_kind}/{target.cluster}" + (" (pods forced)" if force else ""))
    kubectl("-n", ns, "delete", target.cr_kind, target.cluster, "--ignore-not-found", "--wait=false")
    if force:
        kubectl("-n", ns, "delete", "pod", "-l", target.pod_selector, "--grace-period=0", "--force",
                "--ignore-not-found", "--wait=false")
    deadline = time.perf_counter() + timeout
    while True:
        left = kubectl("-n", ns, "get", target.cr_kind, target.cluster, "--ignore-not-found", "-o", "name").strip()
        if not left and not instance_pods(target):
            break
        if time.perf_counter() > deadline:
            raise TimeoutError(f"{target.cr_kind}/{target.cluster} was not deleted in time "
                               f"(resource left: {bool(left)}, pods: {[p['name'] for p in instance_pods(target)]})")
        _sleep(cancel, 1)
    log("resource and pods gone")
    kubectl("-n", ns, "delete", "pvc", "-l", target.pvc_selector, "--ignore-not-found", "--wait=true",
            timeout=300)
    log("volumes deleted")
    after = getattr(target, "after_delete", None)
    if after is not None:
        after()
        log("leftover secrets deleted")


def create_cluster(target, image: str | None = None, extra_spec: dict | None = None,
                   extra_objects: list[dict] | None = None, log=print) -> None:
    """Creates the cluster from the deploy file (does not wait). `image` replaces the PostgreSQL
    image (None: the file's), `extra_spec` is merged into the top level of spec, `extra_objects`
    (e.g. a CNPG ObjectStore) are applied first."""
    objects = manifest_objects(target)
    for obj in objects:
        if obj["kind"].lower() == target.cr_kind_full.lower():
            if hasattr(target, "customize"):     # manual: the fields sit deeper in a StatefulSet
                target.customize(obj, image, extra_spec or {})
                continue
            if image:
                obj["spec"][target.image_field] = image
            obj["spec"].update(extra_spec or {})
    log(f"creating {target.cluster}" + (f" with {image}" if image else ""))
    _apply(list(extra_objects or []) + objects)


def recreate(target, image: str | None = None, extra_spec: dict | None = None, cancel=None,
             log=print, timeout: float = 900, extra_objects: list[dict] | None = None) -> None:
    """Deletes the cluster and its volumes, then creates it again from the deploy file (see
    create_cluster). Returns when the cluster is healthy and, if `image` is given, every instance
    runs it."""
    from .experiment import wait_healthy

    delete_cluster(target, cancel=cancel, log=log, timeout=timeout)
    create_cluster(target, image, extra_spec, extra_objects, log=log)
    wait_healthy(target, timeout=timeout, cancel=cancel)
    if image:
        wrong = [p["name"] for p in instance_pods(target) if p["image"] != image]
        if wrong:
            raise RuntimeError(f"recreated cluster does not run {image}: {wrong}")


def primary_sql(target, sql: str) -> str:
    """Runs SQL as the database superuser on the current primary (kubectl exec, local socket).
    Used for administrative steps the application user may not run (e.g. pg_switch_wal)."""
    primary = target.status().primary
    return kubectl("-n", target.namespace, "exec", primary, "-c", target.container, "--",
                   "psql", "-v", "ON_ERROR_STOP=1", "-AtX", "-c", sql).strip()


def set_image(target, image: str) -> None:
    body = json.dumps({"spec": {target.image_field: image}})
    kubectl("-n", target.namespace, "patch", target.cr_kind, target.cluster, "--type", "merge", "-p", body)


def apply_base(target) -> None:
    """Re-applies the deploy file unchanged (removes experiment-only fields such as a start image)."""
    _apply(manifest_objects(target))
