"""Campaign report: one table per scenario pair (CNPG vs Percona) with mean ± sd, 95% CI.

Writes docs/<campaign>.md from results/<campaign>/ (progress.json + each experiment's runs).
Usage (from backend/):  python -m pgrel.report campaign-01
"""
import json
import sys
from pathlib import Path

from .paths import REPO_ROOT, RESULTS_DIR
from .stats import describe

METRICS = [
    ("max_commit_gap_s", "En uzun commit boşluğu (s)"),
    ("rto_write_s", "RTO, yazma (s)"),
    ("primary_switched_s", "Yeni primary devrede (s)"),
    ("full_recovery_s", "Tam toparlanma, T2 (s)"),
    ("rpo_lost_count", "Kaybolan onaylı yazma"),
    ("split_brain_writes", "Çift primary yazması"),
    ("ambiguous_writes", "Belirsiz yazma"),
]

TITLES = {
    "pod-kill": "Sert pod öldürme",
    "node-freeze": "Node dondurma, 60 s (istemci zaman aşımı yok)",
    "node-freeze-to2": "Node dondurma, 60 s (istemci zaman aşımı 2 s)",
    "partition-async": "Tam ağ ayrımı, 90 s, asenkron replikasyon",
    "partition-sync": "Tam ağ ayrımı, 90 s, senkron replikasyon",
}


def _fmt(d: dict | None, integer: bool = False) -> str:
    if not d:
        return "—"
    f = (lambda v: f"{v:.0f}") if integer else (lambda v: f"{v:.1f}".replace(".", ","))
    if d["sd"] is None:
        return f"{f(d['mean'])} (n={d['n']})"
    return (f"{f(d['mean'])} ± {f(d['sd'])} [{f(d['ci95_low'])}; {f(d['ci95_high'])}] "
            f"· medyan {f(d['median'])} · {f(d['min'])}–{f(d['max'])} (n={d['n']})")


def _runs(exp_dir: Path) -> list[dict]:
    out = []
    for p in sorted(exp_dir.glob("run-*/summary.json")):
        out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def write_report(campaign: str) -> Path:
    root = RESULTS_DIR / campaign
    progress = json.loads((root / "progress.json").read_text(encoding="utf-8"))
    scenarios = progress["scenarios"]
    lines = [
        f"# Toplu koşu raporu: {campaign}",
        "",
        "> Otomatik üretildi (`python -m pgrel.report " + campaign + "`). Her hücre: ortalama ± standart sapma "
        "[%95 güven aralığı, Student t] · medyan · en az–en çok (n = koşu sayısı). Süreler saniye; T0 = arıza anı.",
        "> Ham veri: `results/" + campaign + "/<deney>/run-NN/`. Ortam: lokal Kind kümesi; sayılar aynı koşullardaki "
        "karşılaştırma için anlamlıdır, mutlak değer değildir.",
        "",
    ]
    notes = root / "NOTES.md"  # optional hand-written notes (status of the campaign, deviations)
    if notes.exists():
        lines += [notes.read_text(encoding="utf-8").strip(), ""]
    lines += [
        "## Durum",
        "",
        "| Senaryo | Durum | Koşu | Deney klasörü |",
        "|---|---|---|---|",
    ]
    for key, e in scenarios.items():
        n = len(_runs(root / e["experiment_dir"])) if e.get("experiment_dir") else 0
        lines.append(f"| {key} | {e.get('status')} {('— ' + e['error'][:80]) if e.get('error') else ''} | "
                     f"{n}/{e.get('repetitions')} | {e.get('experiment_dir', '—')} |")

    for short, title in TITLES.items():
        pair = {t: scenarios.get(f"{t}-{short}") for t in ("cnpg", "percona")}
        if not any(pair.values()):
            continue
        runs = {t: (_runs(root / e["experiment_dir"]) if e and e.get("experiment_dir") else [])
                for t, e in pair.items()}
        lines += ["", f"## {title}", "", "| Ölçüt | CNPG | Percona |", "|---|---|---|"]
        for metric, label in METRICS:
            integer = metric in ("rpo_lost_count", "split_brain_writes", "ambiguous_writes")
            cells = [_fmt(describe([r.get(metric) for r in runs[t]]), integer) for t in ("cnpg", "percona")]
            lines.append(f"| {label} | {cells[0]} | {cells[1]} |")
    lines.append("")
    out = REPO_ROOT / "docs" / f"{campaign}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(write_report(sys.argv[1]))
