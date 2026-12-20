"""Campaign report: one table per scenario group with every target side by side.

Writes docs/<campaign>.md from results/<campaign>/ (progress.json + each experiment's runs).
Usage (from backend/):  python -m pgrel.report campaign-02
"""
import json
import sys
from collections import Counter
from pathlib import Path

from .paths import REPO_ROOT, RESULTS_DIR
from .scenarios import groups_of
from .stats import describe

# key -> (label, kind, explanation). kind: s = seconds, n = count, ms, yes = in how many runs, text
METRICS = {
    "max_commit_gap_s": ("En uzun commit boşluğu (s)", "s", "Uygulamanın art arda iki başarılı yazması arasındaki en uzun süre. Kesintinin ana ölçüsü."),
    "rto_write_s": ("RTO, yazma (s)", "s", "Arızadan, kesinti sonrası ilk başarılı yazmaya kadar geçen süre. Yazmalar hiç hata almadıysa 0."),
    "primary_switched_s": ("Yeni primary devrede (s)", "s", "Başka bir sunucunun primary olduğu an. Çizgi: primary değişmedi."),
    "full_recovery_s": ("Tam toparlanma, T2 (s)", "s", "Kümenin bütün sunucularıyla yeniden hazır olduğu ve bütün kopyaların primary'yi izlediği an. campaign-01'de kopyaların izleyip izlemediği denetlenmiyordu."),
    "replica_stuck": ("Geride kalan kopya (koşu)", "yes", "Küme sağlıklı göründüğü hâlde bir kopyanın primary'yi izlemediği koşu sayısı. Bu koşularda T2 boştur."),
    "rpo_lost_count": ("Kaybolan onaylı yazma", "n", "Uygulamaya 'kaydedildi' denmiş ama sonunda tabloda olmayan yazma sayısı (RPO)."),
    "lost_before_crash_s": ("Kaybın kapsadığı süre (s)", "s", "Kaybolan ilk yazma ile felaket arasındaki süre. 0: felaketten önceki yazmalarda kayıp yok."),
    "split_brain_writes": ("Çift primary yazması", "n", "Yeni primary varken eski primary'nin onayladığı ve sonra kaybolan yazmalar."),
    "ambiguous_writes": ("Belirsiz yazma", "n", "Uygulamanın hata aldığı ama aslında kaydedilmiş yazmalar."),
    "failed_writes": ("Hatalı yazma denemesi", "n", "Arıza ya da işlem başladıktan sonra hata alan denemeler."),
    "outage_detected_s": ("Alarm anı (s)", "s", "Yalnız elle yönetim: gözcünün alarm verdiği an. Çizgi: alarm çalmadı."),
    "runbook_action": ("Nöbetçi ne yaptı", "text", "Yalnız elle yönetim. Parantez içi: kaç koşuda."),
    "backup_duration_s": ("Yedek süresi (s)", "s", "Yedeğin istenmesinden tamamlanmasına kadar."),
    "latency_before_p99_ms": ("Yazma gecikmesi p99, önce (ms)", "ms", "Yazmaların %99'u bu süreden kısa sürdü; yedekten önce."),
    "latency_during_p99_ms": ("Yazma gecikmesi p99, yedek sırasında (ms)", "ms", "Aynı ölçü, yedek alınırken."),
    "latency_during_max_ms": ("En uzun yazma, yedek sırasında (ms)", "ms", "Yedek alınırken en yavaş yazma."),
    "delete_duration_s": ("Silinmesi (s)", "s", "Kümenin ve disklerinin silinmesi."),
    "restore_duration_s": ("Geri yükleme (s)", "s", "Yeni kümenin oluşturulmasından tam toparlanmaya kadar."),
    "pitr_missing_before_target": ("Hedeften önce olup gelmeyen", "n", "0 olmalı: hedef andan önce onaylanan her yazma geri gelmeli."),
    "pitr_present_after_target": ("Hedeften sonra olup gelen", "n", "0 olmalı: hedef andan sonraki hiçbir yazma gelmemeli."),
}
ACTIONS = {"no-alarm": "alarm çalmadı", "recovered-before-action": "kendiliğinden döndü", "failover": "failover yaptı"}


def _fmt(d: dict | None, kind: str) -> str:
    if not d:
        return "—"
    f = (lambda v: f"{v:.0f}") if kind == "n" else (lambda v: f"{v:.1f}".replace(".", ","))
    if d["sd"] is None:
        return f"{f(d['mean'])} (n={d['n']})"
    return (f"{f(d['mean'])} ± {f(d['sd'])} [{f(d['ci95_low'])}; {f(d['ci95_high'])}] "
            f"· medyan {f(d['median'])} · {f(d['min'])}–{f(d['max'])} (n={d['n']})")


def cell(runs: list[dict], metric: str) -> str:
    kind = METRICS[metric][1]
    values = [r.get(metric) for r in runs]
    known = [v for v in values if v is not None]
    if kind == "yes":
        return f"{sum(map(bool, known))}/{len(known)}" if known else "—"
    if kind == "text":
        return ", ".join(f"{ACTIONS.get(v, v)} ({n})" for v, n in Counter(known).most_common()) or "—"
    return _fmt(describe(values), kind)


def load_runs(exp_dir: Path) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(exp_dir.glob("run-*/summary.json"))]


def write_report(campaign: str) -> Path:
    root = RESULTS_DIR / campaign
    progress = json.loads((root / "progress.json").read_text(encoding="utf-8"))
    entries = progress["scenarios"]
    runs = {k: load_runs(root / e["experiment_dir"]) if e.get("experiment_dir") else [] for k, e in entries.items()}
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
    lines += ["## Durum", "", "| Senaryo | Durum | Koşu | Yinelenen hata | Deney klasörü |", "|---|---|---|---|---|"]
    for key, e in entries.items():
        error = ("— " + e["error"][:80]) if e.get("error") else ""
        lines.append(f"| {key} | {e.get('status')} {error} | {len(runs[key])}/{e.get('repetitions')} | "
                     f"{len(e.get('errors', []))} | {e.get('experiment_dir', '—')} |")

    used: list[str] = []
    for g in groups_of(campaign):
        columns = [s for s in g.scenarios if runs.get(s.key)]
        if not columns:
            continue
        lines += ["", f"## {g.title}", ""]
        if g.what:
            lines += [f"**Ne yapılıyor?** {g.what}", "", f"**Neden?** {g.why}", ""]
        lines += ["| Ölçüt | " + " | ".join(s.label for s in columns) + " |", "|---|" + "---|" * len(columns)]
        for metric in g.metrics:
            cells = [cell(runs[s.key], metric) for s in columns]
            if all(c == "—" for c in cells):
                continue
            if metric not in used:
                used.append(metric)
            lines.append(f"| {METRICS[metric][0]} | " + " | ".join(cells) + " |")
    lines += ["", "## Ölçütler ne anlama geliyor?", "", "| Ölçüt | Anlamı |", "|---|---|"]
    lines += [f"| {METRICS[m][0]} | {METRICS[m][2]} |" for m in used]
    lines.append("")
    out = REPO_ROOT / "docs" / f"{campaign}.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(write_report(sys.argv[1]))
