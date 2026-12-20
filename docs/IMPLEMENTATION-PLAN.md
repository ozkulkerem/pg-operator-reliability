# Uygulama Planı — Büyük Resim

> Oluşturma: **2026-12-07** · Sahibi: Kerem · Hazırlayan: Claude (bu dosyadaki tasarım kararları **öneridir**; olgular kaynak linki ve kontrol tarihiyle verilmiştir)
> Tez: *PostgreSQL Kubernetes Operatörleri ile Otomatik Yedekleme, Yük Devretme ve Sürüm Yükseltme İşlemlerinin Güvenilirlik Analizi* (başlık hoca onayında)
> Tezin yöntemi ve senaryo matrisi: `D:\Thesis\10-GECIS-PostgreSQL-Operator-Yasam-Dongusu\03-Ne-Neden-Nasil.md`

> **Not (2026-12-07):** Depodaki adlar İngilizceye çevrildi (ör. `olcum/` → `backend/pgrel/`, `sonuclar/` → `results/`, `kurulum/` + `hedefler/` → `deploy/`, küme `pgtez`/`pgdeney` → `pgrel`/`pg-exp`). Bu dosyadaki eski adlar o tarihteki hâli anlatır; güncel yapı için `README.md`.

---

## 1. Tek cümlede
Tek komutla çalışan bir **deney makinesi** kuruyoruz: *"Şu yönetim şeklinde, şu işlemi yaparken, şu arızayı çıkar, N kez tekrarla, RTO ve RPO'yu ölç, CSV'ye yaz."* Panel, grafikler ve tez tabloları bu makinenin çıktısını kullanır.

**Benzetme:** Bir test pisti kuruyoruz. Arabalar (CNPG, Percona, elle yönetim) değişir, engeller (pod öldürme, node kapatma, ağ kesme) değişir, ama kronometre ve kamera (ölçüm katmanı) hep aynıdır. Böylece arabaları adil karşılaştırabiliriz.

---

## 2. Büyük resim (bileşenler)

```
                    ┌────────────────────────────┐
                    │  PANEL (Örnek 7)           │  düğmeler + gömülü Grafana
                    │  "Deneyi başlat" → CLI'yi  │  (panel ölçmez, CLI'yi çağırır)
                    │  çağırır                   │
                    └─────────────┬──────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │  DENEY CLI  (olcum/deney)  │  deney = hedef × işlem × arıza × tekrar
                    └──┬──────────┬───────────┬──┘
          ┌────────────┘          │           └──────────────┐
┌─────────▼────────┐   ┌──────────▼─────────┐   ┌────────────▼──────────┐
│ HEDEF ADAPTÖRÜ   │   │ ARIZA              │   │ ÖLÇÜM                 │
│ cnpg / percona / │   │ kubectl (Örnek 1)  │   │ yazıcı: her yazma     │
│ elle             │   │ Chaos Mesh (Örn.4) │   │  benzersiz no + zaman │
│ - primary kim?   │   │ pod öldür, node    │   │ durum izleyici: T2    │
│ - küme sağlıklı? │   │ kapat, ağ kes ...  │   │ doğrulayıcı: RPO      │
│ - işlem başlat   │   └──────────┬─────────┘   └────────────┬──────────┘
└─────────┬────────┘              │                          │
          └──────────┬────────────┘                          │
          ┌──────────▼────────────────────────┐              │
          │ KIND KÜMESİ (lokal, 1 CP + 3 W)   │◄─────────────┘ NodePort ile
          │ PostgreSQL: 1 primary + 2 standby │   (port-forward değil)
          └───────────────────────────────────┘
                                  │
                    ┌─────────────▼──────────────┐
                    │ sonuclar/  (CSV + JSON)    │──► analiz/ (tablo, grafik) ──► TEZ
                    └────────────────────────────┘──► Grafana (Örnek 7)
```

**Neden böyle? (öneri)**
- **Hedef adaptörü:** Üç yönetim şeklinin "primary kim, küme sağlıklı mı" sorusuna cevabı farklı (CNPG: `Cluster` durumu; Percona: CR + Patroni; elle: `pg_stat_replication`). Bu farkı tek bir dosyada saklarsak ölçüm kodu üçü için aynı kalır. Adil karşılaştırmanın temeli bu.
- **Arıza ayrı:** Örnek 1'de arıza basit `kubectl` komutu. Örnek 4'te Chaos Mesh gelir. Ölçüm kodu değişmez.
- **Panel ince:** Panel yalnız CLI'yi çağırır. Sayılar her zaman aynı yerden (CSV) gelir; panelin hatası ölçümü bozamaz.

---

## 3. Ölçüm tasarımı (bütün örneklerde aynı)

| Ad | Tanım | Nasıl ölçülür |
|---|---|---|
| **T0** | Arızanın verildiği an | Arıza komutu çalışmadan hemen önce (bilgisayar saati) |
| **T1** | Arızadan sonraki **ilk hatadan** sonra ilk başarılı yazma (hiç hata yoksa T1 = T0) | Yazıcı kaydından |
| **RTO (yazma)** | T1 − T0 | |
| **Kesinti penceresi** | İlk hatadan önceki son başarılı yazma ile T1 arası | Yazıcı kaydından |
| **En uzun commit boşluğu** | T0'dan önceki son başarılı yazmadan itibaren, art arda iki başarılı yazma arasındaki en uzun süre. Hata vermeden **asılı kalan** yazmaları da yakalar (örn. donmuş node) | Yazıcı kaydından |
| **T2** | Küme tamamen sağlıklı (3 sunucu hazır) | Durum izleyici (hedef adaptörü sorar) |
| **Tam toparlanma** | T2 − T0 | |
| **RPO (adet)** | Onaylanmış (`COMMIT` başarılı dönmüş) ama tabloda bulunmayan kayıt sayısı | Doğrulayıcı, deney sonunda |
| **RPO (süre)** | Kaybolan onaylı kayıtların kapsadığı zaman aralığı | Doğrulayıcı |
| **Hatalı istek** | Arıza süresince hata alan yazma denemesi sayısı | Yazıcı kaydından |
| **Belirsiz yazma** | Hata döndüğü hâlde tabloda bulunan kayıt (bağlantı commit sırasında koptu) | Doğrulayıcı (bilgi amaçlı) |

**Kritik tasarım kararı — yazıcı nerede çalışıyor? (öneri, Örnek 1'de denenecek)**
Yazıcı **bilgisayarda** çalışır ve kümeye **NodePort** üzerinden bağlanır.
- `kubectl port-forward` kullanılmaz: port-forward tek bir pod'a bağlanır, primary değişince kopar. O zaman failover'ı değil port-forward'ı ölçmüş oluruz.
- Bilgisayarda çalışınca T0 (arıza komutu) ve T1 (yazıcı) **aynı saatten** okunur. Yazıcı küme içinde olsaydı iki farklı saat (Windows ve Docker sanal makinesi) karşılaştırılacaktı.
- NodePort servisini CNPG'nin kendi özelliğiyle (`managed.services.additional`, `selectorType: rw`) tanımlıyoruz. Servisin seçicisini operatör yönetir; servis her zaman primary'yi gösterir, tıpkı CNPG'nin `-rw` servisi gibi ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/service_management.md), 2026-12-07). Trafik Kubernetes'in kendi servis yönlendirmesinden geçer.

---

## 4. Depo yapısı (hedef hâli)

```
pg-operator-reliability/
├── README.md                 nasıl kurulur, nasıl çalıştırılır
├── docs/
│   ├── UYGULAMA-PLANI.md     bu dosya
│   └── ornekler/             her örneğin notu ve raporu
├── kurulum/                  kind kümesi, araç sürümleri, kur/sil betikleri
├── hedefler/
│   ├── cnpg/                 operatör kurulumu + Cluster + NodePort   (Örnek 1)
│   ├── percona/                                                         (Örnek 2)
│   └── elle/                 StatefulSet + runbook betikleri            (Örnek 3)
├── arizalar/                 Chaos Mesh tanımları                       (Örnek 4)
├── olcum/                    Python: yazıcı, doğrulayıcı, deney CLI, hedef adaptörleri
├── analiz/                   CSV → tablo/grafik                         (Örnek 5+)
├── panel/                    küçük web arayüzü + Grafana                (Örnek 7)
└── sonuclar/                 her koşunun ham verisi ve özeti (git'e girer)
```
Kod içi adlar ve yorumlar Türkçe; dosya adlarında Türkçe karakter yok.

---

## 5. Büyütme yolu: örnekler

Her örnek bir öncekinin üstüne eklenir; hiçbiri baştan yazılmaz. Her örneğin sonunda **çalışan bir şey + bir sonuç dosyası** olur.

| # | Örnek | Eklenen parça | Bitti sayılması için | Senaryo matrisindeki karşılığı |
|---|---|---|---|---|
| **1** | **CNPG + primary pod öldürme** | Kind kümesi, CNPG, yazıcı, doğrulayıcı, deney CLI, CNPG adaptörü | 3 tekrarlık RTO/RPO tablosu | Failover × pod öldürme × CNPG |
| 2 | Percona ile aynı deney | Percona adaptörü (Patroni) | Aynı tablo Percona için; ilk karşılaştırma | × Percona |
| 3 | Elle yönetim | Resmî `postgres` imajıyla StatefulSet, elle failover runbook betiği, insan tepki süresi parametresi | Aynı tablo elle yönetim için | × Elle |
| 4 | Chaos Mesh | Arıza katmanı: pod öldürme → node kapatma → ağ ayrımı (split-brain testi) | Üç arıza türü × üç hedef | Failover satırlarının tamamı |
| 5 | Yedek + geri yükleme | Kümede nesne depolama, yedek/PITR işlemi, geri yükleme doğrulaması; `analiz/` ilk grafikler | Yedekten dönüş süresi + veri doğruluğu | Yedekleme satırları |
| 6 | Minor rolling update | İşlem katmanı: sürüm yükseltme, "yükseltme sırasında arıza" | Yükseltme süresince RTO/RPO | Rolling update satırları |
| 7 | Panel + otomatik koşu | Panel (Grafana + küçük web arayüzü), 10 tekrarlı toplu koşu, Prometheus/Grafana | Panelden deney başlatılıyor | Hocanın panel isteği |
| 8 | Tam deney kampanyası | Bütün matris × ≥10 tekrar, istatistik ve grafikler; **sıfırdan** (campaign-01 ön testti) | Tezin "Bulgular" tabloları | Hepsi |
| 9 | Karşılaştırma sayfası (en sonda) | Panelde kampanya seçilince her senaryo için CNPG–Percona(–elle) ölçüt tablosu (ortalama, %95 GA, medyan), aynı zaman ekseninde üst üste yazma grafikleri, koşu koşu nokta grafiği (yayılım, aykırı koşu) | Bir failover senaryosunun iki operatörde yan yana görülmesi | Hocanın panel isteği |
| ⏩ | Zaman kalırsa | Major upgrade, operatör pod'unun ölmesi, ölçekleme | | ⏩ satırlar |

### 5.1 Örnek 6 tasarımı: minor rolling update (2026-12-09)

**Kararlar (Kerem, 2026-12-09):**
- Yükseltme iki operatörde de **18.6 → 18.7**.
  - CNPG: `ghcr.io/cloudnative-pg/postgresql:18.6-system-trixie` → `18.7-system-trixie`.
  - Percona: `percona-distribution-postgresql:18.6.1-4` → `18.7.1-2`.
- CNPG'de primary iki yöntemle ölçülür: `restart` (varsayılan) ve `switchover`.
- Her koşudan önce küme eski sürümle **sıfırdan kurulur**.

**Kaynaklarda doğrulananlar (2026-12-09):**
- **CNPG 1.30** ([rolling_update.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/rolling_update.md)):
  - Yükseltmeyi `imageName` değişikliği başlatır.
  - Replikalar teker teker, en yüksek seri numaralıdan başlayarak güncellenir. Doküman: "The primary is always the last node to be upgraded."
  - Pod'lar aynı PVC ile yeni imajla yeniden oluşturulur; veri yeniden kopyalanmaz.
  - `primaryUpdateMethod`: `restart` (varsayılan) ya da `switchover`. `switchover`, en güncel replikayı primary yapıp eski primary'yi kapatır.
  - `primaryUpdateStrategy`: varsayılan `unsupervised`.
- **Percona 3.1.1** ([update-db-minor](https://docs.percona.com/percona-operator-for-postgresql/3.1.1/update-db-minor.html), [instance.go v3.1.1](https://github.com/percona/percona-postgresql-operator/blob/v3.1.1/internal/controller/postgrescluster/instance.go)):
  - Yükseltmeyi `spec.image` değişikliği başlatır. Doküman: "replicas first and the primary last".
  - Kodda görülen: birden çok sunucu varken primary'nin pod'u silinmeden önce Patroni ile switchover yapılıyor (`ChangePrimaryAndWait`).
  - Aynı anda en fazla 1 sunucu kullanılamaz (`maxUnavailable = 1`).
- **Sertifikalı imaj:** Percona 3.1.1 için sertifikalı PG 18 imajı yalnız `18.7.1-2` ([images](https://docs.percona.com/percona-operator-for-postgresql/3.1.1/images.html)). `18.6.1-4` registry'de var ama bu operatör sürümüyle test edilmemiş; bu bir **sınırlama** olarak yazılır.

**Gözlemle cevaplanan soru** (deneme koşusu, 2026-12-09, `results/dev-upgrade/20261209-005639`):
- **Soru:** CNPG'de `restart` yöntemi seçiliyken imaj değişince primary'ye ne olur? Doküman bunu açıkça söylemiyordu.
- **Gözlem:** Switchover yapılmıyor. Operatör durumu "Primary instance is being restarted without a switchover" oldu ve primary aynı kaldı.
- **Yan bulgu:** Primary pod'unun kapanması ~180 s sürdü (smartShutdownTimeout varsayılanı 180 s). Yazıcının açık bağlantısı bu sürede yazmaya devam etti.

**Ölçüm** (kod: `faults.MinorUpgrade`, `lifecycle.py`):
- **reset:** Küme ve diskleri silinir, kurulum dosyası eski imajla uygulanır (CNPG `switchover` senaryosunda ayrıca `primaryUpdateMethod`). Sağlıklı olması ve 3 sunucunun da eski imajda olması beklenir.
- **T0:** İmajı yeni sürüme çeviren `kubectl patch` komutu.
- **T2:** Küme sağlıklı, 3 sunucu da yeni imajda ve hazır.
- **Diğer ölçütler** (RTO, en uzun commit boşluğu, RPO, belirsiz yazma) failover deneyleriyle aynı yazıcı ve doğrulayıcıdan gelir.
- `events.csv`'de `progress` olayları hangi pod'un ne zaman yeni imaja geçtiğini gösterir.
- **İmaj indirme:** İki sürümün imajları üç worker'a önceden çekildi. İndirme süresi ölçüme karışmaz.
- **Deney sonunda:** Kurulum dosyası yeniden uygulanır; küme yeni sürümde ve deneye özel alanlar olmadan kalır.
- **Kapsam dışı:** smartShutdownTimeout ve senkron replikasyon ayarları bu işlemde kullanılmaz (küme her koşuda sıfırdan kurulur). "Yükseltme sırasında arıza" sonraya bırakıldı.

### 5.2 Örnek 5 tasarımı: yedekleme ve geri yükleme (2026-12-09)

**Kararlar (Kerem, 2026-12-09):**
- Nesne deposu **RustFS** (kümede, HTTPS, cert-manager ile yerel CA).
- CNPG yedeği **Barman Cloud Plugin** ile (v0.16.0).
- Geri yükleme iki operatörde de **yeni bir kümeye** yapılır.
- Dört işlem ölçülür:
  - yük altında yedek,
  - en son ana geri yükleme, iki felaket biçimiyle (zorla silme, ani çökme),
  - PITR.
- Felakette pod'lar zorla silinir. Ani çökme senaryosu ayrıca ölçülür.

**Kaynaklarda doğrulananlar (2026-12-09):**
- **CNPG 1.30:**
  - Geri yükleme yerinde yapılmaz, her zaman yeni küme kurulur ([recovery.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/recovery.md)).
  - `archive_timeout` varsayılanı 300 s ([postgresql_conf.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/postgresql_conf.md)).
  - Yedek varsayılan olarak bir standby'dan alınır (`prefer-standby`, [backup.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/backup.md)).
  - Ağaç içi `barmanObjectStore` kullanımdan kalkıyor; bu yüzden plugin seçildi.
- **Percona 3.1.1:**
  - Yeni kümeye geri yükleme `dataSource.pgbackrest` ile yapılır ([backups-clone](https://docs.percona.com/percona-operator-for-postgresql/3.1.1/backups-clone.html)).
  - `archive_timeout` 60 s.
- **Kubernetes:** Zorla silinen pod'lara bile "a small grace period before being force killed" tanınır ([pod-termination.md](https://github.com/kubernetes/website/blob/main/content/en/docs/concepts/workloads/pods/pod-termination.md)).

**Ölçüm** (kod: `backup_ops.py`, `lifecycle.py`; hedef adaptörlerinde `backup_setup`, `restore_setup`):
- **reset (her koşu):**
  - Küme sıfırdan kurulur.
  - WAL arşivi RustFS'te koşuya özel boş bir klasöre yönlendirilir.
  - `dataset_mb` kadar rastgele veri yüklenir.
  - Geri yükleme işlemlerinde tam bir temel yedek alınır.
  - Yazıcının tablosu bundan sonra oluşturulur; satırları ancak arşivlenmiş WAL'dan geri gelebilir.
- **backup-under-load:**
  - T0'da yazıcı çalışırken tam yedek istenir; T2 yedeğin bitişidir.
  - Ölçülen: yedek süresi, boyutu, yedeği alan sunucu, yedek öncesi ve sırasındaki yazma gecikmesi.
- **restore-latest:**
  - T0'da küme pod'ları zorla, diskleriyle birlikte silinir.
  - Ardından yedekten ve bütün arşivlenmiş WAL'dan yeni küme kurulur.
  - T2: yeni küme sağlıklı (3/3).
  - Kayıp: onaylı olup geri gelmeyen yazmalar.
- **restore-latest-crash:**
  - Aynı akış, ama silmeden önce her sunucudaki PostgreSQL süreçleri aynı anda dondurulur (`kill -STOP -1`).
  - `kill -9` kullanılmadı: instance manager ya da Patroni öldürülen postmaster'ı yeniden başlatır.
- **restore-pitr:**
  - Hedef an sunucu saatinden alınır. Yazıcı `pitr_after_s` saniye daha yazar, WAL değiştirilip arşivlenir.
  - Küme silinir ve hedef ana geri kurulur.
  - Kontrol: hedeften önce onaylanan her yazma gelmeli, hedeften sonra başlayan hiçbiri gelmemeli.
- **Deney sonunda:** Koşuya ait yedek nesneleri silinir, küme kurulum dosyasıyla yeniden kurulur.
- **Kurulum:** `deploy/backup/setup-backup.ps1` (setup.ps1 adım 4d).
  - Sırayla: cert-manager, RustFS ve bucket'lar, plugin, iki ad alanının kimlik bilgisi ve CA Secret'ları.
  - Hepsi control-plane node'unda çalışır.
- **Ortam farkı:** cert-manager kurulunca Percona küme sertifikalarını onunla üretir. Ön test (campaign-01) bu bileşen yokken koşulmuştu.

**Ön deneme bulguları:** `results/dev-backup/NOTES.md`.

### 5.3 Örnek 3 tasarımı: elle yönetim (2026-12-19)

**Tanım:** PostgreSQL Kubernetes'te çalışır, operatör yoktur. Kubernetes pod'ları ayakta tutar; PostgreSQL'e özel işleri insan yapar.

**Ölçüm modeli (Kerem, 2026-10-29 ve 2026-12-19):** Kesinti = fark etme + müdahaleye başlama + betik.

**Kararlar (Kerem, 2026-12-19):**
- **Fark etme süresi:** Veritabanı bu süre boyunca kesintisiz yazma kabul etmezse alarm çalar. Daha önce kendiliğinden dönerse alarm çalmaz.
- **Çökme ölçütü:** Yazma denemesi. Bağlantı açık ama yazma takılıysa da arıza sayılır.
- **Müdahaleye başlama süresi:** Ayrı bir değerdir. İkisi de panelden ayarlanır.
- **Kampanya profilleri:** hızlı ekip 30 + 30 s, yavaş ekip 60 + 240 s. Bu değerler varsayımdır, bir kaynaktan gelmez.
- **Sürüm yükseltme:** iki yöntem; primary'yi yerinde yeniden başlatmak ve önce başka sunucuya geçmek.
- **WAL arşivi:** `archive_command`, operatörlerle aynı RustFS deposu, `archive_timeout` 60 s.
- **Node dondurma:** kampanyada üç hedefte de 10 dakika.

**Kaynaklarda doğrulananlar (2026-12-19):**
- PostgreSQL arızayı kendisi fark etmez: "PostgreSQL does not provide the system software required to identify a failure on the primary and notify the standby database server" ([warm-standby-failover](https://www.postgresql.org/docs/18/warm-standby-failover.html)).
- Failover'dan sonra standby yeniden oluşturulmalı: "a standby server must be recreated" (aynı sayfa).
- StatefulSet pod'lara kalıcı kimlik verir: "maintains a sticky identity for each of those Pods" ([statefulset.md](https://github.com/kubernetes/website/blob/main/content/en/docs/concepts/workloads/controllers/statefulset.md)).
- `archive_timeout`: "settings of a minute or so are usually reasonable" ([runtime-config-wal](https://www.postgresql.org/docs/18/runtime-config-wal.html)).
- `recovery_target_action`: "The default is pause" (aynı sayfa). Bu yüzden PITR'da `promote` açıkça verilir.
- `pg_basebackup --checkpoint`: "fast (immediate) or spread (the default)" ([app-pgbasebackup](https://www.postgresql.org/docs/18/app-pgbasebackup.html)).
- PostgreSQL düzgün kapanırken son WAL dosyasını tamamlayıp arşivler ([xlog.c, ShutdownXLOG](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/access/transam/xlog.c): "If archiving is enabled, rotate the last XLOG file so that all the remaining records are archived").

**Kurulum** (`deploy/manual/cluster.yaml`, `targets/manual.py`):
- Resmî `postgres:18.7-trixie`; 3 sunucu, node başına bir tane; kaynak, disk ve sağlık kontrolü süreleri operatörlerdekiyle aynı.
- Primary'nin kim olduğu iki yerde yazılıdır: ConfigMap `pg-exp-topology` ve Service `pg-exp-primary`. İkisini yalnız runbook değiştirir.
- Parolalar ilk etkinleştirmede üretilir, depoda yoktur.
- Senkron replikasyon: `synchronous_standby_names = 'ANY 1 (...)'`, üç sunucuda da yazılır.

**Failover** (`runbook.Runbook`):
1. Gözcü saniyede bir küçük bir yazma dener (zaman aşımı 2 s). Fark etme süresi dolarsa alarm.
2. Müdahaleye başlama süresi kadar beklenir, yazma yeniden denenir. Çalışıyorsa dokunulmaz.
3. En çok WAL almış standby seçilir. Service önce ona çevrilir, sonra promote edilir; böylece yeni bağlantılar eski primary'ye gidemez.
4. Diğer standby yeni primary'ye bağlanır; eski primary geri gelince yeniden kopyalanır.

Beklemeler sonradan eklenen sayılar değildir, çünkü bu sürede Kubernetes pod'u geri getirebilir.

**Sürüm yükseltme** (`runbook.UpgradeRunbook`): Standby'lar teker teker, en son primary. Planlı iş olduğu için fark etme ve müdahale süresi uygulanmaz.

**Yedekleme** (`targets/manual.py`, `start.sh`):
- `pg_basebackup` primary'den alınır; dosyaları depoya `rclone` 1.76.1 taşır (PostgreSQL imajında S3 istemcisi yok).
- Yedek ancak bittiğini gösteren `.done` dosyası varsa kullanılır.
- `rclone`, olmayan dosya için de 0 döndürdüğünden (denendi) geri yükleme komutu dosyanın varlığını ayrıca denetler.
- Geri yüklemeyi operatörlerde de insan başlattığı için burada da fark etme ve müdahale süresi uygulanmaz; üç hedefte de T0'da başlar.

Deneme bulguları: `results/dev-manual/NOTES.md`.

### 5.4 Asıl kampanya: `campaign-02` (2026-12-20)

**Kararlar (Kerem, 2026-12-20):**
- Bütün arıza türleri ve işlemler kampanyaya girer: 12 grup, 40 senaryo × 10 koşu, yaklaşık 39 saat.
- İki felaket senaryosunda da (zorla silme, ani çökme) ısınma her koşuda 300–600 s arasından rastgele seçilir (`warmup_max_s`). Sabit ısınmada felaket hep arşivleme döngüsünün aynı anına denk geliyordu ve kayıp en fazla ısınma kadar görünebiliyordu.
- Yedekler varsayılan checkpoint ayarıyla alınır.

**Uygulamadaki seçimler (öneri olarak yapıldı):**
- Aynı numaralı koşu üç hedefte de aynı ısınmayı alır (`warmup_seed`).
- Koşular hedefe göre değil senaryoya göre sıralanır; makinedeki zamanla değişimler hedef farkı gibi görünmesin diye.

**Senaryolar ve açıklamaları:** `backend/pgrel/scenarios.py`. Kampanya, rapor ve paneldeki "Genel resim" sayfası aynı dosyayı okur.

**Kampanya aracı** (`pgrel.campaign`):
- Yarıda kesilirse aynı komut kaldığı koşudan devam eder.
- Hata veren koşu yinelenir; arka arkaya 3 hatada senaryo bırakılır. Bütün hatalar `progress.json`'da kalır.
- Çalışırken panelden deney başlatılamaz ve hedef değiştirilemez.

**Kopya denetimi** (`pgrel.replication`):
- Neden: CNPG node dondurmadan sonra 3/3 sağlıklı göründü, ama bir kopya eski zaman çizgisindeydi (`results/dev-freeze-10min/NOTES.md`).
- T2 artık bütün kopyaların primary'den akış aldığı andır. Kümenin kendi bildirdiği an `healthy_reported_s` olarak ayrıca kaydedilir.
- Kopya 180 s içinde bağlanmazsa koşu `replica_stuck` olarak işaretlenir, T2 boş kalır, günlükler saklanır ve küme sonraki koşudan önce yeniden kurulur.
- Bu yüzden 2026-12-20'den önceki T2 değerleri yenileriyle doğrudan karşılaştırılamaz.

---

## 6. Sabitlenen sürümler (Örnek 1)

| Araç | Sürüm | Kaynak (kontrol: 2026-12-07) |
|---|---|---|
| kind | v0.33.0 | https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0 |
| Kubernetes (kind node imajı) | v1.37.0 (`kindest/node:v1.37.0@sha256:a1ed56cf…0ae5`) | kind v0.33.0 varsayılanı: https://github.com/kubernetes-sigs/kind/blob/v0.33.0/pkg/apis/config/defaults/image.go |
| CloudNativePG | v1.30.2 (yayın: 2026-11-17) | https://github.com/cloudnative-pg/cloudnative-pg/releases/tag/v1.30.2 |
| Docker Engine | 29.2.0 | `docker version` çıktısı |
| kubectl | v1.34.1 | `kubectl version --client` çıktısı |
| Python | 3.11.0 | `py -3.11 --version` |

Sürümler tez boyunca sabit tutulur. Değişirse bu tablo ve tezdeki "Deney ortamı" bölümü birlikte güncellenir.

---

## 7. Açık sorular
- Yazıcının saniyede kaç yazma yapacağı (Örnek 1'de 20/sn ile başlanıyor; ölçüm çözünürlüğü yaklaşık 50 ms). Daha sıkı mı olmalı?
- "Pod öldürme" sert mi (`--grace-period=0 --force`; Chaos Mesh pod-kill'de de `gracePeriod` varsayılanı 0, [kaynak](https://github.com/chaos-mesh/website/blob/master/docs/simulate-pod-chaos-on-kubernetes.md), 2026-12-07) yoksa nazik mi (varsayılan silme) yapılacak? Örnek 1 sert olanla başlıyor; ikisi de senaryo olabilir.
- CNPG'de senkron replikasyon varsayılan olarak kapalı (*"Synchronous replication is disabled by default"*, [kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md), 2026-12-07); Örnek 1 bu varsayılanla çalışıyor. Senkron replikasyon senaryosu matriste ayrı satır.
- Docker Desktop'a ayrılan ~8 GB bellek üç hedefi **sırayla** çalıştırmaya yetiyor mu? Örnek 2'de görülecek.
