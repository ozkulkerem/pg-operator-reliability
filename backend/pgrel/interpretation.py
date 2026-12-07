"""Rule-based preliminary interpretation (Turkish text for the UI and SUMMARY.md).

Rules rely only on behaviour documented by the operator (with a source link) and on
the measured numbers. When no rule matches, no explanation is invented.
"""
import statistics

FAILOVER_DOC = "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md"
INSTANCE_MANAGER_DOC = ("https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/"
                        "docs/src/instance_manager.md")
# Documented defaults (checked 2026-12-07 in the docs above); used only when the live object
# does not report a value.
DEFAULT_LEASE_DURATION_S = 15
DEFAULT_SMART_SHUTDOWN_TIMEOUT_S = 180


def _s(value: float) -> str:
    """Turkish decimal comma: 2.9 -> '2,9'."""
    return f"{value:.1f}".replace(".", ",")


def _median(runs, name):
    values = [r[name] for r in runs if r.get(name) is not None]
    return statistics.median(values) if values else None


def interpret(runs: list[dict], meta: dict) -> list[dict]:
    if not runs:
        return []
    cfg = meta.get("config", {})
    settings = meta.get("settings", {}) or {}
    fault = cfg.get("fault") or runs[0].get("fault")
    notes: list[dict] = []

    if fault == "primary-pod-kill":
        lease = settings.get("lease_duration_s") or DEFAULT_LEASE_DURATION_S
        switched = _median(runs, "primary_switched_s")
        selected = _median(runs, "target_selected_s")
        if switched is not None and selected is not None:
            gap = switched - selected
            if abs(gap - lease) <= 5:
                notes.append({
                    "level": "info",
                    "title": "Bekleyişin büyük kısmı primary lease.",
                    "text": (f"Operatör yeni primary adayını medyan {_s(selected)} s'de seçti, aday "
                             f"{_s(switched)} s'de primary oldu. Aradaki ~{_s(gap)} s, CNPG'nin primary "
                             f"lease süresiyle ({lease} s) uyumlu. Eski primary çöktüğü için kirayı "
                             "bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. "
                             "Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi."),
                    "source": FAILOVER_DOC,
                })

    if fault == "primary-pod-delete-graceful":
        smart = settings.get("smart_shutdown_timeout_s") or DEFAULT_SMART_SHUTDOWN_TIMEOUT_S
        first_error = _median(runs, "first_error_s")
        if first_error is not None and abs(first_error - smart) <= 10:
            notes.append({
                "level": "info",
                "title": "Eski primary smart shutdown süresince yazmaya devam etti.",
                "text": (f"İlk hata medyan {_s(first_error)} s'de geldi; bu, smartShutdownTimeout "
                         f"({smart} s) ile uyumlu. Smart shutdown yeni bağlantıları reddeder ama açık "
                         "bağlantıların çalışmasına izin verir; yazıcı tek bağlantıyı açık tuttuğu için bu "
                         "sürede kesinti görmedi. Yeni bağlantı açmak isteyen bir uygulama ise bu sürede "
                         "hata alabilir (bu deneyde ölçülmedi)."),
                "source": INSTANCE_MANAGER_DOC,
            })

    lost = [r for r in runs if (r.get("rpo_lost_count") or 0) > 0]
    if lost:
        notes.append({
            "level": "warning",
            "title": "Veri kaybı var.",
            "text": "Onaylanmış yazmalar kayboldu: " + ", ".join(
                f"koşu {r['run']}: {r['rpo_lost_count']} kayıt" for r in lost) + ".",
        })
    else:
        notes.append({
            "level": "info",
            "title": "Veri kaybı yok.",
            "text": (f"{len(runs)} koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). "
                     "Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez."),
        })

    ambiguous = [r for r in runs if (r.get("ambiguous_writes") or 0) > 0]
    if ambiguous:
        notes.append({
            "level": "info",
            "title": "Belirsiz yazma var.",
            "text": ("Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında "
                     "koptu): " + ", ".join(f"koşu {r['run']}: {r['ambiguous_writes']}" for r in ambiguous)
                     + ". Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir."),
        })

    windows = [(r["run"], r["outage_window_s"]) for r in runs if r.get("outage_window_s") is not None]
    if len(windows) >= 3:
        med = statistics.median(v for _, v in windows)
        outliers = [(n, v) for n, v in windows if v > 2 * med and v - med > 2]
        if outliers:
            notes.append({
                "level": "warning",
                "title": "Aykırı koşu.",
                "text": "Kesinti penceresi medyanın (" + f"{_s(med)} s" + ") iki katını aştı: " + ", ".join(
                    f"koşu {n} ({_s(v)} s)" for n, v in outliers) + ". Nedeni otomatik bilinmiyor; o koşunun "
                    "olay çizelgesine ve operatör günlüğüne bakılmalı.",
            })

    interval = cfg.get("interval_s")
    if interval:
        notes.append({
            "level": "info",
            "title": "Ölçüm çözünürlüğü.",
            "text": (f"Yazıcı {interval * 1000:.0f} ms'de bir yazıyor. Örnek 1'de kesinti sırasında her "
                     "bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla "
                     "~1 s geç yakalanabilir."),
        })
    return notes
