"""English texts for the panel.

The Turkish texts stay where they are (scenarios.py, report.py, thesis.py): the report, SUMMARY.md and
the thesis use them. The API translates them for the panel with `translate(text, lang)`: a lookup keyed by the
Turkish text, so one table covers group texts, scenario labels and metric names. A text with no entry is
returned unchanged.
"""

LANGS = ("en", "tr")


def pick(lang: str, tr_text: str, en_text: str) -> str:
    """Inline pair for texts built with numbers (interpretation, component checks)."""
    return tr_text if lang == "tr" else en_text


def num(value: float, lang: str) -> str:
    """One decimal: '2,9' in Turkish, '2.9' in English."""
    s = f"{value:.1f}"
    return s.replace(".", ",") if lang == "tr" else s


EN = {
    # ---- scenario groups (scenarios.GROUPS): title, what, why
    "Pod öldürme (sert)": "Pod kill (hard)",
    "Primary'nin pod'u bekleme süresi tanınmadan silinir.":
        "The primary's pod is deleted without a grace period.",
    "Tek bir sunucu süreci aniden gider, makine sağlam kalır.":
        "A single server process disappears suddenly; the machine stays healthy.",
    "Pod öldürme (Chaos Mesh ile)": "Pod kill (with Chaos Mesh)",
    "Aynı arıza, bu kez Chaos Mesh verir.": "The same fault, this time injected by Chaos Mesh.",
    "Arızayı verme yönteminin sonucu değiştirip değiştirmediğini gösterir.":
        "Shows whether the way the fault is injected changes the result.",
    "Pod'u düzgün kapatma": "Graceful pod shutdown",
    "Primary'nin pod'u normal komutla silinir; PostgreSQL'e kapanması için süre tanınır.":
        "The primary's pod is deleted with the normal command; PostgreSQL is given time to shut down.",
    "Bakım için bir makineyi boşaltmaya benzer. Planlı bir işin ne kadar kesinti yarattığını gösterir.":
        "Like draining a machine for maintenance. Shows how much downtime a planned task causes.",
    "Node dondurma, 10 dakika": "Node freeze, 10 minutes",
    "Primary'nin çalıştığı makine 10 dakika boyunca dondurulur: hata da vermez, cevap da.":
        "The machine running the primary is frozen for 10 minutes: it returns neither errors nor answers.",
    "Arızayı fark etmenin zor olduğu durum. Kesintinin ne kadarının karar vermeye gittiğini gösterir.":
        "The case where the fault is hard to notice. Shows how much of the downtime goes into deciding.",
    "Ağ ayrımı: yalnız komşular, 90 s, asenkron": "Network partition: peers only, 90 s, asynchronous",
    "Primary 90 saniye boyunca kopyalardan ve operatörden koparılır; Kubernetes API'ye ulaşmaya devam eder.":
        "The primary is cut off from the replicas and the operator for 90 seconds; it can still reach the Kubernetes API.",
    "Kısmi bir ağ sorununda gereksiz yere failover yapılıp yapılmadığını gösterir.":
        "Shows whether a partial network problem triggers an unnecessary failover.",
    "Tam ağ ayrımı, 90 s, asenkron": "Full network partition, 90 s, asynchronous",
    "Primary kopyalardan, operatörden ve Kubernetes API'den koparılır. Yazıcı ona ulaşmaya devam eder.":
        "The primary is cut off from the replicas, the operator and the Kubernetes API. The writer can still reach it.",
    "Split-brain testi: eski primary'nin onayladığı yazmalar kaybolabilir.":
        "Split-brain test: writes acknowledged by the old primary may be lost.",
    "Tam ağ ayrımı, 90 s, senkron": "Full network partition, 90 s, synchronous",
    "Aynı ayrım, ama her yazma en az bir kopyanın onayını bekler.":
        "The same partition, but every write waits for at least one replica to confirm.",
    "Senkron replikasyonun kaybı önleyip önlemediğini ve bunun kesinti olarak bedelini gösterir.":
        "Shows whether synchronous replication prevents loss, and what it costs in downtime.",
    "Küçük sürüm yükseltme (18.6 → 18.7)": "Minor version upgrade (18.6 → 18.7)",
    "Üç sunucu teker teker yeni sürüme geçirilir: önce kopyalar, en son primary.":
        "The three servers move to the new version one by one: replicas first, the primary last.",
    "Arıza değil, düzenli bakım. Yükseltme sırasında uygulamanın ne kadar durduğunu gösterir.":
        "Not a fault but routine maintenance. Shows how long the application stops during the upgrade.",
    "Yük altında tam yedek": "Full backup under load",
    "Yazıcı çalışırken tam yedek istenir. Yedekler varsayılan checkpoint ayarıyla alınır.":
        "A full backup is requested while the writer is running. Backups use the default checkpoint setting.",
    "Yedeğin ne kadar sürdüğünü ve yazmaları yavaşlatıp yavaşlatmadığını gösterir.":
        "Shows how long the backup takes and whether it slows writes down.",
    "Felaket: küme zorla silindi": "Disaster: cluster force-deleted",
    "Bütün küme diskleriyle birlikte zorla silinir, yedek ve WAL arşivinden yeniden kurulur.":
        "The whole cluster is force-deleted with its disks and rebuilt from the backup and the WAL archive.",
    "Kazayla silinen bir küme gibi. Pod'lara tanınan kısa kapanma süresinde son WAL'ın arşive yetişip yetişmediğini gösterir.":
        "Like an accidentally deleted cluster. Shows whether the last WAL reaches the archive in the short shutdown time the pods get.",
    "Felaket: ani çökme": "Disaster: sudden crash",
    "Bütün sunucular aynı anda donar, sonra küme diskleriyle silinir ve arşivden yeniden kurulur.":
        "All servers freeze at the same moment, then the cluster is deleted with its disks and rebuilt from the archive.",
    "Elektrik kesintisi gibi: kimse son WAL'ı arşivleyemez. Kaybı arşivleme aralığı belirler (CNPG 300 s, Percona 60 s, elle 60 s).":
        "Like a power cut: nobody can archive the last WAL. The archiving interval sets the loss (CNPG 300 s, Percona 60 s, manual 60 s).",
    "Belirli bir ana dönme (PITR)": "Point-in-time recovery (PITR)",
    "Küme silinir ve seçilen bir ana kadar geri kurulur.":
        "The cluster is deleted and restored up to a chosen moment.",
    "Yanlışlıkla silinen bir tablo gibi insan hatalarının öncesine dönmeyi sınar.":
        "Tests going back to before a human error, such as an accidentally dropped table.",
    # pretest groups (campaign-01)
    "Sert pod öldürme": "Hard pod kill",
    "Node dondurma, 60 s (istemci zaman aşımı yok)": "Node freeze, 60 s (no client timeout)",
    "Node dondurma, 60 s (istemci zaman aşımı 2 s)": "Node freeze, 60 s (client timeout 2 s)",
    "Tam ağ ayrımı, 90 s, asenkron replikasyon": "Full network partition, 90 s, asynchronous replication",
    "Tam ağ ayrımı, 90 s, senkron replikasyon": "Full network partition, 90 s, synchronous replication",

    # ---- scenario labels (scenarios.py) and row labels (thesis.variant)
    "Elle": "Manual",
    "Elle, hızlı ekip": "Manual, fast team",
    "Elle, yavaş ekip": "Manual, slow team",
    "Elle, yerinde": "Manual, in place",
    "Elle, geçişle": "Manual, with switchover",
    "Percona, geçişle": "Percona, with switchover",
    "CNPG, yerinde": "CNPG, in place",
    "CNPG, geçişle": "CNPG, with switchover",
    "Elle (hızlı ekip)": "Manual (fast team)",
    "Elle (yavaş ekip)": "Manual (slow team)",
    "Elle (yeniden başlatma)": "Manual (restart)",
    "Elle (önce switchover)": "Manual (switchover first)",
    "CNPG (yeniden başlatma)": "CNPG (restart)",
    "CNPG (önce switchover)": "CNPG (switchover first)",
    "Percona (önce switchover)": "Percona (switchover first)",

    # ---- metrics (report.METRICS): label, help
    "En uzun commit boşluğu (s)": "Longest commit gap (s)",
    "Uygulamanın art arda iki başarılı yazması arasındaki en uzun süre. Kesintinin ana ölçüsü.":
        "The longest time between two consecutive successful writes of the application. The main measure of downtime.",
    "RTO, yazma (s)": "RTO, write (s)",
    "Arızadan, kesinti sonrası ilk başarılı yazmaya kadar geçen süre. Yazmalar hiç hata almadıysa 0.":
        "Time from the fault to the first successful write after the outage. 0 if writes never failed.",
    "Yeni primary devrede (s)": "New primary in service (s)",
    "Başka bir sunucunun primary olduğu an. Çizgi: primary değişmedi.":
        "The moment another server became primary. Dash: the primary did not change.",
    "Tam toparlanma, T2 (s)": "Full recovery, T2 (s)",
    "Kümenin bütün sunucularıyla yeniden hazır olduğu ve bütün kopyaların primary'yi izlediği an. campaign-01'de kopyaların izleyip izlemediği denetlenmiyordu.":
        "The moment the cluster is ready again with all servers and every replica follows the primary. In campaign-01 replicas were not checked.",
    "Geride kalan kopya (koşu)": "Replica left behind (runs)",
    "Küme sağlıklı göründüğü hâlde bir kopyanın primary'yi izlemediği koşu sayısı. Bu koşularda T2 boştur.":
        "Number of runs in which a replica did not follow the primary although the cluster looked healthy. T2 is empty in these runs.",
    "Kaybolan onaylı yazma": "Lost acknowledged writes",
    "Uygulamaya 'kaydedildi' denmiş ama sonunda tabloda olmayan yazma sayısı (RPO).":
        "Number of writes the application was told were saved but that are missing from the table at the end (RPO).",
    "Kaybın kapsadığı süre (s)": "Time span of the loss (s)",
    "Kaybolan ilk yazma ile felaket arasındaki süre. 0: felaketten önceki yazmalarda kayıp yok.":
        "Time between the first lost write and the disaster. 0: no loss among the writes before the disaster.",
    "Çift primary yazması": "Split-brain writes",
    "Yeni primary varken eski primary'nin onayladığı ve sonra kaybolan yazmalar.":
        "Writes acknowledged by the old primary while a new primary existed, and then lost.",
    "Belirsiz yazma": "Ambiguous writes",
    "Uygulamanın hata aldığı ama aslında kaydedilmiş yazmalar.":
        "Writes for which the application got an error but which were actually saved.",
    "Hatalı yazma denemesi": "Failed write attempts",
    "Arıza ya da işlem başladıktan sonra hata alan denemeler.":
        "Attempts that got an error after the fault or operation started.",
    "Alarm anı (s)": "Alarm time (s)",
    "Yalnız elle yönetim: gözcünün alarm verdiği an. Çizgi: alarm çalmadı.":
        "Manual management only: the moment the watchdog raised the alarm. Dash: no alarm.",
    "Nöbetçi ne yaptı": "What the on-call person did",
    "Yalnız elle yönetim. Parantez içi: kaç koşuda.": "Manual management only. In brackets: in how many runs.",
    "Yedek süresi (s)": "Backup duration (s)",
    "Yedeğin istenmesinden tamamlanmasına kadar.": "From the backup request until it completes.",
    "Yazma gecikmesi p99, önce (ms)": "Write latency p99, before (ms)",
    "Yazmaların %99'u bu süreden kısa sürdü; yedekten önce.": "99% of writes were faster than this; before the backup.",
    "Yazma gecikmesi p99, yedek sırasında (ms)": "Write latency p99, during backup (ms)",
    "Aynı ölçü, yedek alınırken.": "The same measure, while the backup runs.",
    "En uzun yazma, yedek sırasında (ms)": "Slowest write, during backup (ms)",
    "Yedek alınırken en yavaş yazma.": "The slowest write while the backup runs.",
    "Silinmesi (s)": "Deletion (s)",
    "Kümenin ve disklerinin silinmesi.": "Deleting the cluster and its disks.",
    "Geri yükleme (s)": "Restore (s)",
    "Yeni kümenin oluşturulmasından tam toparlanmaya kadar.": "From creating the new cluster until full recovery.",
    "Hedeften önce olup gelmeyen": "Before target, missing",
    "0 olmalı: hedef andan önce onaylanan her yazma geri gelmeli.":
        "Should be 0: every write acknowledged before the target time must come back.",
    "Hedeften sonra olup gelen": "After target, present",
    "0 olmalı: hedef andan sonraki hiçbir yazma gelmemeli.":
        "Should be 0: no write after the target time may come back.",
}


def translate(text: str, lang: str) -> str:
    """Panel text in the requested language; Turkish is the source."""
    if lang == "tr" or not text:
        return text
    return EN.get(text, text)
