"""Writes the experiment-level summary files: summary.csv and SUMMARY.md."""
import csv
from pathlib import Path

from .interpretation import interpret
from .stats import describe

SUMMARY_FIELDS = ["run", "timestamp", "fault", "old_primary", "new_primary", "first_error_s", "rto_write_s",
                  "outage_window_s", "max_commit_gap_s", "longest_attempt_s", "target_selected_s", "primary_switched_s", "fault_healed_s",
                  "full_recovery_s", "healthy_reported_s", "replica_stuck", "warmup_s", "confirmed_writes", "failed_writes",
                  "rpo_lost_count", "rpo_lost_span_s", "lost_before_switch", "split_brain_writes",
                  "split_brain_window_s", "metrics_max_primaries", "ambiguous_writes"]
MEDIAN_FIELDS = ["rto_write_s", "outage_window_s", "max_commit_gap_s", "primary_switched_s",
                 "full_recovery_s", "rpo_lost_count", "split_brain_writes", "longest_attempt_s"]


def medians(runs: list[dict]) -> dict:
    """Per metric: n, mean, sd, 95% CI, median, min, max (see stats.describe)."""
    return {name: describe([r.get(name) for r in runs]) for name in MEDIAN_FIELDS}


def write_summary(exp_dir: Path, runs: list[dict], meta: dict) -> None:
    with open(exp_dir / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SUMMARY_FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(runs)

    cfg = meta["config"]
    lines = [
        f"# Deney sonucu: {cfg['target']} × {cfg['fault']}",
        "",
        f"- Başlangıç: {meta.get('started_at')} · Tekrar: {len(runs)} · Yazma aralığı: {cfg['interval_s']} s",
        f"- Sürümler: {meta.get('versions')}",
        f"- Ayarlar: {meta.get('settings')}",
        "- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.",
        "",
        "| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi "
        "| Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in runs:
        lines.append(
            f"| {r['run']} | {r['old_primary']} → {r['new_primary']} | {r['first_error_s']} | "
            f"**{r['rto_write_s']}** | {r['outage_window_s']} | {r.get('max_commit_gap_s')} | {r.get('target_selected_s')} | "
            f"{r['primary_switched_s']} | {r['full_recovery_s']} | {r['confirmed_writes']} | "
            f"{r['failed_writes']} | **{r['rpo_lost_count']}** | {r.get('split_brain_writes', 0)} | {r['ambiguous_writes']} |")
    lines += ["", "**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):"]
    for name, m in medians(runs).items():
        if not m:
            lines.append(f"- `{name}`: —")
            continue
        spread = (f" ± {m['sd']:.2f} · [{m['ci95_low']:.2f}, {m['ci95_high']:.2f}]" if m["sd"] is not None else "")
        lines.append(f"- `{name}`: n={m['n']} · {m['mean']:.2f}{spread} · {m['median']:.2f} · "
                     f"{m['min']:.2f}–{m['max']:.2f}")
    lines += ["", "## Otomatik ön yorum", ""]
    for note in interpret(runs, meta):
        source = f" ([kaynak]({note['source']}))" if note.get("source") else ""
        lines.append(f"- **{note['title']}** {note['text']}{source}")
    lines.append("")
    (exp_dir / "SUMMARY.md").write_text("\n".join(lines), encoding="utf-8")
