"""One-off migration: Turkish-named example 1 results -> English names.

    sonuclar/ornek-01/<ts>/{ayar.json, kosu-NN/{yazmalar.csv, olaylar.csv, ozet.json, operator.log}}
 -> results/example-01/<ts>/{config.json, run-NN/{attempts.csv, events.csv, summary.json, operator.log}}

Then metrics are recomputed from the raw CSVs and compared with the old summaries.
Usage (from backend/):  python scripts/migrate_example01.py

Already run on 2026-12-07 (result: all metrics identical); the old folder was then removed.
Kept as a record of how results/example-01 was produced.
"""
import csv
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pgrel.paths import REPO_ROOT, RESULTS_DIR  # noqa: E402
from pgrel.recompute import recompute_experiment  # noqa: E402

OLD_ROOT = REPO_ROOT / "sonuclar" / "ornek-01"
NEW_ROOT = RESULTS_DIR / "example-01"

FAULT_NAMES = {"primary-pod-sil": "primary-pod-kill", "primary-pod-sil-nazik": "primary-pod-delete-graceful"}
EVENT_NAMES = {"ariza_verildi": "fault_injected", "ariza_komutu_dondu": "fault_command_returned",
               "durum": "status", "durum_okunamadi": "status_unavailable"}
SUMMARY_KEYS = {
    "zaman": "timestamp", "hedef": "target", "ariza": "fault", "eski_primary": "old_primary",
    "yeni_primary": "new_primary", "yeni_primary_secildi_s": "primary_switched_s",
    "tam_toparlanma_s": "full_recovery_s", "deneme_sayisi": "attempt_count",
    "onayli_yazma": "confirmed_writes", "hatali_yazma": "failed_writes", "ilk_hata_s": "first_error_s",
    "rto_yazma_s": "rto_write_s", "kesinti_penceresi_s": "outage_window_s",
    "rpo_kayip_adet": "rpo_lost_count", "rpo_kayip_sure_s": "rpo_lost_span_s",
    "kayip_numaralar": "lost_ids", "belirsiz_yazma": "ambiguous_writes", "hata_turleri": "error_types",
}
COMPARED = ["first_error_s", "rto_write_s", "outage_window_s", "confirmed_writes", "failed_writes",
            "rpo_lost_count", "rpo_lost_span_s", "ambiguous_writes"]


def translate_detail(detail: str) -> str:
    return (detail.replace("hedef=", "target=").replace("hazir=", "ready=").replace("faz=", "phase="))


def migrate_run(old: Path, new: Path, run_no: int) -> dict:
    new.mkdir(parents=True, exist_ok=True)
    with open(old / "yazmalar.csv", encoding="utf-8") as f, \
            open(new / "attempts.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["id", "start_s", "end_s", "success", "in_table", "error"])
        for r in csv.DictReader(f):
            w.writerow([r["no"], r["bas_s"], r["bit_s"], r["basarili"], r["tabloda"], r["hata"]])

    events = []
    with open(old / "olaylar.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            events.append({"t_s": r["t_s"], "event": EVENT_NAMES.get(r["olay"], r["olay"]),
                           "detail": translate_detail(r["ayrinti"])})
    with open(new / "events.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["t_s", "event", "detail"])
        w.writeheader()
        w.writerows(events)

    old_summary = json.loads((old / "ozet.json").read_text(encoding="utf-8"))
    summary = {"run": run_no}
    summary.update({SUMMARY_KEYS[k]: v for k, v in old_summary.items()})
    summary["fault"] = FAULT_NAMES[summary["fault"]]
    # target_selected_s did not exist in the old format: derive it from the status timeline
    summary["target_selected_s"] = None
    for e in events:
        m = re.search(r"target=(\S+)", e["detail"])
        if e["event"] == "status" and m and m.group(1) not in (summary["old_primary"], "pending"):
            summary["target_selected_s"] = float(e["t_s"])
            break
    (new / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    if (old / "operator.log").exists():
        shutil.copyfile(old / "operator.log", new / "operator.log")
    return {k: old_summary[o] for o, k in SUMMARY_KEYS.items() if k in COMPARED}


def main() -> int:
    problems = 0
    for old_exp in sorted(p for p in OLD_ROOT.iterdir() if p.is_dir()):
        new_exp = NEW_ROOT / old_exp.name
        settings = json.loads((old_exp / "ayar.json").read_text(encoding="utf-8"))
        meta = {
            "config": {
                "target": settings["hedef"], "fault": FAULT_NAMES[settings["ariza"]],
                "repetitions": settings["tekrar"], "interval_s": settings["aralik"],
                "warmup_s": settings["isinma"], "post_fault_s": settings["sonrasi"],
                "rest_s": settings["bekleme"], "watch_timeout_s": 300, "group": "example-01",
                "extra": {},
            },
            "started_at": settings["baslangic"],
            "versions": {"operator_image": settings["surumler"]["operator_imaji"],
                         "postgres_image": settings["surumler"]["postgres_imaji"]},
            # lease duration observed with `kubectl get lease pgdeney` on 2026-12-07;
            # smartShutdownTimeout was not recorded at the time.
            "settings": {"lease_duration_s": 15, "smart_shutdown_timeout_s": None, "lease_holder": None},
            "migrated_from": f"sonuclar/ornek-01/{old_exp.name}",
        }
        new_exp.mkdir(parents=True, exist_ok=True)
        (new_exp / "config.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        expected = {}
        for i, old_run in enumerate(sorted(old_exp.glob("kosu-*")), 1):
            expected[i] = migrate_run(old_run, new_exp / f"run-{i:02d}", i)
        runs = recompute_experiment(new_exp)
        for r in runs:
            for k in COMPARED:
                if r[k] != expected[r["run"]][k]:
                    problems += 1
                    print(f"MISMATCH {new_exp.name} run {r['run']} {k}: {expected[r['run']][k]} != {r[k]}")
        print(f"{old_exp.name}: {len(runs)} runs migrated and recomputed")
    print("OK: all metrics identical" if problems == 0 else f"{problems} mismatches")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
