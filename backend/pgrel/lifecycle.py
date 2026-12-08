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


def recreate(target, image: str, extra_spec: dict | None = None, cancel=None, log=print,
             timeout: float = 900) -> None:
    """Deletes the cluster and its volumes, then creates it again from the deploy file with
    `image` (and `extra_spec` merged into spec). Returns when the cluster is healthy and every
    instance runs `image`."""
    from .experiment import wait_healthy

    ns = target.namespace
    log(f"deleting {target.cr_kind}/{target.cluster}")
    kubectl("-n", ns, "delete", target.cr_kind, target.cluster, "--ignore-not-found", "--wait=false")
    deadline = time.perf_counter() + timeout
    while True:
        left = kubectl("-n", ns, "get", target.cr_kind, target.cluster, "--ignore-not-found", "-o", "name").strip()
        pods = instance_pods(target)
        if not left and not pods:
            break
        if time.perf_counter() > deadline:
            raise TimeoutError(f"{target.cr_kind}/{target.cluster} was not deleted in time")
        _sleep(cancel, 2)
    kubectl("-n", ns, "delete", "pvc", "-l", target.pvc_selector, "--ignore-not-found", "--wait=true",
            timeout=300)

    objects = manifest_objects(target)
    for obj in objects:
        if obj["kind"].lower() == target.cr_kind_full.lower():
            obj["spec"][target.image_field] = image
            obj["spec"].update(extra_spec or {})
    log(f"creating {target.cluster} with {image}")
    _apply(objects)
    wait_healthy(target, timeout=timeout, cancel=cancel)
    pods = instance_pods(target)
    wrong = [p["name"] for p in pods if p["image"] != image]
    if wrong:
        raise RuntimeError(f"recreated cluster does not run {image}: {wrong}")


def set_image(target, image: str) -> None:
    body = json.dumps({"spec": {target.image_field: image}})
    kubectl("-n", target.namespace, "patch", target.cr_kind, target.cluster, "--type", "merge", "-p", body)


def apply_base(target) -> None:
    """Re-applies the deploy file unchanged (removes experiment-only fields such as a start image)."""
    _apply(manifest_objects(target))
