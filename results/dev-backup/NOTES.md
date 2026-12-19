## Deneme koşuları: yedekleme ve geri yükleme (2026-12-09, gece)

Kodun çalıştığını görmek için yapılan denemeler. **Tezde kullanılmaz.**

### Elle denemeler (motor yokken)
- Percona: S3 deposu (RustFS, HTTPS, CA doğrulamalı) ile küme yeniden başladı. İlk tam yedek kendiliğinden alındı (`Succeeded`).
  - WAL arşivleme açık: `archive_timeout` = 60 s.
  - Repo-host pod'u bir worker'da çalışıyor.
- CNPG: Barman Cloud Plugin ile sürekli arşivleme çalıştı. Elle alınan `manual-1` yedeği 2 s sürdü, **standby**'dan (pg-exp-1) alındı.
  - `archive_timeout` = 300 s (CNPG varsayılan yapılandırması `archive_timeout = '5min'`, release-1.30 `postgresql_conf.md`).
- CNPG elle felaket ve geri yükleme:
  - Küme silindi, aynı adla yedekten kuruldu.
  - Uygulama kullanıcısı yeni Secret'taki parolayla bağlanabildi.
  - Kurtarma arşivdeki WAL'ın sonuna kadar oynatıldı (`00000003.history`: "no recovery target specified").
  - İşaret satırı kayboldu, ama sebep benim deneme hatam: `psql -c` ile gönderilen komutlar tek işlemdi, commit arşivlenmemiş WAL dosyasına düştü.

### Motorla denemeler
- **backup-under-load, CNPG, 50 MB** (`20261209-020329`):
  - Yedek 273 s sürdü, standby'dan (pg-exp-2) alındı.
  - Yazma gecikmesi değişmedi (p99 3,2 → 3,4 ms); hatalı yazma 0.
  - Uzun sürenin nedeni **açık soru**. İlk tahminim arşiv beklemesiydi: dokümana göre varsayılan hedef `prefer-standby` ve standby'dan yedekte "we do not force a switch of the WAL on the primary" (release-1.30 `backup.md`). Ama bellek rahatlayınca yapılan tanı denemesinde aynı kümede yedek 8 s ve 4 s sürdü (50 MB yüklendikten sonra). Sidecar logunda bekleme yok, `barman-cloud-backup` 3 s'de bitti. Uzun koşular bellek sıkışıklığı sırasında yapılmıştı; bellek rahatken yeniden ölçülecek.
- **restore-latest, CNPG, 50 MB, 60 s yazma:** Bilgisayarın belleği azaldığı için Claude Code koşuyu geri yükleme sırasında durdurdu. Sonuç yok.
  - Gözlem: eski kümenin silinmesi ~190 s sürdü. `kubectl delete cluster` pod'ları nazikçe kapatıyor; primary açık bağlantı için smart shutdown (180 s) bekliyor.
- **restore-latest, CNPG, nazik silme, 2. deneme** (`20261209-023620`):
  - Doğrulamada hata verdi: geri yüklenen kümede `write_probe` tablosu hiç yoktu.
  - Neden: tablo temel yedekten sonra oluşturuldu. Onu içeren WAL dosyası arşivlenmeden (CNPG `archive_timeout` 300 s; 60 s yazma + ~190 s silme) küme silindi.
  - Doğrulayıcı düzeltildi: tablo yoksa boş sayılıyor ve `probe_table_restored = false` yazılıyor.
  - Bu koşuda da temel yedek ~4,5 dk, silme ~190 s sürdü.
- **Karar (Kerem, 2026-12-09):** Felakette pod'lar zorla silinir (bekleme süresi 0).

### Bellek rahatken yapılan CNPG denemeleri (02:51–03:08)
- **Tanı (yazıcı yokken):** Yeni kurulmuş kümede yedek 8 s, 50 MB yüklendikten sonra 4 s.
- **backup-under-load, CNPG, 50 MB, tekrar** (`20261209-025153`):
  - Yedek yine 273,6 s sürdü, standby'dan (pg-exp-2) alındı.
  - Yazma p99 7,1 → 6,5 ms, en uzun 172 ms; hatalı yazma 0.
  - Depodaki zaman damgaları arşiv beklemesini **desteklemiyor**: yedek boyunca yeni WAL arşivlenmedi. `data.tar` (89 MB) yedeğin sonunda (23:57:59) tamamlanmış.
  - **Güçlü açıklama:**
    - Plugin v0.16.0'da `immediateCheckpoint` varsayılanı `false`. Kaynak koddaki açıklama: yedeğin başındaki checkpoint `checkpoint_completion_target`'a göre yayılır.
    - Kümede `checkpoint_timeout` = 5 dk, `checkpoint_completion_target` = 0,9, yani 0,9 × 300 = 270 s; ölçülen 273 s.
  - **Kesin doğrulama yapılmadı:** `immediateCheckpoint: true` ile tekrar ölçülmeli.
  - Yazıcı yokken neden kısa sürdüğü **açık soru**.
- **restore-latest, CNPG, sert silme, 60 s yazma** (`20261209-025923`):
  - Silme 0,5 s, yeni kümenin kurulması 96 s.
  - 1221 onaylı yazmanın **hepsi** kayboldu (61 s'lik veri). `write_probe` tablosu da geri gelmedi; geri yüklemeden sonra yazıcı `UndefinedTable` aldı.
  - Neden: tabloyu ve satırları içeren WAL, `archive_timeout` (300 s) dolmadan kümeyle birlikte yok oldu.

### Percona denemeleri (03:25–04:22)
- **Hedef değiştirme başarısız oldu:**
  - Standby'lar "SSL error: certificate verify failed" verdi.
  - Neden: cert-manager kurulunca Percona operatörü TLS sertifikalarını onunla üretiyor ("certManagementPolicy is auto"). Eski kümeden kalan sahipsiz sertifika Secret'ları (2026-12-07 tarihli, eski CA) yeniden kullanıldı.
  - Düzeltme: küme silinince ona ait sahipsiz Secret'lar da siliniyor (`PerconaTarget.after_delete`; pgBackRest Secret'ı kalır).
  - **Ortam farkı:** cert-manager ön testten sonra eklendi. Asıl kampanya bu ortamla koşulacak.
- **backup-under-load, Percona, 50 MB** (`20261209-033851`):
  - Yedek 261,7 s (86,5 MB), primary'den.
  - Yazma p99 21,2 → 8,8 ms, en uzun 138 ms; hatalı yazma 0.
  - Süre CNPG'ye (273 s) yakın. Aynı checkpoint yayılması olabilir (pgBackRest `start-fast` varsayılanı); **doğrulanmadı**.
- **restore-latest, Percona, sert silme, 1. deneme:**
  - Koşu 20 dk "siliniyor" aşamasında kaldı, sonra doğrulamada hata verdi (kullanıcı Secret'ı yok).
  - Motor eksiği bulundu: küme yokken arka plandaki işlemin hatası görülmüyordu. Düzeltme: `Fault.failure()` her döngüde kontrol ediliyor.
  - Elle silme (sert) 5 s'de bitti. Takılmanın nedeni **açık**. Silme adımları artık `events.csv`'ye yazılıyor.
- **restore-latest, Percona, 2. deneme:** Bellek azaldığı için Claude Code durdurdu (sıfırlamada, veri yüklenirken). Sonuç yok.
- Yarım kalan iki sonuç klasörü (`20261209-034819`, `20261209-041841`; içlerinde yalnız ayar dosyası vardı) silindi.
- **restore-latest, Percona, 3. deneme (`20261209-133848`, silindi):** Yine 20 dk "siliniyor" göründü, doğrulamada aynı hata.
  - **Neden bulundu (operatör logu, 2026-12-09):** Silme takılmamıştı. Sert silme 5 s sürdü ve yeni küme hemen oluşturuldu, ama operatör onu sürekli reddetti: `validate PerconaPGCluster: spec.backups.pgbackrest.image or RELATED_IMAGE_PGBACKREST is required when spec.dataSource is set`. Geri yükleme tanımında `backups` bölümü yoktu. 1. denemedeki takılma da aynı nedenle olmuş olmalı; o denemenin operatör logu artık yok, bu yüzden bu kısım doğrulanmadı.
  - **Ekranda neden "siliniyor" kaldı:** Motor ilerlemeyi yalnız küme durumu okunabildiğinde yazıyordu. Reddedilen kümenin durumu hiç okunamadı.
  - **Düzeltmeler:**
    - Geri yüklenen kümeye `backups` bölümü eklendi. Kaynak depoya yazmaması için yolu ayrı: `<tag>-restored`.
    - İlerleme artık küme durumundan önce yazılıyor.
- **restore-latest, Percona, 4. deneme, ilk tamamlanan (`20261209-150249`):**
  - 2 deneme daha bellek yüzünden durdu. Yeniden başlatma ve WSL önbelleğini boşaltma (`drop_caches`) sonrası, boşta 2,8 GB ile tamamlandı.
  - Sonuç: silme 1,0 s, 1347 onaylı yazmanın **hiçbiri kaybolmadı** (RPO 0), probe tablosu geri geldi. "Sağlıklı" 35,9 s'de, ama aşağıdaki hata yüzünden bu süre geçersiz.
  - **Neden kayıp yok (RustFS'teki dosya zamanları):** Hata anı 12:10:05,57 UTC. Son WAL `...1C` 12:10:06,50'de, yani silmeden 0,9 s sonra arşive yazıldı; tam dosya, `.partial` değil. Bir önceki `...1B` 12:10:04,67'de, 60 s'lik `archive_timeout` ile yazılmıştı.
  - **Zorla silme ani çökme değil:** Kubernetes dokümanı: "Pods that are set to terminate immediately will still be given a small grace period before being force killed" ([pod-termination.md](https://github.com/kubernetes/website/blob/main/content/en/docs/concepts/workloads/pods/pod-termination.md), 2026-12-09). Percona bu kısa sürede son WAL'ı arşive yetiştirdi.
  - **CNPG'de neden olmadı:** CNPG denemesinde (`20261209-025923`) hata anı 00:06:18,8 UTC, arşivdeki son WAL 00:05:08,3'te yazılmış; silmeden sonra arşive hiçbir şey gitmedi. Farkın nedeni **açık soru**.
  - **Ölçüm hatası bulundu:** Percona geri yüklerken durumda `status.postgres.size` = 1 gösteriyor (önce tek sunucu kuruluyor). Motor `ready=1/1`'i sağlıklı saydı; CNPG ise 3/3'te sağlıklı sayılmıştı. Düzeltme: hedef sunucu sayısı artık `spec.instances[].replicas` toplamından da okunuyor (ikisinden büyük olan). 35,9 s karşılaştırmada kullanılmayacak; deneme tekrarlanacak.
  - **Yöntem kararı (Kerem, 2026-12-09):** İki senaryo da ölçülecek.
    - `restore-latest`: zorla silme. "Küme kazayla silindi" durumu; operatör kapanırken son WAL'ı kurtarabilir.
    - `restore-latest-crash`: ani çökme. Önce her sunucunun PostgreSQL konteynerindeki bütün süreçler aynı anda donduruluyor (`kill -STOP -1`), sonra zorla siliniyor. Kimse son WAL'ı arşivleyemez.
    - `kill -9` seçilmedi: PID 1'deki instance manager (CNPG) ya da Patroni öldürülen postmaster'ı hemen yeniden başlatır.
  - **Dondurma elle denendi (Percona replica, 2026-12-09):** Pod'da PID 1 `/pause`; konteynerler süreçleri paylaşıyor. `kill -STOP -1` sonrası Patroni ve bütün `postgres` süreçleri `T` (durdurulmuş) durumundaydı. `kill -CONT -1` ile çözüldü.
- **restore-latest-crash, Percona (`20261209-154104`):**
  - 3 sunucu da donduruldu (0,25 s).
  - Kayıp 338 yazma (son 16,9 s). Arşive giden son WAL çökmeden 16,5 s önceydi; çökmeden sonra arşive hiçbir şey gitmedi.
  - Toplam toparlanma 57,6 s.
- **restore-latest, Percona, düzeltilmiş ölçümle (`20261209-155136`):**
  - Kayıp 0. Son WAL yine silmeden 0,7 s sonra arşive gitti; davranış ikinci kez görüldü.
  - Toplam toparlanma (3/3) 65,8 s.
- **restore-latest-crash, CNPG (`20261218-103534`, RAM 24 GB'a çıkarıldıktan sonra):**
  - 3 sunucu da donduruldu (0,27 s). CNPG'de PID 1 (instance manager) donmuyor, PostgreSQL süreçlerinin hepsi donuyor (elle de denendi).
  - Kayıp: 1206 onaylı yazmanın hepsi, tablo da gitti.
  - Zamanlar (UTC): arşive giden son WAL 07:41:31,5; yazmaların başlangıcı ~07:41:40; çökme 07:42:40,0.
  - Toplam toparlanma 100,0 s.
  - Tablo geri gelmediği için yazıcı toparlanmadan sonra da yazamadı. Bu yüzden RTO (yazma) boş; zorla silme koşusunda da böyleydi. Bu koşularda geri dönüş süresi olarak toplam toparlanma (T2) kullanılır.
- **Kurulum:** Elle yapılan yedekleme kurulumu `deploy/backup/setup-backup.ps1`'e taşındı (setup.ps1 adım 4d).
  - Çalışan kümede denendi; hatasız bitti, Secret içerikleri doğru.
  - cert-manager ve plugin, ilk kurulumdaki gibi düz `kubectl apply` ile uygulanıyor. `--server-side` alan sahipliği çakışması verdi.
- **restore-pitr, CNPG (`20261218-104625`):**
  - PITR doğru çalıştı. Hedef 07:53:18,50 UTC'ydi. Hedeften önce onaylanıp gelmeyen yazma 0, hedeften sonra başlayıp gelen 0. Hedeften sonraki 440 onaylı yazmanın gelmemesi beklenen sonuç.
  - Toplam toparlanma 281 s, yazmanın durduğu süre 47 s.
  - **Uzun sürenin nedeni (operatör logu):** Kurulumdan sonra operatör primary'yi yeniden başlattı: "Pod rollout required ... container postgres differs in volume-mounts: element plugins has been removed".
    - Yeni küme yedekten kurulurken pod'a plugin bağlanıyor. Küme tanımında WAL arşivleme olmadığı için operatör bunu kaldırmak istiyor.
    - Yeniden başlatma 07:55:09'dan 07:58:12'ye, yaklaşık 183 s sürdü. Yazıcının açık bağlantısı smart shutdown'u bekletti (CNPG varsayılanı 180 s).
    - Aynı yeniden başlatma önceki CNPG geri yükleme koşularında da vardı ("Primary instance is being restarted without a switchover" aşaması). Orada tablo olmadığı için kısa sürdü.
  - **Düzeltme:** Geri yüklenen CNPG kümesi de artık kendi WAL'ını `<tag>-restored` yoluna arşivliyor (Percona'daki gibi). Üç CNPG geri yükleme denemesi yeniden koşulacak; önceki CNPG geri yükleme süreleri (97 s, 100 s, 281 s) karşılaştırmada kullanılmayacak.
- **CNPG, düzeltmeyle yeniden (2026-12-18):** Geri yüklenen küme kendi WAL'ını arşivliyor. Üç koşuda da primary yeniden başlatılmadı.

  | Koşu | İşlem | Kayıp | Toplam toparlanma (3/3) | Diğer |
  |---|---|---|---|---|
  | `20261218-110028` | restore-pitr | hedeften önce 0 eksik, hedeften sonra 0 fazla (439 bekleniyordu, gelmedi) | 91,1 s | yazma 48,1 s durdu |
  | `20261218-111032` | restore-latest-crash | 1206/1206, tablo da gitti | 87,1 s | |
  | `20261218-112004` | restore-latest | 1222/1222, tablo da gitti | 86,1 s | |

  Önceki CNPG geri yükleme koşuları (`20261209-025923`, `20261218-103534`, `20261218-104625`) yalnız kayıp sayıları için geçerli; süreleri yeniden başlatmayı içeriyor.
- **restore-pitr, Percona:**
  - **1. deneme (2026-12-18, klasör boştu, silindi):** Yeni küme 20 dk hazır olmadı. Doğrulamada kullanıcı Secret'ı bulunamadı hatası. Temizlik kümeyi yeniden kurduğu için ayrıntı kayboldu.
    - Operatör logunda yalnız başta "waiting for cert-manager to issue CA certificate" (8 kez) vardı.
    - Dokümandaki PITR örneği hedefi tırnakla yazıyor: `--target="2025-11-30 15:12:11+03"` ([backups-pitr-cluster-clone](https://docs.percona.com/percona-operator-for-postgresql/3.1.1/backups-pitr-cluster-clone.html), 2026-12-18). Bizde tırnak yoktu; hedef zaman bir boşluk içeriyor.
    - Aynı sayfa: "The new cluster will be restored to the specified point in time and then promoted."
  - **Düzeltme:** Hedef artık tırnaklı.
  - **2. deneme (`20261218-120200`):** Başarılı. Hedeften önce eksik 0, hedeften sonra fazla 0; 424 yazmanın gelmemesi bekleniyordu, gelmedi. Toplam toparlanma 55,1 s, yazma 35,2 s durdu.
  - Başarısızlığın tırnak eksikliğinden olduğu, düzeltmenin işe yaramasına dayanıyor. Asıl hata mesajı görülmedi.
- **Yedek süresi neden ~270 s? (deneme başladı, 2026-12-18):**
  - CNPG: plugin v0.16.0 CRD'si, `ObjectStore` `spec.configuration.data.immediateCheckpoint`: "Control whether the I/O workload for the backup initial checkpoint will be limited, according to the `checkpoint_completion_target` setting ... `false` by default."
  - Percona: pgBackRest `start-fast`, varsayılan `n`: "Otherwise the backup will start after the next regular checkpoint." ([configuration.html](https://pgbackrest.org/configuration.html), 2026-12-18).
  - Motora `--immediate-checkpoint` eklendi (CNPG `immediateCheckpoint: true`, Percona `start-fast=y`). Her operatörde bir hızlı, bir varsayılan koşu yapılacak.
- **Checkpoint denemesi sonuçları (2026-12-18, 50 MB, 1'er koşu): açıklama doğrulandı.**

  | Koşu | Operatör | Başlangıç checkpoint'i | Yedek süresi | Yazma p99 önce → sırasında | En uzun | Hatalı |
  |---|---|---|---|---|---|---|
  | `20261218-121357` | Percona | hızlı (`start-fast=y`) | **36,5 s** | 8,0 → 10,4 ms | 117 ms | 0 |
  | `20261218-121747` | Percona | varsayılan | 266,4 s | 3,4 → 7,2 ms | 135 ms | 0 |
  | `20261218-122831` | CNPG | hızlı (`immediateCheckpoint`) | **3,8 s** | 6,9 → 49,5 ms | 50 ms | 0 |
  | `20261218-123219` | CNPG | varsayılan | 273,2 s | 6,2 → 4,3 ms | 33 ms | 0 |

  - İki operatörde de ~270 s'nin neredeyse tamamı, yedeğin başında checkpoint'in beklenmesi.
  - CNPG'de hızlı yedek de standby'dan (`pg-exp-2`) alındı. "Yedek sırasında" gecikme örneği 3,8 s'lik kısa bir pencereden geliyor.
  - Önceki "açık soru" (yazıcı yokken yedeğin neden 4–8 s sürdüğü) hâlâ açık.
- **Percona zorla silmede neden kayıpsız (2026-12-19, kaynak kod):** PostgreSQL düzgün kapanırken son WAL dosyasını kendisi tamamlayıp arşivliyor: "If archiving is enabled, rotate the last XLOG file so that all the remaining records are archived" ([xlog.c, REL_18_STABLE](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/access/transam/xlog.c)). Zorla silmede tanınan kısa süre buna yetmiş.
  - CNPG'de neden olmadığı hâlâ açık soru.
- **Yazıcı yokken yedek neden 4–8 s sürdü (2026-12-19, açıklama bulundu):** Yayılmış checkpoint her sayfadan sonra en fazla 100 ms bekliyor; yazılacak sayfa azsa birkaç saniyede biter. Kaynak ve ölçüm: `results/dev-manual/NOTES.md`. CNPG/Percona'nın o koşularındaki sayfa sayısı ayrıca kontrol edilmedi.
- **Uyarı (2026-12-19):** Ani çökmedeki kayıp sayıları çökme anına ve 60 s'lik ısınmaya bağlı; CNPG'nin 300 s'lik aralığı bu koşularda görülemez. Ayrıntı: `results/dev-manual/NOTES.md`, "Yöntem sorunu".
