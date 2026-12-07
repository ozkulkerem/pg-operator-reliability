"""Small helpers around kubectl.

All timings in this package use `time.perf_counter()`: the writer, the fault
injection and the status watcher run in the same process, so they share one clock.
"""
import json
import subprocess


class KubectlError(RuntimeError):
    pass


def kubectl(*args: str, timeout: float = 60, stdin: str | None = None) -> str:
    result = subprocess.run(
        ["kubectl", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=timeout,
        input=stdin,
    )
    if result.returncode != 0:
        raise KubectlError(f"kubectl {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def kubectl_json(*args: str, timeout: float = 30) -> dict:
    return json.loads(kubectl(*args, "-o", "json", timeout=timeout))
