"""Rule-based preliminary interpretation (Turkish for SUMMARY.md, Turkish or English for the UI).

Rules rely only on behaviour documented by the operator (with a source link) and on
the measured numbers. When no rule matches, no explanation is invented.
"""
import statistics

from .i18n import num, pick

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


def _setting(settings: dict, key: str, default):
    """Value from the live cluster settings; 0 is a real value, only None means unknown."""
    value = settings.get(key)
    return default if value is None else value


def _median(runs, name):
    values = [r[name] for r in runs if r.get(name) is not None]
    return statistics.median(values) if values else None


def interpret(runs: list[dict], meta: dict, lang: str = "tr") -> list[dict]:
    if not runs:
        return []
    L = lang

    def _s(value: float) -> str:
        return num(value, L)

    def run_word() -> str:
        return pick(L, "koşu", "run")

    cfg = meta.get("config", {})
    settings = meta.get("settings", {}) or {}
    fault = cfg.get("fault") or runs[0].get("fault")
    target = cfg.get("target") or runs[0].get("target") or "cnpg"
    notes: list[dict] = []

    if target == "percona":
        notes += _patroni_notes(runs, fault, settings, L)

    if target == "cnpg" and fault in ("primary-pod-kill", "chaos-pod-kill"):
        lease = _setting(settings, "lease_duration_s", DEFAULT_LEASE_DURATION_S)
        switched = _median(runs, "primary_switched_s")
        selected = _median(runs, "target_selected_s")
        if switched is not None and selected is not None:
            gap = switched - selected
            if abs(gap - lease) <= 5:
                notes.append({
                    "level": "info",
                    "title": pick(L, "Bekleyişin büyük kısmı primary lease.",
                                  "Most of the wait is the primary lease."),
                    "text": pick(
                        L,
                        f"Operatör yeni primary adayını medyan {_s(selected)} s'de seçti, aday "
                        f"{_s(switched)} s'de primary oldu. Aradaki ~{_s(gap)} s, CNPG'nin primary "
                        f"lease süresiyle ({lease} s) uyumlu. Eski primary çöktüğü için kirayı "
                        "bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. "
                        "Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi.",
                        f"The operator selected the new primary candidate at a median of {_s(selected)} s, and the "
                        f"candidate became primary at {_s(switched)} s. The ~{_s(gap)} s in between matches CNPG's "
                        f"primary lease duration ({lease} s). The old primary crashed and could not release the "
                        "lease; the candidate waited for the lease to expire so that two primaries cannot exist. "
                        "This wait is not slowness but a safety measure against split-brain."),
                    "source": FAILOVER_DOC,
                })

    if target == "cnpg" and fault == "primary-pod-delete-graceful":
        smart = _setting(settings, "smart_shutdown_timeout_s", DEFAULT_SMART_SHUTDOWN_TIMEOUT_S)
        first_error = _median(runs, "first_error_s")
        if first_error is not None and abs(first_error - smart) <= 10:
            notes.append({
                "level": "info",
                "title": pick(L, "Eski primary smart shutdown süresince yazmaya devam etti.",
                              "The old primary kept writing during smart shutdown."),
                "text": pick(
                    L,
                    f"İlk hata medyan {_s(first_error)} s'de geldi; bu, smartShutdownTimeout "
                    f"({smart} s) ile uyumlu. Smart shutdown yeni bağlantıları reddeder ama açık "
                    "bağlantıların çalışmasına izin verir; yazıcı tek bağlantıyı açık tuttuğu için bu "
                    "sürede kesinti görmedi. Yeni bağlantı açmak isteyen bir uygulama ise bu sürede "
                    "hata alabilir (bu deneyde ölçülmedi).",
                    f"The first error came at a median of {_s(first_error)} s, which matches smartShutdownTimeout "
                    f"({smart} s). Smart shutdown rejects new connections but lets open connections keep working; "
                    "the writer keeps a single connection open, so it saw no outage in this time. An application "
                    "that opens new connections could get errors in this time (not measured in this experiment)."),
                "source": INSTANCE_MANAGER_DOC,
            })

    if target == "cnpg" and fault == "chaos-partition-peers":
        no_switch = all(r.get("primary_switched_s") is None for r in runs)
        no_errors = all((r.get("failed_writes") or 0) == 0 for r in runs)
        if no_switch:
            notes.append({
                "level": "info",
                "title": pick(L, "Failover olmadı.", "No failover."),
                "text": pick(
                    L,
                    "Primary standby'lardan ve operatörden koparıldı ama Kubernetes API'ye ulaşabildi. "
                    "CNPG bir primary'yi ancak API'ye de, diğer sunuculara da ulaşamıyorsa 'izole' sayar; "
                    "bu yüzden primary canlı sayıldı ve kirasını tuttu, başka sunucu primary olamadı."
                    + (" Yazıcı hiç kesinti görmedi." if no_errors else "")
                    + " Bu sırada standby'lar primary'den kopuk olduğu için yeni yazmalar onlara ulaşmadı.",
                    "The primary was cut off from the standbys and the operator but could reach the Kubernetes API. "
                    "CNPG considers a primary 'isolated' only if it can reach neither the API nor the other servers; "
                    "so the primary was considered alive and kept its lease, and no other server could become primary."
                    + (" The writer saw no outage." if no_errors else "")
                    + " Meanwhile the standbys were disconnected from the primary, so new writes did not reach them."),
                "source": INSTANCE_MANAGER_DOC,
            })

    if target == "cnpg" and fault == "chaos-partition-full":
        smart = _setting(settings, "smart_shutdown_timeout_s", DEFAULT_SMART_SHUTDOWN_TIMEOUT_S)
        sb = [r for r in runs if (r.get("split_brain_writes") or 0) > 0]
        if sb:
            window = _median(sb, "split_brain_window_s")
            per_run = ", ".join(f"{run_word()} {r['run']}: {r['split_brain_writes']}" for r in sb)
            notes.append({
                "level": "warning",
                "title": pick(L, "Split-brain: iki primary aynı anda yazma kabul etti.",
                              "Split-brain: two primaries accepted writes at the same time."),
                "text": pick(
                    L,
                    "Yeni primary devreye girdikten sonra eski primary açık bağlantıdan yazma kabul etmeye devam etti "
                    f"(medyan ~{_s(window)} s); bu yazmalar 'kaydedildi' denmesine rağmen kayboldu: {per_run}. "
                    "Dokümana göre izole primary smart shutdown ile yeniden başlatılır; açık oturumlar "
                    f"smartShutdownTimeout ({smart} s) dolana kadar yazmaya devam edebilir. Doküman bunun yazma "
                    "penceresini daralttığını ama kapatmadığını söyler ve pencere önemliyse smartShutdownTimeout: 0 önerir.",
                    "After the new primary took over, the old primary kept accepting writes on the open connection "
                    f"(median ~{_s(window)} s); these writes were lost although they had been acknowledged: {per_run}. "
                    "According to the documentation an isolated primary is restarted with smart shutdown; open sessions "
                    f"can keep writing until smartShutdownTimeout ({smart} s) expires. The documentation says this "
                    "narrows the write window but does not close it, and suggests smartShutdownTimeout: 0 if the window matters."),
                "source": FAILOVER_DOC,
            })
        if not sb and smart == 0:
            windows = ", ".join(f"{run_word()} {r['run']}: {_s(r['outage_window_s'])} s"
                                for r in runs if r.get("outage_window_s") is not None)
            notes.append({
                "level": "info",
                "title": pick(L, "Çift primary yazması olmadı (smartShutdownTimeout: 0).",
                              "No split-brain writes (smartShutdownTimeout: 0)."),
                "text": pick(
                    L,
                    "İzole primary smart shutdown beklemeden fast shutdown ile kapatıldı: açık bağlantılar hemen kesildi, "
                    "yeni primary devredeyken eski primary yazma kabul etmedi. Bedeli: yazıcı, yeni primary devreye "
                    f"girene kadar hata aldı (kesinti penceresi {windows}).",
                    "The isolated primary was stopped with fast shutdown without waiting for smart shutdown: open "
                    "connections were cut at once, and the old primary accepted no writes while the new primary was in "
                    f"service. The cost: the writer got errors until the new primary took over (outage window {windows})."),
                "source": INSTANCE_MANAGER_DOC,
            })
        before = [r for r in runs if (r.get("lost_before_switch") or 0) > 0]
        if before:
            per_run = ", ".join(f"{run_word()} {r['run']}: {r['lost_before_switch']}" for r in before)
            notes.append({
                "level": "warning",
                "title": pick(L, "Ayrım başlar başlamaz yazılanlar da kayboldu.",
                              "Writes made right after the partition started were lost too."),
                "text": pick(
                    L,
                    "Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin "
                    f"onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: {per_run}. PostgreSQL dokümanına göre "
                    "replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler standby'a ulaşmadan primary "
                    "kaybedilirse veri kaybolur.",
                    "With the partition the standbys were disconnected from the primary; writes acknowledged by the old "
                    f"primary before the new primary took over never reached the standbys and were lost: {per_run}. "
                    "According to the PostgreSQL documentation replication is asynchronous by default; if the primary "
                    "is lost before committed transactions reach a standby, data is lost."),
                "source": REPLICATION_DOC,
            })
        blind = [r for r in sb if r.get("metrics_max_primaries") == 1]
        if blind:
            notes.append({
                "level": "info",
                "title": pick(L, "İzleme split-brain'i göstermedi.", "Monitoring did not show the split-brain."),
                "text": pick(
                    L,
                    "Prometheus'a göre aynı anda en çok 1 primary vardı, ama yazıcı ölçümü iki primary'nin aynı anda "
                    "yazma kabul ettiğini gösteriyor. Örnek 4'te nedeni görüldü: eski primary smart shutdown sırasında yeni "
                    "bağlantıları reddettiği için metrik toplayıcısı onu ölçemedi (cnpg_collector_up = 0). "
                    "RPO'yu yalnız uygulama tarafı ölçüm yakaladı.",
                    "According to Prometheus there was at most 1 primary at a time, but the writer's measurement shows "
                    "two primaries accepting writes at the same time. Example 4 showed why: during smart shutdown the old "
                    "primary rejected new connections, so the metrics collector could not reach it (cnpg_collector_up = 0). "
                    "Only the application-side measurement caught the RPO."),
            })

    hung = [r for r in runs if (r.get("longest_attempt_s") or 0) >= 10]
    if hung:
        longest = ", ".join(f"{run_word()} {r['run']}: {_s(r['longest_attempt_s'])} s" for r in hung)
        gaps = ", ".join(f"{run_word()} {r['run']}: {_s(r['max_commit_gap_s'])} s"
                         for r in hung if r.get("max_commit_gap_s") is not None)
        notes.append({
            "level": "warning",
            "title": pick(L, "Yazmalar askıda kaldı.", "Writes hung."),
            "text": pick(
                L,
                f"Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: {longest}). "
                "Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan "
                f"kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı ({gaps}). "
                "Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.",
                f"Some write requests waited a long time returning neither an error nor success (longest: {longest}). "
                "The application sees no error meanwhile, it only waits; so the real outage should be read from the "
                f"'longest commit gap' ({gaps}), not from the error-based outage window. "
                "This shows why applications should use query timeouts."),
        })

    if fault in ("chaos-partition-full", "node-freeze") and settings.get("synchronous") \
            and all((r.get("rpo_lost_count") or 0) == 0 for r in runs):
        mode = "CNPG dataDurability: required" if target == "cnpg" else "Patroni synchronous_mode_strict"
        gaps = ", ".join(f"{run_word()} {r['run']}: {_s(r['max_commit_gap_s'])} s"
                         for r in runs if r.get("max_commit_gap_s") is not None)
        notes.append({
            "level": "info",
            "title": pick(L, "Senkron replikasyon veriyi korudu.", "Synchronous replication protected the data."),
            "text": pick(
                L,
                f"Commit, en az bir standby'a ulaşmadan onaylanmadı ({mode}). Standby'lara ulaşılamadığı için eski "
                "primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar "
                f"bekledi ya da hata aldı (en uzun commit boşluğu {gaps}).",
                f"No commit was acknowledged before reaching at least one standby ({mode}). The standbys could not be "
                "reached, so the old primary acknowledged no writes; no acknowledged write was lost (RPO = 0). The "
                f"cost: writes waited or failed (longest commit gap {gaps})."),
            "source": CNPG_REPLICATION_DOC if target == "cnpg" else PATRONI_REPLICATION_DOC,
        })

    if target == "manual" and any(r.get("runbook_action") for r in runs):
        def which(action):
            return [r for r in runs if r.get("runbook_action") == action]

        def names(rs):
            return pick(L, "Koşu ", "Run ") + ", ".join(str(r["run"]) for r in rs)
        if which("no-alarm"):
            rs = which("no-alarm")
            notes.append({
                "level": "info", "title": pick(L, "Alarm hiç çalmadı.", "The alarm never went off."),
                "text": pick(
                    L,
                    f"{names(rs)}: yazmalar, fark etme süresi ({_s(rs[0]['detection_s'])} s) dolacak kadar "
                    "kesintisiz başarısız olmadı. Kimse müdahale etmedi.",
                    f"{names(rs)}: writes did not fail without a break for the whole detection time "
                    f"({_s(rs[0]['detection_s'])} s). Nobody intervened."),
            })
        if which("recovered-before-action"):
            notes.append({
                "level": "info", "title": pick(L, "Alarm çaldı, müdahale gerekmedi.",
                                               "The alarm went off, no intervention was needed."),
                "text": pick(
                    L,
                    f"{names(which('recovered-before-action'))}: nöbetçi işe başladığında yazmalar yeniden "
                    "çalışıyordu; kimse promote edilmedi.",
                    f"{names(which('recovered-before-action'))}: when the on-call person started, writes were "
                    "working again; nobody was promoted."),
            })
        done = [r for r in which("failover") if r.get("runbook_script_s") is not None]
        if done:
            notes.append({
                "level": "info", "title": pick(L, "Failover'ı nöbetçi (runbook) yaptı.",
                                               "The on-call person (runbook) did the failover."),
                "text": "; ".join(
                    pick(L,
                         f"koşu {r['run']}: alarm {_s(r['outage_detected_s'])} s'de, müdahaleye başlama "
                         f"{_s(r['reaction_s'])} s, betik {_s(r['runbook_script_s'])} s (promote bitene kadar)",
                         f"run {r['run']}: alarm at {_s(r['outage_detected_s'])} s, reaction "
                         f"{_s(r['reaction_s'])} s, script {_s(r['runbook_script_s'])} s (until promote finished)")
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
            "title": (pick(L, "PITR doğru.", "PITR is correct.") if ok
                      else pick(L, "PITR hatalı.", "PITR is wrong.")),
            "text": pick(
                L,
                f"Hedef andan önce onaylanıp geri gelmeyen yazma: {missing}. Hedeften sonra başlayıp "
                f"geri gelen yazma: {extra}. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; "
                "geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz.",
                f"Writes acknowledged before the target time that did not come back: {missing}. Writes started "
                f"after the target that came back: {extra}. The 'RPO lost' count in the table is the writes after "
                "the target; the restore leaves them out on purpose, so they are not data loss."),
        })
    elif lost:
        notes.append({
            "level": "warning",
            "title": pick(L, "Veri kaybı var.", "Data was lost."),
            "text": pick(L, "Onaylanmış yazmalar kayboldu: ", "Acknowledged writes were lost: ") + ", ".join(
                pick(L, f"koşu {r['run']}: {r['rpo_lost_count']} kayıt", f"run {r['run']}: {r['rpo_lost_count']} rows")
                for r in lost) + ".",
        })
    else:
        notes.append({
            "level": "info",
            "title": pick(L, "Veri kaybı yok.", "No data loss."),
            "text": pick(
                L,
                f"{len(runs)} koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). "
                "Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.",
                f"No acknowledged write was lost in any of the {len(runs)} runs (RPO = 0). "
                "The load is light, so this does not mean there would be no loss under heavy load."),
        })

    ambiguous = [r for r in runs if (r.get("ambiguous_writes") or 0) > 0]
    if ambiguous:
        per_run = ", ".join(f"{run_word()} {r['run']}: {r['ambiguous_writes']}" for r in ambiguous)
        notes.append({
            "level": "info",
            "title": pick(L, "Belirsiz yazma var.", "There are ambiguous writes."),
            "text": pick(
                L,
                "Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında "
                f"koptu): {per_run}. Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir.",
                "Some writes returned an error to the client but were found in the table (the connection broke "
                f"during commit): {per_run}. This is not loss; it shows the risk of the application writing a "
                "duplicate row when it retries."),
        })

    stuck = [r for r in runs if r.get("replica_stuck")]
    if stuck:
        per_run = "; ".join(f"{run_word()} {r['run']}: {', '.join(r['stuck_replicas'])}" for r in stuck)
        notes.append({
            "level": "warning",
            "title": pick(L, "Bir kopya geride kaldı.", "A replica was left behind."),
            "text": pick(
                L,
                f"Küme sağlıklı göründü ama şu kopyalar primary'yi izlemedi: {per_run}. Bu koşularda tam toparlanma "
                "süresi yok. Kopyaların günlükleri koşunun after/ klasöründe; sonraki koşudan önce küme yeniden kuruldu.",
                f"The cluster looked healthy, but these replicas did not follow the primary: {per_run}. These runs "
                "have no full recovery time. The replicas' logs are in the run's after/ folder; the cluster was "
                "rebuilt before the next run."),
        })

    windows = [(r["run"], r["outage_window_s"]) for r in runs if r.get("outage_window_s") is not None]
    if len(windows) >= 3:
        med = statistics.median(v for _, v in windows)
        outliers = [(n, v) for n, v in windows if v > 2 * med and v - med > 2]
        if outliers:
            listed = ", ".join(f"{run_word()} {n} ({_s(v)} s)" for n, v in outliers)
            notes.append({
                "level": "warning",
                "title": pick(L, "Aykırı koşu.", "Outlier run."),
                "text": pick(
                    L,
                    f"Kesinti penceresi medyanın ({_s(med)} s) iki katını aştı: {listed}. Nedeni otomatik "
                    "bilinmiyor; o koşunun olay çizelgesine ve operatör günlüğüne bakılmalı.",
                    f"The outage window exceeded twice the median ({_s(med)} s): {listed}. The cause is not known "
                    "automatically; check that run's event timeline and operator log."),
            })

    interval = cfg.get("interval_s")
    if interval:
        notes.append({
            "level": "info",
            "title": pick(L, "Ölçüm çözünürlüğü.", "Measurement resolution."),
            "text": pick(
                L,
                f"Yazıcı {interval * 1000:.0f} ms'de bir yazıyor. Örnek 1'de kesinti sırasında her "
                "bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla "
                "~1 s geç yakalanabilir.",
                f"The writer writes every {interval * 1000:.0f} ms. Example 1 showed that during an outage each "
                "connection attempt takes ~1 s; so the end of an outage can be caught up to ~1 s late."),
        })
    return notes


def _patroni_notes(runs: list[dict], fault: str, settings: dict, L: str = "tr") -> list[dict]:
    """Rules for Patroni-based targets (Percona). Facts: Patroni v4.1.5 docs and source."""
    def _s(value: float) -> str:
        return num(value, L)

    notes: list[dict] = []
    ttl = _setting(settings, "lease_duration_s", 30)
    switched = _median(runs, "primary_switched_s")
    if fault in ("primary-pod-kill", "chaos-pod-kill", "primary-pod-delete-graceful") and switched is not None and switched < ttl / 2:
        notes.append({
            "level": "info",
            "title": pick(L, "Patroni lider anahtarını kapanırken bıraktı.",
                          "Patroni released the leader key while shutting down."),
            "text": pick(
                L,
                f"Yeni primary medyan {_s(switched)} s'de devreye girdi; lider anahtarının süresi (ttl {ttl} s) "
                "beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların "
                "son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. "
                "Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı.",
                f"The new primary took over at a median of {_s(switched)} s; the leader key's ttl ({ttl} s) was not "
                "waited for. When the pod is deleted Patroni gets a shutdown signal; according to the source code, if the "
                "leader knows the standbys have received the last checkpoint, it deletes the leader key and lets the "
                "standbys race at once. So deleting a pod is not a real crash for Patroni; use a node fault or a network "
                "partition for a crash."),
            "source": PATRONI_HA_SOURCE,
        })
    if fault in ("node-freeze", "chaos-partition-full") and switched is not None and abs(switched - ttl) <= 8:
        notes.append({
            "level": "info",
            "title": pick(L, "Devir, lider anahtarının süresiyle uyumlu.",
                          "The takeover matches the leader key's ttl."),
            "text": pick(
                L,
                f"Yeni primary medyan {_s(switched)} s'de devreye girdi; Patroni'nin ttl'si {ttl} s. Doküman ttl'yi "
                "'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince "
                "standby'lar bu süre dolduktan sonra yarışa girer.",
                f"The new primary took over at a median of {_s(switched)} s; Patroni's ttl is {ttl} s. The "
                "documentation defines ttl as the time before automatic failover starts: when the old leader cannot "
                "renew the key, the standbys join the race after this time has passed."),
            "source": PATRONI_CONFIG_DOC,
        })
    if fault == "chaos-partition-full":
        stop = _median(runs, "first_error_s")
        if stop is not None and all((r.get("split_brain_writes") or 0) == 0 for r in runs):
            notes.append({
                "level": "info",
                "title": pick(L, "Eski primary kendini erken indirdi; çift primary yazması yok.",
                              "The old primary demoted itself early; no split-brain writes."),
                "text": pick(
                    L,
                    f"Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan {_s(stop)} s'de yazma kabul etmeyi "
                    "bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan "
                    "kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir.",
                    f"Unable to reach the Kubernetes API (Patroni's DCS), the old primary stopped accepting writes at a "
                    f"median of {_s(stop)} s; when the new primary took over, the old primary was no longer writing. The "
                    "documentation says DCS problems shorter than retry_timeout do not demote the leader (default 10 s); "
                    "a longer disconnection does."),
                "source": PATRONI_CONFIG_DOC,
            })
    return notes
