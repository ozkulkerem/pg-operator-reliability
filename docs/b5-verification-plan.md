# B5 doğrulama deneyi: CNPG'de geride kalan kopya

Tasarım tarihi: 2026-12-25. Karar: Kerem (2026-12-25), "doğrulama deneyi yapalım, bir probleme dikkat çekeceğiz". Ön inceleme: `docs/cnpg-stuck-standby.md`.

## Amaç
Kampanyada (`cnpg-node-freeze`, 10/10 koşu) görülen olayın açıklaması şu an kaynak koda ve günlüklere dayanıyor. Bu deney iki açık soruyu ölçerek yanıtlar:

- **S1: Bağlantı hangi aşamada bekliyor?** TCP bağlantısı hiç kurulamıyor mu (SYN-SENT), yoksa kurulup sunucunun yanıtı mı bekleniyor (ESTABLISHED)?
- **S2: Kopyanın takılmasının nedeni WAL alıcısının yük devretmeden sonra yeniden başlamaması mı?** Yük devretmeden hemen sonra WAL alıcısını elle sonlandırınca kopya yeni birincili izliyor ve çözülmede sapma olmuyorsa, açıklamanın 3. adımı (bağlantı bilgisi değişmediği için yeniden başlatma yok) deneyle desteklenmiş olur. Bu, #12286'daki düzeltme önerisini de (birincil değişince WAL alıcısını yeniden başlatmak) sınar.

## Kaynakla doğrulanmış arka plan (2026-12-25)
- PostgreSQL 18'de WAL alıcısı bağlantıyı `libpqsrv_connect_params` ile kurar (`libpqwalreceiver.c`, `libpqrcv_connect`). Bu yardımcı `PQconnectStartParams` sonrasında bir döngüde `WaitLatchOrSocket(MyLatch, WL_EXIT_ON_PM_DEATH | WL_LATCH_SET | io_flag, PQsocket(conn), 0, wait_event_info)` ile bekler. Bayraklarda `WL_TIMEOUT` yok, yani bekleme süresizdir. Bekleme olayı `LibpqwalreceiverConnect`.
  - https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/backend/replication/libpqwalreceiver/libpqwalreceiver.c
  - https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/include/libpq/libpq-be-fe-helpers.h
- libpq belgesi: `connect_timeout`, `PQconnectPoll` kullanılırken dikkate alınmaz (https://www.postgresql.org/docs/18/libpq-connect.html). Dolayısıyla CNPG bağlantı bilgisine `connect_timeout` ekleseydi bile bu bekleme bitmezdi. Bu nedenle ayrı bir "connect_timeout ekle" kolu yok.

## Kollar
Her kol 5 koşu. Senaryo kampanyadakiyle aynı (CNPG 1.30.2, PostgreSQL 18.7, 3 sunucu, eşzamansız, yazma iş yükü açık). Tek fark: dondurma süresi **180 s** (kampanyada 600 s). Kampanyada takılma çözülmeye kadar sürdü; S1 ve S2 için 180 s yetiyor, koşu süresi kısalıyor.

| Kol | Müdahale | Beklenen (açıklama doğruysa) |
|---|---|---|
| **V1: gözlem** | Yok | Kopyanın 5432'ye giden bağlantısı donmuş birincilin IP'sine **ESTABLISHED**, WAL alıcısı `LibpqwalreceiverConnect` bekleme olayında. Çözülmede eski zaman çizgisinden WAL alıp sapıyor (kampanyadaki gibi). |
| **V2: müdahale** | Operatör yeni birincili seçip `-rw` Service'i ona taşıdıktan sonra, kopyada `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE backend_type = 'walreceiver'` | WAL alıcısı yeniden başlar, `-rw` artık yeni birincili gösterdiği için ona bağlanır, yeni zaman çizgisinde akışa geçer. Çözülmede sapma yok, T2'ye ulaşılır. |

## Her saniye toplanacaklar (T0 − 10 s → çözülme + 60 s)
Hepsi `kubectl exec` ile, araç kurmadan:
1. **TCP durumu:** kopya pod'unda `cat /proc/net/tcp`. Uzak port 5432 (0x1538) satırlarının durumu (01 = ESTABLISHED, 02 = SYN_SENT), uzak IP ve tx/rx kuyrukları. Uzak IP, donmuş birincilin pod IP'siyle eşleştirilir.
2. **WAL alıcısı:** kopyada `pg_stat_activity` (`backend_type = 'walreceiver'`: pid, `wait_event`, `backend_start`) ve `pg_stat_wal_receiver` (status, `received_tli`, `sender_host`).
3. **Service:** `<küme>-rw` EndpointSlice'ının gösterdiği pod IP'si.
4. **Operatör:** `Cluster` durumundaki `currentPrimary`, `phase`, hazır sunucu sayısı.
5. Koşu sonunda kampanyadaki kanıtlar: örnek günlükleri, `operator.log`, `pg_stat_replication`.

## Değerlendirme
- **S1:** V1'in 5 koşusunda, WAL alıcısının yeniden bağlanmasından yük devretmeye kadar TCP durumunun ne olduğu. Hepsi ESTABLISHED ise "çekirdek el sıkışmayı tamamlıyor, süreç donuk olduğu için yanıt gelmiyor" açıklaması ölçümle desteklenir; değilse ölçülen durum yazılır.
- **S2:** V2'de sapma olmayan ve T2'ye ulaşan koşu sayısı (5 üzerinden) ile V1'in sapan koşu sayısı karşılaştırılır.
- Sonuç tezde 5.5.1 ve 6.1.4'e "doğrulama deneyi" olarak, Yöntem'e (4.x) kısa bir alt başlık olarak girer; `12-CNPG-12286-Yorum-Taslagi.md`'deki `[...]` yerler doldurulur.

## Uygulama
- Yeni modül: `backend/pgrel/b5_verify.py`. Mevcut parçalar yeniden kullanılır: `DockerNodeFreeze` (`faults.py`), `wait_healthy` (`experiment.py`), `kube.py`, kanıt toplama (`replication.py`).
- Sonuçlar: `results/b5-verify/<zaman>/{v1,v2}/run-NN/` (örnekleme CSV'si, günlükler, özet JSON).
- Gereken ortam: Docker Desktop açık, kind kümesi ve CNPG kurulu (kampanya düzeneği).
- Tahmini süre: koşu başına ~6-7 dk (hazırlık + 180 s dondurma + toparlanma), 10 koşu ~1-1,5 saat.

## Sonuçlar (2026-12-25)

Geçerli veri: `results/b5-verify/20261225-030858-v1` (V1) ve `results/b5-verify/20261225-040810-v2` (V2). Ortam kampanyayla aynı (CNPG 1.30.2, PostgreSQL 18.7). Her kolda 5 koşu, dondurma 180 s.

### Geçersiz sayılan denemeler
Silinmediler; her birinde nedenini anlatan `GECERSIZ.txt` var.
- `20261225-021305-v1`, `20261225-025819-v2`: Örnekleyici eski birincili koşu başlamadan önce kaydediyordu. Ön kontroldeki onarım birincili değiştirdi. Bu yüzden V1'in 2-5. koşularında donmuş pod yoklandı ve örnek aralığı 8 s'ye çıktı; V2'de müdahale arızadan 40 s önce tetiklendi. Düzeltme: eski birincil, arızanın verildiği anda alınıyor.
- `20261225-035720-v2`: `pg_terminate_backend` WAL alıcısını sonlandıramadı. Fonksiyon `f` döndü ve "PID n is not a PostgreSQL backend process" uyarısını verdi. WAL alıcısı bir yardımcı süreç; aynı sonuç sağlıklı bir kopyada da elle denenip görüldü. Düzeltme: sürece kapsayıcı içinden `kill -TERM` gönderiliyor. Sağlıklı kopyada iki kez denendi; ikisinde de WAL alıcısı yeni bir pid ile akışa döndü.

### V1: gözlem (5 koşu)
| Koşu | Yük devretme (s) | -rw yeni birincilde (s) | WAL alıcısı bağlanmayı bekliyor (s) | Takılı | T2 |
|---|---|---|---|---|---|
| 1 | 70,5 | 74,8 | 5,3 → 179,4 | evet | yok |
| 2 | 70,5 | 75,0 | 5,5 → 179,5 | evet | yok |
| 3 | 65,8 | 70,0 | 5,6 → 179,6 | evet | yok |
| 4 | 71,6 | 75,9 | 5,5 → 179,4 | evet | yok |
| 5 | 70,9 | 74,7 | 5,2 → 179,3 | evet | yok |

- **S1 (ölçüldü):** Bütün koşularda, dondurmadan 5,2-5,6 s sonra kopyanın (pg-exp-3) WAL alıcısı `LibpqwalreceiverConnect` bekleme olayına geçti. Çözülmeye (180 s) kadar bu olayda kaldı.
  - Bu sürede kopyanın 5432'ye giden soketleri ESTABLISHED (ya da kapanan eski bağlantı FIN_WAIT2) durumundaydı. SYN_SENT hiç görülmedi; gönderme kuyruğu (tx_queue) en çok 0'dı.
  - Yani TCP bağlantısı kurulmuş ve gönderilen veri karşı çekirdekçe onaylanmıştır, ama donmuş PostgreSQL sürecinden yanıt gelmemiştir.
  - -rw Service'i yeni birincile döndükten (70-76 s) sonra da bekleme sürdü.
- **Sapma:** 5 koşunun hepsinde kopya çözülmede eski birincilden zaman çizgisi 1'de akışa başladı (`started streaming WAL from primary at 0/6000000 on timeline 1`). Ardından 39-40 kez "requested starting point ... is not in this server's history ... forked from timeline 1 at 0/608D9B0" yazdı (koşu 4'te 0/608DA68).

### V2: yük devretmeden sonra WAL alıcısına SIGTERM (5 koşu)
| Koşu | Yük devretme (s) | -rw yeni birincilde (s) | SIGTERM (s) | Bekleme sona erdi (s) | Takılı | T2 (s) | Kayıp |
|---|---|---|---|---|---|---|---|
| 1 | 69,7 | 74,7 | 75,2 | 74,7 | hayır | 194,8 | 0 |
| 2 | 96,5 | 101,0 | 101,5 | 101,0 | hayır | 201,8 | 0 |
| 3 | 93,6 | 98,0 | 98,4 | 98,0 | hayır | 204,5 | 0 |
| 4 | 97,6 | 102,0 | 102,4 | 102,0 | hayır | 192,3 | 0 |
| 5 | 93,9 | 98,0 | 98,4 | 98,0 | hayır | 214,9 | 0 |

"Bekleme sona erdi" sütunu, `LibpqwalreceiverConnect` olayının görüldüğü son örnektir. Örnekler 1 s aralıklı olduğu için SIGTERM'den önceki son örnek görünür.

- **S2 (ölçüldü):** 5 koşunun hepsinde tek bir SIGTERM'den sonra yeni WAL alıcısı yeni birincile bağlandı ve yeni zaman çizgisinde akışa geçti.
  - Koşu 1'de SIGTERM'den 1,6 s sonra `streaming` ve zaman çizgisi 2 görüldü.
  - Koşuların son zaman çizgileri sırasıyla 2-6'dır, çünkü V2'de küme koşular arasında yeniden kurulmadı.
  - Kopya takılmadı, T2'ye 192-215 s'de ulaşıldı (çözülme 180 s'de).
  - V2'de takılma olmadığı için motor koşu sonu günlüklerini (`after/`) kaydetmedi. Sapma olmadığı, motorun `pg_stat_replication` denetiminden (T2) ve örneklerdeki zaman çizgisinden çıkarılmıştır.
- **Yan gözlem (açıklanmadı):** V2'nin 2-5. koşularında yük devretme 94-98 s sürdü; V1'de ve V2'nin 1. koşusunda bu süre 66-72 s'ydi. Fark, V1'de her koşudan önce takılan kopyanın onarılmasıyla (V2'de onarım yok) ya da donan düğümün değişmesiyle (koşu 2 ve 4'te eski birincil pg-exp-2) ilgili olabilir. Doğrulanmadı.

### Sonuç
- Kopya, yük devretmeden önce açtığı bağlantıda süresiz bekler. Bağlantı TCP düzeyinde kurulmuştur, ama donmuş sunucudan yanıt gelmez.
- Yük devretmeden sonra bu bekleyişi kesen bir mekanizma yoktur. WAL alıcısı bir kez yeniden başlatılınca sorun 5 koşunun 5'inde ortadan kalkar.
- Bu, #12286'da önerilen düzeltmeyi (birincil değişince yeni birincilden akış almayan WAL alıcısını yeniden başlatmak) deneyle destekler.
