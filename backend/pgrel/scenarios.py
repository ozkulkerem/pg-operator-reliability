"""The scenarios of the main campaign, with the texts that explain them.

One source for three readers: the campaign runner (pgrel.campaign), the report (pgrel.report) and
the overview page of the panel (GET /api/campaign). Texts are Turkish because they are shown.

Grouped by scenario, not by target: the targets of one comparison run close in time, so slow drifts
of the machine do not end up as a difference between targets.
"""
from dataclasses import dataclass, field

CAMPAIGN = "campaign-02"
REPETITIONS = 10

TO2 = {"client_timeout_s": 2}
FREEZE = {"fault_duration_s": 600, **TO2}
PARTITION = {"fault_duration_s": 90, **TO2}
ASYNC = {**PARTITION, "sync_replicas": 0}
SYNC = {**PARTITION, "sync_replicas": 1}
FAST = {"detection_s": 30, "reaction_s": 30}    # assumed team profiles, no source
SLOW = {"detection_s": 60, "reaction_s": 240}
DATA = {"dataset_mb": 50, "warmup_s": 60}
# Same seed: run N has the same warm-up on every target. 300-600 s covers one whole CNPG archiving
# cycle (archive_timeout 300 s) and five of the 60 s ones.
DISASTER = {"dataset_mb": 50, "warmup_s": 300, "warmup_max_s": 600, "warmup_seed": 1}


@dataclass
class Scenario:
    key: str
    label: str      # column heading in the report
    target: str
    fault: str
    extra: dict
    est_min: float  # minutes per run, from the development runs (reset, warm-up, rest included)


@dataclass
class Group:
    key: str
    title: str
    what: str
    why: str
    metrics: list[str]
    scenarios: list[Scenario] = field(default_factory=list)


C, P, M = "CNPG", "Percona", "Elle"
OUTAGE = ["max_commit_gap_s", "rto_write_s", "primary_switched_s", "full_recovery_s", "replica_stuck",
          "rpo_lost_count", "ambiguous_writes"]
HUMAN = ["outage_detected_s", "runbook_action"]
BRAIN = ["split_brain_writes"]
RESTORE = ["rpo_lost_count", "lost_before_crash_s", "delete_duration_s", "restore_duration_s",
           "full_recovery_s", "rto_write_s"]

GROUPS = [
    Group("pod-kill", "Pod öldürme (sert)",
          "Primary'nin pod'u bekleme süresi tanınmadan silinir.",
          "Tek bir sunucu süreci aniden gider, makine sağlam kalır.",
          OUTAGE + HUMAN, [
              Scenario("percona-pod-kill", P, "percona", "primary-pod-kill", TO2, 0.9),
              Scenario("cnpg-pod-kill", C, "cnpg", "primary-pod-kill", TO2, 1.2),
              Scenario("manual-pod-kill", M, "manual", "primary-pod-kill", {**TO2, **FAST}, 0.8)]),
    Group("pod-kill-chaos", "Pod öldürme (Chaos Mesh ile)",
          "Aynı arıza, bu kez Chaos Mesh verir.",
          "Arızayı verme yönteminin sonucu değiştirip değiştirmediğini gösterir.",
          OUTAGE + HUMAN, [
              Scenario("manual-pod-kill-chaos", M, "manual", "chaos-pod-kill", {**TO2, **FAST}, 0.8),
              Scenario("percona-pod-kill-chaos", P, "percona", "chaos-pod-kill", TO2, 0.9),
              Scenario("cnpg-pod-kill-chaos", C, "cnpg", "chaos-pod-kill", TO2, 1.2)]),
    Group("pod-delete", "Pod'u düzgün kapatma",
          "Primary'nin pod'u normal komutla silinir; PostgreSQL'e kapanması için süre tanınır.",
          "Bakım için bir makineyi boşaltmaya benzer. Planlı bir işin ne kadar kesinti yarattığını gösterir.",
          OUTAGE + HUMAN, [
              Scenario("cnpg-pod-delete", C, "cnpg", "primary-pod-delete-graceful", TO2, 4.2),
              Scenario("percona-pod-delete", P, "percona", "primary-pod-delete-graceful", TO2, 1.0),
              Scenario("manual-pod-delete", M, "manual", "primary-pod-delete-graceful", {**TO2, **FAST}, 1.0)]),
    Group("node-freeze", "Node dondurma, 10 dakika",
          "Primary'nin çalıştığı makine 10 dakika boyunca dondurulur: hata da vermez, cevap da.",
          "Arızayı fark etmenin zor olduğu durum. Kesintinin ne kadarının karar vermeye gittiğini gösterir.",
          OUTAGE + HUMAN, [
              Scenario("manual-node-freeze-fast", "Elle, hızlı ekip", "manual", "node-freeze", {**FREEZE, **FAST}, 11.0),
              Scenario("manual-node-freeze-slow", "Elle, yavaş ekip", "manual", "node-freeze", {**FREEZE, **SLOW}, 11.0),
              Scenario("percona-node-freeze", P, "percona", "node-freeze", FREEZE, 11.0),
              Scenario("cnpg-node-freeze", C, "cnpg", "node-freeze", FREEZE, 11.0)]),
    Group("partition-peers", "Ağ ayrımı: yalnız komşular, 90 s, asenkron",
          "Primary 90 saniye boyunca kopyalardan ve operatörden koparılır; Kubernetes API'ye ulaşmaya devam eder.",
          "Kısmi bir ağ sorununda gereksiz yere failover yapılıp yapılmadığını gösterir.",
          OUTAGE + BRAIN + HUMAN, [
              Scenario("cnpg-partition-peers", C, "cnpg", "chaos-partition-peers", ASYNC, 2.3),
              Scenario("percona-partition-peers", P, "percona", "chaos-partition-peers", ASYNC, 2.3),
              Scenario("manual-partition-peers", M, "manual", "chaos-partition-peers", {**ASYNC, **FAST}, 2.2)]),
    Group("partition-async", "Tam ağ ayrımı, 90 s, asenkron",
          "Primary kopyalardan, operatörden ve Kubernetes API'den koparılır. Yazıcı ona ulaşmaya devam eder.",
          "Split-brain testi: eski primary'nin onayladığı yazmalar kaybolabilir.",
          OUTAGE + BRAIN + HUMAN, [
              Scenario("manual-partition-async", M, "manual", "chaos-partition-full", {**ASYNC, **FAST}, 2.2),
              Scenario("percona-partition-async", P, "percona", "chaos-partition-full", ASYNC, 2.3),
              Scenario("cnpg-partition-async", C, "cnpg", "chaos-partition-full", ASYNC, 4.3)]),
    Group("partition-sync", "Tam ağ ayrımı, 90 s, senkron",
          "Aynı ayrım, ama her yazma en az bir kopyanın onayını bekler.",
          "Senkron replikasyonun kaybı önleyip önlemediğini ve bunun kesinti olarak bedelini gösterir.",
          OUTAGE + BRAIN + HUMAN, [
              Scenario("cnpg-partition-sync", C, "cnpg", "chaos-partition-full", SYNC, 4.3),
              Scenario("percona-partition-sync", P, "percona", "chaos-partition-full", SYNC, 2.3),
              Scenario("manual-partition-sync-fast", "Elle, hızlı ekip", "manual", "chaos-partition-full", {**SYNC, **FAST}, 3.0),
              Scenario("manual-partition-sync-slow", "Elle, yavaş ekip", "manual", "chaos-partition-full", {**SYNC, **SLOW}, 6.0)]),
    Group("upgrade", "Küçük sürüm yükseltme (18.6 → 18.7)",
          "Üç sunucu teker teker yeni sürüme geçirilir: önce kopyalar, en son primary.",
          "Arıza değil, düzenli bakım. Yükseltme sırasında uygulamanın ne kadar durduğunu gösterir.",
          ["max_commit_gap_s", "failed_writes", "full_recovery_s", "replica_stuck", "rpo_lost_count", "ambiguous_writes"], [
              Scenario("manual-upgrade-restart", "Elle, yerinde", "manual", "minor-upgrade", {}, 1.4),
              Scenario("manual-upgrade-switchover", "Elle, geçişle", "manual", "minor-upgrade-switchover", {}, 1.3),
              Scenario("percona-upgrade-switchover", "Percona, geçişle", "percona", "minor-upgrade", {}, 3.4),
              Scenario("cnpg-upgrade-restart", "CNPG, yerinde", "cnpg", "minor-upgrade", {}, 5.6),
              Scenario("cnpg-upgrade-switchover", "CNPG, geçişle", "cnpg", "minor-upgrade-switchover", {}, 2.7)]),
    Group("backup", "Yük altında tam yedek",
          "Yazıcı çalışırken tam yedek istenir. Yedekler varsayılan checkpoint ayarıyla alınır.",
          "Yedeğin ne kadar sürdüğünü ve yazmaları yavaşlatıp yavaşlatmadığını gösterir.",
          ["backup_duration_s", "latency_before_p99_ms", "latency_during_p99_ms", "latency_during_max_ms",
           "failed_writes", "rpo_lost_count"], [
              Scenario("cnpg-backup", C, "cnpg", "backup-under-load", DATA, 7.3),
              Scenario("percona-backup", P, "percona", "backup-under-load", DATA, 8.3),
              Scenario("manual-backup", M, "manual", "backup-under-load", DATA, 5.7)]),
    Group("restore-delete", "Felaket: küme zorla silindi",
          "Bütün küme diskleriyle birlikte zorla silinir, yedek ve WAL arşivinden yeniden kurulur.",
          "Kazayla silinen bir küme gibi. Pod'lara tanınan kısa kapanma süresinde son WAL'ın arşive yetişip yetişmediğini gösterir.",
          RESTORE, [
              Scenario("manual-restore-delete", M, "manual", "restore-latest", DISASTER, 12.4),
              Scenario("percona-restore-delete", P, "percona", "restore-latest", DISASTER, 15.4),
              Scenario("cnpg-restore-delete", C, "cnpg", "restore-latest", DISASTER, 15.2)]),
    Group("restore-crash", "Felaket: ani çökme",
          "Bütün sunucular aynı anda donar, sonra küme diskleriyle silinir ve arşivden yeniden kurulur.",
          "Elektrik kesintisi gibi: kimse son WAL'ı arşivleyemez. Kaybı arşivleme aralığı belirler (CNPG 300 s, Percona 60 s, elle 60 s).",
          RESTORE, [
              Scenario("cnpg-restore-crash", C, "cnpg", "restore-latest-crash", DISASTER, 15.2),
              Scenario("percona-restore-crash", P, "percona", "restore-latest-crash", DISASTER, 15.1),
              Scenario("manual-restore-crash", M, "manual", "restore-latest-crash", DISASTER, 12.4)]),
    Group("restore-pitr", "Belirli bir ana dönme (PITR)",
          "Küme silinir ve seçilen bir ana kadar geri kurulur.",
          "Yanlışlıkla silinen bir tablo gibi insan hatalarının öncesine dönmeyi sınar.",
          ["pitr_missing_before_target", "pitr_present_after_target", "restore_duration_s", "full_recovery_s", "rto_write_s"], [
              Scenario("manual-restore-pitr", M, "manual", "restore-pitr", DATA, 6.2),
              Scenario("percona-restore-pitr", P, "percona", "restore-pitr", DATA, 9.0),
              Scenario("cnpg-restore-pitr", C, "cnpg", "restore-pitr", DATA, 9.2)]),
]

# campaign-01 (pretest, 2026-12-07) used these keys; kept so that its report can be regenerated.
PRETEST_GROUPS = [
    Group(short, title, "", "", ["max_commit_gap_s", "rto_write_s", "primary_switched_s", "full_recovery_s",
                                 "rpo_lost_count", "split_brain_writes", "ambiguous_writes"],
          [Scenario(f"cnpg-{short}", C, "cnpg", "", {}, 0), Scenario(f"percona-{short}", P, "percona", "", {}, 0)])
    for short, title in [
        ("pod-kill", "Sert pod öldürme"),
        ("node-freeze", "Node dondurma, 60 s (istemci zaman aşımı yok)"),
        ("node-freeze-to2", "Node dondurma, 60 s (istemci zaman aşımı 2 s)"),
        ("partition-async", "Tam ağ ayrımı, 90 s, asenkron replikasyon"),
        ("partition-sync", "Tam ağ ayrımı, 90 s, senkron replikasyon")]
]


def all_scenarios() -> list[Scenario]:
    return [s for g in GROUPS for s in g.scenarios]


def groups_of(campaign: str) -> list[Group]:
    return PRETEST_GROUPS if campaign == "campaign-01" else GROUPS
