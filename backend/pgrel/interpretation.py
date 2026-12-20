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
# PostgreSQL 18 docs, 26.2.8: "streaming replication is asynchronous by default" (checked 2026-12-07)
REPLICATION_DOC = "https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION"
CNPG_REPLICATION_DOC = ("https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/"
                        "replication.md#required-data-durability")
PATRONI_HA_SOURCE = "https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py"
PATRONI_REPLICATION_DOC = "https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst"
PATRONI_CONFIG_DOC = "https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst"
DEFAULT_LEASE_DURATION_S = 15
DEFAULT_SMART_SHUTDOWN_TIMEOUT_S = 180


def _s(value: float) -> str:
    """Turkish decimal comma: 2.9 -> '2,9'."""
    return f"{value:.1f}".replace(".", ",")


def _setting(settings: dict, key: str, default):
    """Value from the live cluster settings; 0 is a real value, only None means unknown."""
    value = settings.get(key)
    return default if value is None else value


def _median(runs, name):
    values = [r[name] for r in runs if r.get(name) is not None]
    return statistics.median(values) if values else None


def interpret(runs: list[dict], meta: dict) -> list[dict]:
    if not runs:
        return []
    cfg = meta.get("config", {})
    settings = meta.get("settings", {}) or {}
    fault = cfg.get("fault") or runs[0].get("fault")
    target = cfg.get("target") or runs[0].get("target") or "cnpg"
    notes: list[dict] = []

    if target == "percona":
        notes += _patroni_notes(runs, fault, settings)

    if target == "cnpg" and fault in ("primary-pod-kill", "chaos-pod-kill"):
        lease = _setting(settings, "lease_duration_s", DEFAULT_LEASE_DURATION_S)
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

    if target == "cnpg" and fault == "primary-pod-delete-graceful":
        smart = _setting(settings, "smart_shutdown_timeout_s", DEFAULT_SMART_SHUTDOWN_TIMEOUT_S)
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

    if target == "cnpg" and fault == "chaos-partition-peers":
        no_switch = all(r.get("primary_switched_s") is None for r in runs)
        no_errors = all((r.get("failed_writes") or 0) == 0 for r in runs)
        if no_switch:
            notes.append({
                "level": "info",
                "title": "Failover olmadı.",
                "text": ("Primary standby'lardan ve operatörden koparıldı ama Kubernetes API'ye ulaşabildi. "
                         "CNPG bir primary'yi ancak API'ye de, diğer sunuculara da ulaşamıyorsa 'izole' sayar; "
                         "bu yüzden primary canlı sayıldı ve kirasını tuttu, başka sunucu primary olamadı."
                         + (" Yazıcı hiç kesinti görmedi." if no_errors else "")
                         + " Bu sırada standby'lar primary'den kopuk olduğu için yeni yazmalar onlara ulaşmadı."),
                "source": INSTANCE_MANAGER_DOC,
            })

    if target == "cnpg" and fault == "chaos-partition-full":
        smart = _setting(settings, "smart_shutdown_timeout_s", DEFAULT_SMART_SHUTDOWN_TIMEOUT_S)
        sb = [r for r in runs if (r.get("split_brain_writes") or 0) > 0]
        if sb:
            window = _median(sb, "split_brain_window_s")
            notes.append({
                "level": "warning",
                "title": "Split-brain: iki primary aynı anda yazma kabul etti.",
                "text": ("Yeni primary devreye girdikten sonra eski primary açık bağlantıdan yazma kabul etmeye devam etti "
                         f"(medyan ~{_s(window)} s); bu yazmalar 'kaydedildi' denmesine rağmen kayboldu: "
                         + ", ".join(f"koşu {r['run']}: {r['split_brain_writes']}" for r in sb) + ". "
                         "Dokümana göre izole primary smart shutdown ile yeniden başlatılır; açık oturumlar "
                         f"smartShutdownTimeout ({smart} s) dolana kadar yazmaya devam edebilir. Doküman bunun yazma "
                         "penceresini daralttığını ama kapatmadığını söyler ve pencere önemliyse smartShutdownTimeout: 0 önerir."),
                "source": FAILOVER_DOC,
            })
        if not sb and smart == 0:
            notes.append({
                "level": "info",
                "title": "Çift primary yazması olmadı (smartShutdownTimeout: 0).",
                "text": ("İzole primary smart shutdown beklemeden fast shutdown ile kapatıldı: açık bağlantılar hemen kesildi, "
                         "yeni primary devredeyken eski primary yazma kabul etmedi. Bedeli: yazıcı, yeni primary devreye "
                         "girene kadar hata aldı (kesinti penceresi "
                         + ", ".join(f"koşu {r['run']}: {_s(r['outage_window_s'])} s" for r in runs if r.get("outage_window_s") is not None)
                         + ")."),
                "source": INSTANCE_MANAGER_DOC,
            })
        before = [r for r in runs if (r.get("lost_before_switch") or 0) > 0]
        if before:
            notes.append({
                "level": "warning",
                "title": "Ayrım başlar başlamaz yazılanlar da kayboldu.",
                "text": ("Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin "
                         "onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: "
                         + ", ".join(f"koşu {r['run']}: {r['lost_before_switch']}" for r in before)
                         + ". PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler "
                         "standby'a ulaşmadan primary kaybedilirse veri kaybolur."),
                "source": REPLICATION_DOC,
            })
        blind = [r for r in sb if r.get("metrics_max_primaries") == 1]
        if blind:
            notes.append({
                "level": "info",
                "title": "İzleme split-brain'i göstermedi.",
                "text": ("Prometheus'a göre aynı anda en çok 1 primary vardı, ama yazıcı ölçümü iki primary'nin aynı anda "
                         "yazma kabul ettiğini gösteriyor. Örnek 4'te nedeni görüldü: eski primary smart shutdown sırasında yeni "
                         "bağlantıları reddettiği için metrik toplayıcısı onu ölçemedi (cnpg_collector_up = 0). "
                         "RPO'yu yalnız uygulama tarafı ölçüm yakaladı."),
            })

    hung = [r for r in runs if (r.get("longest_attempt_s") or 0) >= 10]
    if hung:
        notes.append({
            "level": "warning",
            "title": "Yazmalar askıda kaldı.",
            "text": ("Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: "
                     + ", ".join(f"koşu {r['run']}: {_s(r['longest_attempt_s'])} s" for r in hung)
                     + "). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan "
                     "kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı ("
                     + ", ".join(f"koşu {r['run']}: {_s(r['max_commit_gap_s'])} s" for r in hung if r.get("max_commit_gap_s") is not None)
                     + "). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir."),
        })

    if fault in ("chaos-partition-full", "node-freeze") and settings.get("synchronous")             and all((r.get("rpo_lost_count") or 0) == 0 for r in runs):
        notes.append({
            "level": "info",
            "title": "Senkron replikasyon veriyi korudu.",
            "text": ("Commit, en az bir standby'a ulaşmadan onaylanmadı ("
                     + ("CNPG dataDurability: required" if target == "cnpg" else "Patroni synchronous_mode_strict")
                     + "). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan "
                     "yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu "
                     + ", ".join(f"koşu {r['run']}: {_s(r['max_commit_gap_s'])} s" for r in runs if r.get("max_commit_gap_s") is not None)
                     + ")."),
            "source": CNPG_REPLICATION_DOC if target == "cnpg" else PATRONI_REPLICATION_DOC,
        })

    if target == "manual" and any(r.get("runbook_action") for r in runs):
        def which(action):
            return [r for r in runs if r.get("runbook_action") == action]

        def names(rs):
            return "Koşu " + ", ".join(str(r["run"]) for r in rs)
        if which("no-alarm"):
            rs = which("no-alarm")
            notes.append({
                "level": "info", "title": "Alarm hiç çalmadı.",
                "text": (f"{names(rs)}: yazmalar, fark etme süresi ({_s(rs[0]['detection_s'])} s) dolacak kadar "
                         "kesintisiz başarısız olmadı. Kimse müdahale etmedi."),
            })
        if which("recovered-before-action"):
            notes.append({
                "level": "info", "title": "Alarm çaldı, müdahale gerekmedi.",
                "text": (f"{names(which('recovered-before-action'))}: nöbetçi işe başladığında yazmalar yeniden "
                         "çalışıyordu; kimse promote edilmedi."),
            })
        done = [r for r in which("failover") if r.get("runbook_script_s") is not None]
        if done:
            notes.append({
                "level": "info", "title": "Failover'ı nöbetçi (runbook) yaptı.",
                "text": "; ".join(
                    f"koşu {r['run']}: alarm {_s(r['outage_detected_s'])} s'de, müdahaleye başlama "
                    f"{_s(r['reaction_s'])} s, betik {_s(r['runbook_script_s'])} s (promote bitene kadar)"
                    for r in done) + ".",
            })

    lost = [r for r in runs if (r.get("rpo_lost_count") or 0) > 0]
    if fault == "restore-pitr":
        # Writes after the target time are discarded on purpose; only these two counts are errors.
        missing = sum(r.get("pitr_missing_before_target") or 0 for r in runs)
        extra = sum(r.get("pitr_present_after_target") or 0 for r in runs)
        ok = missing == 0 and extra == 0
        notes.append({
            "level": "info" if ok else "warning",
            "title": "PITR doğru." if ok else "PITR hatalı.",
            "text": (f"Hedef andan önce onaylanıp geri gelmeyen yazma: {missing}. Hedeften sonra başlayıp "
                     f"geri gelen yazma: {extra}. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; "
                     "geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz."),
        })
    elif lost:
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

    stuck = [r for r in runs if r.get("replica_stuck")]
    if stuck:
        notes.append({
            "level": "warning",
            "title": "Bir kopya geride kaldı.",
            "text": ("Küme sağlıklı göründü ama şu kopyalar primary'yi izlemedi: "
                     + "; ".join(f"koşu {r['run']}: {', '.join(r['stuck_replicas'])}" for r in stuck)
                     + ". Bu koşularda tam toparlanma süresi yok. Kopyaların günlükleri koşunun after/ klasöründe; "
                     "sonraki koşudan önce küme yeniden kuruldu."),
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


def _patroni_notes(runs: list[dict], fault: str, settings: dict) -> list[dict]:
    """Rules for Patroni-based targets (Percona). Facts: Patroni v4.1.5 docs and source."""
    notes: list[dict] = []
    ttl = _setting(settings, "lease_duration_s", 30)
    switched = _median(runs, "primary_switched_s")
    if fault in ("primary-pod-kill", "chaos-pod-kill", "primary-pod-delete-graceful") and switched is not None and switched < ttl / 2:
        notes.append({
            "level": "info",
            "title": "Patroni lider anahtarını kapanırken bıraktı.",
            "text": (f"Yeni primary medyan {_s(switched)} s'de devreye girdi; lider anahtarının süresi (ttl {ttl} s) "
                     "beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların "
                     "son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. "
                     "Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı."),
            "source": PATRONI_HA_SOURCE,
        })
    if fault in ("node-freeze", "chaos-partition-full") and switched is not None and abs(switched - ttl) <= 8:
        notes.append({
            "level": "info",
            "title": "Devir, lider anahtarının süresiyle uyumlu.",
            "text": (f"Yeni primary medyan {_s(switched)} s'de devreye girdi; Patroni'nin ttl'si {ttl} s. Doküman ttl'yi "
                     "'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince "
                     "standby'lar bu süre dolduktan sonra yarışa girer."),
            "source": PATRONI_CONFIG_DOC,
        })
    if fault == "chaos-partition-full":
        stop = _median(runs, "first_error_s")
        if stop is not None and all((r.get("split_brain_writes") or 0) == 0 for r in runs):
            notes.append({
                "level": "info",
                "title": "Eski primary kendini erken indirdi; çift primary yazması yok.",
                "text": (f"Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan {_s(stop)} s'de yazma kabul etmeyi "
                         "bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan "
                         "kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir."),
                "source": PATRONI_CONFIG_DOC,
            })
    return notes
