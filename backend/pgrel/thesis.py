"""Thesis tables and figures, generated from the raw campaign data.

Every number the thesis quotes from the campaign comes from here, so that it can be traced back
to results/<campaign>/<experiment>/run-NN/summary.json.

Writes to docs/thesis/<campaign>/:
  all-metrics.csv   every numeric metric of every scenario: n, mean, sd, 95% CI, median, min, max
  tables.md         the compact tables of the findings chapter (median and range; Turkish)
  ek-b.md           appendix B: every reported metric with mean, sd, 95% CI, median and range
  sekil-*.png/.svg  the figures (300 dpi PNG for Word, SVG for editing)

Usage (from backend/):  python -m pgrel.thesis campaign-02
Needs matplotlib (requirements-analysis.txt); the experiment engine itself does not.
"""
import csv
import json
import sys
from pathlib import Path

from .paths import REPO_ROOT, RESULTS_DIR
from .report import cell, load_runs
from .scenarios import GROUPS, Scenario
from .stats import describe

# Groups by thesis section.
FAULT_GROUPS = ["pod-kill", "pod-kill-chaos", "pod-delete", "node-freeze", "partition-peers",
                "partition-async", "partition-sync"]
UPGRADE_GROUPS = ["upgrade"]
DISASTER_GROUPS = ["restore-delete", "restore-crash"]

# Short Turkish group names for figure rows and table rows.
SHORT = {
    "pod-kill": "Pod öldürme", "pod-kill-chaos": "Pod öldürme (Chaos Mesh)",
    "pod-delete": "Pod'u düzgün kapatma", "node-freeze": "Düğüm dondurma, 10 dk",
    "partition-peers": "Ağ ayrımı, komşular", "partition-async": "Tam ağ ayrımı, asenkron",
    "partition-sync": "Tam ağ ayrımı, senkron", "upgrade": "Küçük sürüm yükseltme",
    "backup": "Yük altında yedek", "restore-delete": "Felaket: zorla silme",
    "restore-crash": "Felaket: ani çökme", "restore-pitr": "PITR",
}
TARGET_NAME = {"cnpg": "CNPG", "percona": "Percona", "manual": "Elle"}
TARGET_ORDER = ["cnpg", "percona", "manual"]
# Reference palette, first three categorical slots (validated all-pairs, light surface), plus a
# marker shape per target so that the figures stay readable in grey print.
COLOR = {"cnpg": "#257de0", "percona": "#f47230", "manual": "#00b894"}
MARKER = {"cnpg": "o", "percona": "s", "manual": "^"}
TEXT, TEXT2, GRID = "#191919", "#666666", "#e3e3e3"


def variant(s: Scenario) -> str:
    """Row label of a scenario inside its group: the target, plus what sets it apart."""
    name = TARGET_NAME[s.target]
    k = s.key
    if k.endswith("-fast"):
        return f"{name} (hızlı ekip)"
    if k.endswith("-slow"):
        return f"{name} (yavaş ekip)"
    if k.endswith("-upgrade-restart"):
        return f"{name} (yeniden başlatma)"
    if k.endswith("-upgrade-switchover"):
        return f"{name} (önce switchover)"
    return name


def ordered(scenarios: list[Scenario]) -> list[Scenario]:
    """Same target order in every group: CNPG, Percona, manual (variants in campaign order)."""
    return sorted(scenarios, key=lambda s: TARGET_ORDER.index(s.target))


def load(campaign: str) -> dict[str, list[dict]]:
    root = RESULTS_DIR / campaign
    entries = json.loads((root / "progress.json").read_text(encoding="utf-8"))["scenarios"]
    return {k: load_runs(root / e["experiment_dir"]) for k, e in entries.items() if e.get("experiment_dir")}


def values(runs: list[dict], metric: str) -> list:
    return [r.get(metric) for r in runs]


# --- numbers ----------------------------------------------------------------------------------

def num(v: float, digits: int = 1) -> str:
    return f"{v:.{digits}f}".replace(".", ",")


def med_range(runs: list[dict], metric: str, digits: int = 1) -> str:
    d = describe(values(runs, metric))
    if not d:
        return "—"
    if d["min"] == d["max"]:
        return num(d["median"], digits)
    return f"{num(d['median'], digits)} ({num(d['min'], digits)}–{num(d['max'], digits)})"


def total(runs: list[dict], metric: str) -> str:
    vs = [v for v in values(runs, metric) if v is not None]
    return f"{sum(vs):.0f}" if vs else "—"


def count_true(runs: list[dict], metric: str) -> str:
    vs = [v for v in values(runs, metric) if v is not None]
    return f"{sum(map(bool, vs))}/{len(vs)}" if vs else "—"


def write_all_metrics(runs: dict[str, list[dict]], out: Path) -> None:
    with open(out / "all-metrics.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "scenario", "target", "metric", "n", "mean", "sd", "ci95_low", "ci95_high",
                    "median", "min", "max", "none_count"])
        for g in GROUPS:
            for s in g.scenarios:
                rs = runs.get(s.key, [])
                keys = sorted({k for r in rs for k, v in r.items()
                               if isinstance(v, (int, float)) and not isinstance(v, bool) and k != "run"})
                for k in keys:
                    vs = values(rs, k)
                    d = describe(vs)
                    if not d:
                        continue
                    w.writerow([g.key, s.key, s.target, k, d["n"]] +
                               [("" if d[c] is None else round(d[c], 4))
                                for c in ["mean", "sd", "ci95_low", "ci95_high", "median", "min", "max"]] +
                               [sum(v is None for v in vs)])


def md_table(head: list[str], rows: list[list[str]]) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


def rows_for(groups: list[str], runs, make) -> list[list[str]]:
    rows = []
    for g in GROUPS:
        if g.key not in groups:
            continue
        for s in ordered(g.scenarios):
            if runs.get(s.key):
                rows.append([SHORT[g.key], variant(s)] + make(runs[s.key]))
    return rows


def write_tables(runs: dict[str, list[dict]], campaign: str, out: Path) -> None:
    L = [f"# Tez tabloları: {campaign}", "",
         f"> Otomatik üretildi (`python -m pgrel.thesis {campaign}`); elle değiştirmeyin. Hücre: ortanca "
         "(en az–en çok), 10 koşu. Süreler saniye, T0 = arıza ya da işlem anı. Ortalama, standart sapma ve "
         "%95 güven aralığı: `all-metrics.csv`.", ""]

    L += ["## Kullanıcı açısından: arızalar ve yükseltme", "",
          "Yazamadığı süre = en uzun yazma boşluğu. En uzun bekleme = tek bir yazma isteğinin cevap ya da "
          "hata almadan beklediği en uzun süre. Kayıp = \"kaydedildi\" denip sonunda tabloda olmayan yazma. "
          "Belirsiz = hata alınıp aslında kaydedilmiş yazma (10 koşu toplamı).", ""]
    L += md_table(["Senaryo", "Yaklaşım", "Yazamadığı süre (s)", "En uzun bekleme (s)", "Kayıp (yazma)",
                   "Kaybın süresi (s)", "Belirsiz (toplam)"],
                  rows_for(FAULT_GROUPS + UPGRADE_GROUPS, runs, lambda r: [
                      med_range(r, "max_commit_gap_s"), med_range(r, "longest_attempt_s"),
                      med_range(r, "rpo_lost_count", 0), med_range(r, "rpo_lost_span_s"),
                      total(r, "ambiguous_writes")]))

    L += ["", "## Sistem açısından: arızalar ve yükseltme", "",
          "T1 = ilk hatadan sonraki ilk başarılı yazma (yazmalar hiç hata almadıysa 0). Yeni birincil = başka "
          "bir sunucunun birincil olduğu an (boş: birincil değişmedi). T2 = küme sağlıklı ve iki kopya da "
          "birincili izliyor. Geride kalan kopya: T2'nin 180 s içinde gelmediği koşu sayısı.", ""]
    L += md_table(["Senaryo", "Yaklaşım", "T1 (s)", "Yeni birincil (s)", "T2 (s)", "Geride kalan kopya",
                   "Çift birincil yazması (toplam)"],
                  rows_for(FAULT_GROUPS + UPGRADE_GROUPS, runs, lambda r: [
                      med_range(r, "rto_write_s"), med_range(r, "primary_switched_s"),
                      med_range(r, "full_recovery_s"), count_true(r, "replica_stuck"),
                      total(r, "split_brain_writes")]))

    L += ["", "## Elle yönetim: alarm anı", ""]
    L += md_table(["Senaryo", "Yaklaşım", "Alarm (s)", "Nöbetçi ne yaptı (koşu)"],
                  [r for r in rows_for(FAULT_GROUPS, runs, lambda r: [
                      med_range(r, "outage_detected_s").replace("—", "çalmadı"), cell(r, "runbook_action")])
                   if r[1].startswith("Elle")])

    L += ["", "## Yük altında yedek", ""]
    L += md_table(["Yaklaşım", "Yedek süresi (s)", "p99 gecikme önce (ms)", "p99 gecikme yedek sırasında (ms)",
                   "En yavaş yazma, yedek sırasında (ms)", "Hatalı deneme (toplam)"],
                  [r[1:] for r in rows_for(["backup"], runs, lambda r: [
                      med_range(r, "backup_duration_s"), med_range(r, "latency_before_p99_ms"),
                      med_range(r, "latency_during_p99_ms"), med_range(r, "latency_during_max_ms", 0),
                      total(r, "failed_writes")])])

    L += ["", "## Felaket ve geri yükleme", "",
          "Kayıp süresi = kaybolan ilk yazmadan felakete kadar geçen süre (0: kayıp yok). Geri yükleme = yeni "
          "kümenin oluşturulmasından tam toparlanmaya kadar. T1 = felaketten sonraki ilk başarılı yazma.", ""]
    L += md_table(["Senaryo", "Yaklaşım", "Kayıp (yazma)", "Kayıplı koşu", "Kaybın süresi (s)",
                   "Geri yükleme (s)", "T1 (s)"],
                  rows_for(DISASTER_GROUPS, runs, lambda r: [
                      med_range(r, "rpo_lost_count", 0),
                      f"{sum(1 for v in values(r, 'rpo_lost_count') if v)}/{len(r)}",
                      med_range(r, "lost_before_crash_s"), med_range(r, "restore_duration_s"),
                      med_range(r, "rto_write_s")]))

    L += ["", "## Belirli bir ana dönme (PITR)", "",
          "Her ikisi de 0 olmalı: hedeften önce onaylanan her yazma geri gelmeli, hedeften sonraki hiçbiri "
          "gelmemeli (10 koşu toplamı).", ""]
    L += md_table(["Yaklaşım", "Hedeften önce olup gelmeyen", "Hedeften sonra olup gelen", "Geri yükleme (s)",
                   "T1 (s)"],
                  [r[1:] for r in rows_for(["restore-pitr"], runs, lambda r: [
                      total(r, "pitr_missing_before_target"), total(r, "pitr_present_after_target"),
                      med_range(r, "restore_duration_s"), med_range(r, "rto_write_s")])])
    L.append("")
    (out / "tables.md").write_text("\n".join(L), encoding="utf-8")


# --- figures ----------------------------------------------------------------------------------

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 10,
        "svg.fonttype": "none", "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT, "xtick.color": TEXT2,
        "ytick.color": TEXT, "axes.spines.top": False, "axes.spines.right": False,
    })
    return plt


def _comma(v, _pos=None) -> str:
    if v == 0:
        return "0"
    s = f"{v:g}"
    return s.replace(".", ",")


def strip_rows(groups: list[str], runs) -> list[tuple[str, Scenario | None]]:
    """Figure rows top to bottom: a header row per group, then its scenarios."""
    rows: list[tuple[str, Scenario | None]] = []
    for g in GROUPS:
        if g.key in groups:
            rows.append((SHORT[g.key], None))
            rows += [(variant(s), s) for s in ordered(g.scenarios) if runs.get(s.key)]
    return rows


def empty_note(runs: list[dict], metric: str) -> str:
    """Why a row has no point: said on the figure instead of leaving the row blank."""
    if metric == "full_recovery_s":
        stuck = sum(bool(r.get("replica_stuck")) for r in runs)
        if stuck:
            return f"T2 yok: geride kalan kopya ({stuck}/{len(runs)} koşu)"
    if metric == "primary_switched_s":
        return "birincil değişmedi"
    return "değer yok"


def strip_panel(ax, rows, runs, metric: str, scale: str, xlabel: str, lin: float = 1.0) -> None:
    from matplotlib.ticker import FuncFormatter
    n = len(rows)
    for i, (label, s) in enumerate(rows):
        y = n - 1 - i
        if s is None:
            if i:
                ax.axhline(y + 0.5, color=GRID, lw=0.8, zorder=0)
            continue
        vs = [v for v in values(runs[s.key], metric) if v is not None]
        if not vs:
            ax.text(0.02, y, empty_note(runs[s.key], metric), transform=ax.get_yaxis_transform(),
                    va="center", ha="left", fontsize=8.5, fontstyle="italic", color=TEXT2)
            continue
        # Deterministic vertical spread so that ten runs with equal values stay visible.
        offs = [(-0.24 + 0.48 * k / max(len(vs) - 1, 1)) for k in range(len(vs))]
        ax.scatter(vs, [y + o for o in offs], s=16, marker=MARKER[s.target], color=COLOR[s.target],
                   edgecolors="white", linewidths=0.5, zorder=3)
        d = describe(vs)
        ax.plot([d["median"]] * 2, [y - 0.36, y + 0.36], color=TEXT, lw=1.4, zorder=4)
    if scale == "log":
        ax.set_xscale("log")
    elif scale == "symlog":
        ax.set_xscale("symlog", linthresh=lin)
        ax.set_xlim(left=0)
    ax.xaxis.set_major_formatter(FuncFormatter(_comma))
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlabel(xlabel)
    ax.tick_params(axis="y", length=0)


def set_row_labels(ax, rows) -> None:
    n = len(rows)
    ax.set_yticks([n - 1 - i for i in range(n)])
    ax.set_yticklabels([lbl for lbl, _ in rows])
    for tick, (_, s) in zip(ax.get_yticklabels(), rows):
        if s is None:
            tick.set_fontweight("bold")


def legend(fig, axes, targets=TARGET_ORDER) -> None:
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], ls="", marker=MARKER[t], color=COLOR[t], markeredgecolor="white", markersize=7,
                      label=TARGET_NAME[t]) for t in targets]
    handles.append(Line2D([], [], color=TEXT, lw=1.4, label="Ortanca"))
    # Just above the plots, centred over all panels.
    left, right = axes[0].get_position().x0, axes[-1].get_position().x1
    top = axes[0].get_position().y1
    fig.legend(handles=handles, loc="lower center", ncol=len(handles), frameon=False,
               bbox_to_anchor=((left + right) / 2, top), borderaxespad=0.2)


def save(fig, out: Path, name: str) -> None:
    fig.savefig(out / f"{name}.png", dpi=300, bbox_inches="tight", facecolor="white")
    fig.savefig(out / f"{name}.svg", bbox_inches="tight", facecolor="white")


def fig_user(runs, out: Path) -> None:
    """User's view of every fault and upgrade scenario: outage, longest wait, lost writes."""
    plt = _plt()
    rows = strip_rows(FAULT_GROUPS + UPGRADE_GROUPS, runs)
    fig, axes = plt.subplots(1, 3, sharey=True, figsize=(9.5, 0.2 * len(rows) + 1.2),
                             gridspec_kw={"wspace": 0.08})
    strip_panel(axes[0], rows, runs, "max_commit_gap_s", "log", "Yazamadığı süre (s, log)")
    strip_panel(axes[1], rows, runs, "longest_attempt_s", "log", "En uzun bekleme (s, log)")
    strip_panel(axes[2], rows, runs, "rpo_lost_count", "symlog", "Kaybolan onaylı yazma (symlog)")
    set_row_labels(axes[0], rows)
    legend(fig, axes)
    save(fig, out, "sekil-5-1-kullanici-acisindan")
    plt.close(fig)


def fig_system(runs, out: Path) -> None:
    """System's view: when a new primary took over and when the cluster was whole again (T2)."""
    plt = _plt()
    rows = strip_rows(FAULT_GROUPS + UPGRADE_GROUPS, runs)
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 0.2 * len(rows) + 1.2),
                             gridspec_kw={"wspace": 0.08})
    strip_panel(axes[0], rows, runs, "primary_switched_s", "log", "Yeni birincil devrede (s, log)")
    strip_panel(axes[1], rows, runs, "full_recovery_s", "log", "Tam toparlanma, T2 (s, log)")
    set_row_labels(axes[0], rows)
    legend(fig, axes)
    save(fig, out, "sekil-5-2-sistem-acisindan")
    plt.close(fig)


def fig_disaster(runs, out: Path) -> None:
    """Disaster: how much was lost and how long the way back took, per run."""
    plt = _plt()
    # Not PITR: there the writes after the target are discarded on purpose, they are no loss.
    rows = strip_rows(DISASTER_GROUPS, runs)
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(8, 0.22 * len(rows) + 1.2),
                             gridspec_kw={"wspace": 0.08})
    strip_panel(axes[0], rows, runs, "rpo_lost_count", "symlog", "Kaybolan onaylı yazma (symlog)")
    strip_panel(axes[1], rows, runs, "rto_write_s", "linear", "Felaketten ilk başarılı yazmaya (s)")
    axes[1].set_xlim(left=0)
    set_row_labels(axes[0], rows)
    legend(fig, axes)
    save(fig, out, "sekil-5-3-felaket")
    plt.close(fig)


# --- appendix B: every reported metric with mean, sd and 95% CI ------------------------------------

# Group and metric names as the thesis text uses them (terimler.md), not the shorter panel names.
APPENDIX_GROUP = {
    "pod-kill": "Pod öldürme", "pod-kill-chaos": "Pod öldürme (Chaos Mesh)",
    "pod-delete": "Pod'u düzgün kapatma", "node-freeze": "Düğüm dondurma, 600 s",
    "partition-peers": "Kısmi ağ ayrımı", "partition-async": "Tam ağ ayrımı, eşzamansız",
    "partition-sync": "Tam ağ ayrımı, eşzamanlı", "upgrade": "Küçük sürüm yükseltme",
    "backup": "Yük altında yedek", "restore-delete": "Felaket: zorla silme",
    "restore-crash": "Felaket: ani çökme", "restore-pitr": "Belirli bir ana geri yükleme",
}
APPENDIX_TARGET = {"cnpg": "CloudNativePG", "percona": "Percona", "manual": "Elle yönetim"}
# (key, label, digits)
FAULT_METRICS = [
    ("max_commit_gap_s", "En uzun yazma boşluğu (s)", 1),
    ("longest_attempt_s", "En uzun bekleme (s)", 1),
    ("rto_write_s", "RTO, yazma (s)", 1),
    ("primary_switched_s", "Yeni birincil (s)", 1),
    ("full_recovery_s", "Tam toparlanma, T2 (s)", 1),
    ("outage_detected_s", "Alarm anı (s)", 1),
    ("rpo_lost_count", "Kaybolan onaylı yazma", 0),
    ("split_brain_writes", "Çift birincil yazması", 0),
    ("ambiguous_writes", "Belirsiz yazma", 0),
    ("failed_writes", "Hatalı yazma denemesi", 0),
]
APPENDIX_METRICS = {
    "backup": [
        ("backup_duration_s", "Yedek süresi (s)", 1),
        ("latency_before_p99_ms", "p99 gecikme, önce (ms)", 1),
        ("latency_during_p99_ms", "p99 gecikme, yedek sırasında (ms)", 1),
        ("latency_during_max_ms", "En yavaş yazma, yedek sırasında (ms)", 0),
        ("max_commit_gap_s", "En uzun yazma boşluğu (s)", 1),
        ("failed_writes", "Hatalı yazma denemesi", 0),
    ],
    "restore": [
        ("rpo_lost_count", "Kaybolan onaylı yazma", 0),
        ("lost_before_crash_s", "Kaybın süresi (s)", 1),
        ("restore_duration_s", "Geri yükleme (s)", 1),
        ("rto_write_s", "RTO, yazma (s)", 1),
        ("full_recovery_s", "Tam toparlanma, T2 (s)", 1),
    ],
    "restore-pitr": [
        ("pitr_missing_before_target", "Hedeften önce olup gelmeyen", 0),
        ("pitr_present_after_target", "Hedeften sonra olup gelen", 0),
        ("restore_duration_s", "Geri yükleme (s)", 1),
        ("rto_write_s", "RTO, yazma (s)", 1),
        ("full_recovery_s", "Tam toparlanma, T2 (s)", 1),
    ],
}


def appendix_variant(s: Scenario) -> str:
    name = APPENDIX_TARGET[s.target]
    k = s.key
    for end, extra in (("-fast", "hızlı ekip"), ("-slow", "yavaş ekip"),
                       ("-upgrade-restart", "yeniden başlatma"), ("-upgrade-switchover", "önce planlı geçiş")):
        if k.endswith(end):
            return f"{name}, {extra}"
    return name


def write_appendix(runs: dict[str, list[dict]], campaign: str, out: Path) -> None:
    L = [f"<!-- Otomatik üretildi: python -m pgrel.thesis {campaign}. Elle değiştirmeyin. -->", "",
         "# Ek B. Bütün Ölçütlerin İstatistikleri", "",
         "Her senaryo 10 kez koşulmuştur. n, ölçütün hesaplanabildiği koşu sayısıdır: yeni birincil yalnız "
         "birincilin değiştiği koşularda, T2 yalnız kümenin bütünüyle toparlandığı koşularda, alarm anı "
         "yalnız alarmın çaldığı koşularda vardır. Hiçbir koşuda hesaplanamayan ölçüt satırı verilmemiştir. "
         "Güven aralığı, Student t dağılımıyla hesaplanan ortalamanın %95 güven aralığıdır (Bölüm 4.9.3). "
         "Ondalık ayırıcı virgüldür.", ""]
    head = ["Ölçüt", "Yaklaşım", "n", "Ortalama ± ss", "%95 GA", "Ortanca", "En az–en çok"]
    no = 0
    for g in GROUPS:
        if g.key == "backup":
            metrics = APPENDIX_METRICS["backup"]
        elif g.key == "restore-pitr":
            metrics = APPENDIX_METRICS["restore-pitr"]
        elif g.key.startswith("restore"):
            metrics = APPENDIX_METRICS["restore"]
        else:
            metrics = FAULT_METRICS
        rows = []
        for key, label, digits in metrics:
            for s in ordered(g.scenarios):
                d = describe(values(runs.get(s.key, []), key))
                if not d:
                    continue
                f = lambda v: num(v, digits)  # noqa: E731
                sd = f"{f(d['mean'])} ± {f(d['sd'])}" if d["sd"] is not None else f(d["mean"])
                ci = (f"{f(d['ci95_low'])}; {f(d['ci95_high'])}" if d["ci95_low"] is not None else "—")
                rng = f(d["min"]) if d["min"] == d["max"] else f"{f(d['min'])}–{f(d['max'])}"
                rows.append([label, appendix_variant(s), str(d["n"]), sd, ci, f(d["median"]), rng])
        if not rows:
            continue
        no += 1
        L += [f"**Tablo B.{no}.** {APPENDIX_GROUP[g.key]}.", ""] + md_table(head, rows) + [""]
    (out / "ek-b.md").write_text("\n".join(L), encoding="utf-8")


def main(campaign: str) -> Path:
    out = REPO_ROOT / "docs" / "thesis" / campaign
    out.mkdir(parents=True, exist_ok=True)
    runs = load(campaign)
    write_all_metrics(runs, out)
    write_tables(runs, campaign, out)
    write_appendix(runs, campaign, out)
    fig_user(runs, out)
    fig_system(runs, out)
    fig_disaster(runs, out)
    return out


if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else "campaign-02"))
