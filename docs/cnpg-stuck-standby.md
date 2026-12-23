# CNPG düğüm dondurmada geride kalan kopya: inceleme (B5)

İnceleme tarihi: 2026-12-23. Veri: `results/campaign-02/20261220-110045` (`cnpg-node-freeze`, 10 koşu), her koşunun `after/` klasöründeki örnek günlükleri ve `operator.log`.

## Ne görüldü

10 koşunun 10'unda yük devretme başarılı oldu (pg-exp-1 → pg-exp-2, ortalama 65 s), veri kaybı olmadı, operatör kümeyi "healthy" bildirdi. Ama donmayan ve terfi etmeyen kopya **pg-exp-3**, yeni birincili hiçbir koşuda izlemedi (`standby_stuck`, T2 yok).

## Zaman çizelgesi (koşu 1, UTC; T0 ≈ 08:01:45.0)

| Zaman | T0'dan | Kaynak | Olay |
|---|---|---|---|
| 08:01:45.0 | 0 | events.csv | pg-exp-1'in düğümü `docker pause` ile donduruldu |
| 08:01:50.33 | +5,3 s | pg-exp-3.log | `FATAL terminating walreceiver due to timeout` |
| 08:01:50.49 | +5,5 s | pg-exp-3.log | Son satır: `invalid record length at 0/13036C98`. Ardından **~10 dakika tek satır yok** |
| 08:02:34.79 | +49,8 s | operator.log | `Failing over`, yeni birincil pg-exp-2 |
| 08:02:55.99 | +71 s | operator.log | `Setting primary label` pg-exp-2 |
| 08:11:45.02 | +600,0 s | events.csv | Düğüm çözüldü |
| 08:11:45.50 | +600,5 s | pg-exp-3.log | `started streaming WAL from primary at 0/13000000 on timeline 31` (eski birincilden) |
| 08:11:46.46 | +601,5 s | pg-exp-3.log | `replication terminated by primary server: End of WAL reached on timeline 31 at 0/150000A0` |
| 08:11:46.75 → | +601,7 s → | pg-exp-3.log | Her 5 s'de: `requested starting point 0/15000000 on timeline 31 is not in this server's history. This server's history forked from timeline 31 at 0/13036C98` |
| 08:12:06.7 | +621,7 s | events.csv | Operatör "Cluster in healthy state", ready 3/3 |
| 08:15:07 | +802 s | events.csv | Deney motoru `standby_stuck pg-exp-3` |

Diğer 9 koşuda da aynı sıra var: WAL alıcısı zaman aşımı → ~10 dakika sessizlik → çözülme anında "not in this server's history" (her koşunun `after/pg-exp-3.log` dosyası).

## Doğrulanmış olgular (kaynak, 2026-12-23)

1. CNPG kopyası birincile **`<küme>-rw` Service adıyla** bağlanır: `buildPrimaryConnInfo(instance.GetClusterName()+"-rw", ...)`. Bağlantı dizesine `tcp_user_timeout='5000'` eklenir; `connect_timeout` ve `keepalives` eklenmez. — https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.30/pkg/management/postgres/instance.go (`GetPrimaryConnInfo`)
2. CNPG varsayılanı `wal_receiver_timeout = '5s'`, `wal_sender_timeout = '5s'`. — https://cloudnative-pg.io/docs/1.30/postgresql_conf/ ve https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.30/pkg/postgres/configuration.go. Koşu 1'de WAL alıcısının T0+5,3 s'de kapanması bununla uyumlu.
3. PostgreSQL, `primary_conninfo` değişirse WAL alıcısını yeniden başlatır ("If this parameter is changed while the WAL receiver process is running, that process is signaled to shut down and expected to restart with the new setting"). — https://www.postgresql.org/docs/18/runtime-config-replication.html. CNPG'de bağlantı dizesi yük devretmede değişmez (hep `-rw`), yani bu yol tetiklenmez.
4. libpq `connect_timeout`: "Zero, negative, or not specified means wait indefinitely." `tcp_user_timeout` yalnız *gönderilmiş ama onaylanmamış* veri için geçerlidir. — https://www.postgresql.org/docs/18/libpq-connect.html
5. Aynı durum CNPG'ye 2026-12-22'de bildirilmiş: **#12286** "[Bug]: A replica's WAL receiver stuck connecting to a frozen former primary outlives the failover, and can diverge onto the old timeline when it thaws" (CNPG 1.31.0, PostgreSQL 17.11, kind 1.37). 2026-12-23 itibarıyla bakımcı yanıtı, etiket ve bağlı PR yok. — https://github.com/cloudnative-pg/cloudnative-pg/issues/12286

## Açıklama (çıkarım; olgu değil)

Kayıtlar ve yukarıdaki olgular şu açıklamayla tutarlı:

1. Dondurmadan 5 s sonra pg-exp-3'ün WAL alıcısı zaman aşımına düşer ve yeniden bağlanmayı dener. Bu anda `pg-exp-rw` hâlâ donmuş pg-exp-1'i gösterir (yük devretme +50 s'de).
2. Yeni bağlantı donmuş sunucuya takılır ve zaman aşımı olmadan bekler. Günlükteki 10 dakikalık sessizlik bunu gösterir: yeni deneme ne başarılı ne başarısız olur.
3. Yük devretmeden sonra Service yeni birincile döner, ama bağlantı dizesi aynı kaldığı için PostgreSQL WAL alıcısını yeniden başlatmaz; operatör de başlatmaz.
4. Düğüm çözülünce bekleyen bağlantı eski birincile tamamlanır. Eski birincil kapanmadan önce zaman çizgisi 31'de çatallanma noktasının (0/13036C98) ötesine WAL yazar (0/150000A0'a kadar) ve pg-exp-3 bunu alır. Kopya artık zaman çizgisi 32'ye geçemez.
5. Pod hazır göründüğü için operatör kümeyi sağlıklı bildirir.

#12286'nın yazarı da aynı açıklamayı verir ve beklemenin nedeni olarak donmuş düğümün çekirdeğinin bağlantıya yanıt vermeyi sürdürmesini gösterir. Bu, yazarın çözümlemesidir. Bu çalışmada bağlantının hangi aşamada (TCP mi, SSL isteği mi) takıldığı ölçülmemiştir.

**Bu çalışmanın katkısı (öneri):** #12286'da kopyanın WAL alıcısı elle yeniden başlatılarak tetikleniyor. Burada hiçbir ek müdahale yok: CNPG'nin varsayılan 5 s `wal_receiver_timeout` değeri, yük devretmeden önce yeniden bağlanmayı kendisi tetikliyor. Sonuç 10 koşunun 10'unda, CNPG 1.30.2 ve PostgreSQL 18.7 ile tekrarlandı.

**Neden Percona ve elle yönetimde yok (çıkarım, doğrulanacak):** Patroni ve elle yönetim betiği yük devretmede kopyanın bağlantı hedefini değiştirir; bu da 3. maddedeki yeniden başlatmayı tetikler. Patroni için bu, belgeden ya da kaynaktan henüz doğrulanmadı.

## Açık sorular

- Bağlantı hangi aşamada bekliyor? (Ölçmek için kümede, düğüm donukken kopyanın ağ ad alanında `ss` çıktısı gerekir.)
- Eski birincil çözüldükten sonra 0/13036C98 → 0/150000A0 arasındaki WAL'ı neden yazıyor (kapanış WAL geçişi mi, `archive_timeout` mu)?
- Patroni kopyaların `primary_conninfo` değerini yük devretmede gerçekten değiştiriyor mu?
- CNPG'nin önerdiği bir ayar (ör. kopya bağlantısına `connect_timeout` eklemek) sorunu giderir mi? 1.30'da `primary_conninfo` sabit parametre olduğu için kullanıcı değiştiremez (https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.30/pkg/management/postgres/configuration.go: `"primary_conninfo": fixedConfigurationParameter`).
