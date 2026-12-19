# Elle yönetim (Örnek 3): deneme koşuları

2026-12-19, 1'er koşu. Ön sonuç; kampanya değil. Failover denemelerinde istemci zaman aşımı 2 s.

**Düzenek:** Resmî `postgres:18.7-trixie` imajı, sade StatefulSet (3 sunucu), operatör yok (`deploy/manual/cluster.yaml`). İnsanın adımları `backend/pgrel/runbook.py`.

**Model:** Kesinti = fark etme + müdahaleye başlama + betik. Alarm, yazma kesintisiz olarak fark etme süresi kadar başarısız olunca çalar.

## Failover

| Koşu | Arıza | Fark etme + müdahale | Nöbetçi | Yazma kesintisi | Tam toparlanma | Kayıp |
|---|---|---|---|---|---|---|
| `20261219-171643` | Primary pod öldürme | 30 + 30 s | alarm çalmadı | 2,4 s | 5,8 s | 0 |
| `20261219-171946` | Tam ağ ayrımı 60 s, asenkron | 30 + 30 s | alarm çalmadı | yok | 60,5 s | 0 |
| `20261219-172114` | Tam ağ ayrımı 150 s, senkron | 30 + 30 s | failover, betik 4,9 s | 66,9 s | 196,2 s | 0 |
| `20261219-174646` | Node dondurma 600 s | 30 + 30 s | failover, betik 2,9 s | 63,5 s | 621,8 s | 0 |
| `20261219-175735` | Node dondurma 600 s | 60 + 240 s | failover, betik 2,9 s | 304,3 s | 621,9 s | 0 |

- **Pod öldürme:** StatefulSet aynı pod'u aynı diskle geri getirdi, insan gerekmedi. Koşullar: node ayakta, imaj node'da hazır, veritabanı küçük.
- **Node dondurma:** Kesintiyi neredeyse tamamen iki insan süresi belirliyor. İki profil arasındaki fark 240,8 s; ayarlardaki fark 240 s.
- **Senkron ayrım:** Bağlantı açık kaldı ama yazma takıldı. Yalnız bağlantıya bakan bir gözcü bunu fark etmezdi.
- **Tam toparlanma**, donan node ya da ayrılan pod geri gelene kadar bitemez; bu yüzden arıza süresinden kısa olamaz.

## Sürüm yükseltme (18.6 → 18.7)

| Koşu | Yöntem | En uzun yazma boşluğu | Toplam süre | Kayıp |
|---|---|---|---|---|
| `20261219-171719` | Primary yerinde yeniden başlatılır | 2,6 s | 11,6 s | 0 |
| `20261219-171830` | Önce başka sunucuya geçilir | 0,7 s | 8,3 s | 0 |

## Yedekleme ve geri yükleme (50 MB)

| Koşu | İşlem | Sonuç |
|---|---|---|
| `20261219-172815` | Yük altında yedek | 217,1 s, 35,9 MB (sıkıştırılmış), hatalı yazma 0 |
| `20261219-173417` | Felaket, zorla silme | 1521 yazmanın 19'u kayıp (son 0,9 s); toparlanma 33,0 s |
| `20261219-174030` | Felaket, ani çökme | çökmeden önceki 1204 yazmanın hepsi ve tablo kayıp; toparlanma 32,7 s |
| `20261219-172509` | PITR (hızlı checkpoint) | hedeften önce eksik 0, sonra fazla 0; toparlanma 30,9 s |

- **Yedek süresi checkpoint'ten geliyor:** 217,1 s'nin 213,9 s'si checkpoint (PostgreSQL logu, 2135 sayfa).
  - Kaynak kod: yayılmış checkpoint takvimin önündeyse her sayfadan sonra 100 ms bekliyor ([checkpointer.c, CheckpointWriteDelay](https://github.com/postgres/postgres/blob/REL_18_STABLE/src/backend/postmaster/checkpointer.c)). 2135 × 0,1 s = 213,5 s.
  - Bu, `dev-backup` notlarındaki açık soruyla da uyumlu: yazılacak sayfa azsa yedek birkaç saniyede biter.
- **Zorla silme:** Arşive giden son WAL 14:39:18,70 UTC, silme 14:39:18,11. Bu dosya bir öncekinden tam 60,0 s sonra gitti; yani `archive_timeout` ile kapanmış görünüyor. Kapanışta yazılan son WAL arşive ulaşmadı, kaybolan 0,9 s onun içindeydi. Silme 60 s'lik döngünün başka bir anına denk gelseydi kayıp daha büyük olabilirdi.
- **Ani çökme:** Arşive giden son WAL 14:44:35,0, çökme 14:45:34,5 UTC. Bir sonraki arşivlemeye yaklaşık yarım saniye kala çöktü.

## Yöntem sorunu: ani çökmede kayıp zamanlamaya bağlı
- Temel yedek biterken WAL dosyası kapanıyor ve arşivleme sayacı baştan başlıyor. Isınma da sabit 60 s. Bu yüzden çökme her koşuda döngünün **aynı anına** denk geliyor; tekrar sayısını artırmak bunu düzeltmez.
- Ayrıca ısınma 60 s olduğu için en fazla 60 s'lik yazma kaybolabiliyor. CNPG'nin 300 s'lik arşivleme aralığının etkisi bu deneyde **görülemez**; CNPG ile elle yönetimin ikisi de "hepsi kayıp" çıkıyor.
- Percona'nın 338 kaybı ile elle yönetimin 1204 kaybı da yöntem farkından değil, çökme anından kaynaklanabilir (ikisinde de aralık 60 s).
- **Öneri:** Kampanyada bu senaryoda ısınma her koşuda 300–600 s arasında rastgele seçilsin. Kerem'in kararı bekleniyor.

## Denemelerde öğrenilenler
- `pg_terminate_backend` standby'daki walreceiver'ı sonlandırmadı; standby 60 s'lik zaman aşımını bekledi. Runbook sürece SIGTERM gönderiyor.
- `rclone`, depoda olmayan dosyayı kopyalarken de 0 döndürüyor. Geri yükleme komutu dosyanın varlığını ayrıca denetliyor.

## Eski modelle alınan koşular (karşılaştırmada kullanılmaz)
`20261219-165016`, `165058`, `165155`, `165343`: tek "insan tepki süresi" ile ve yalnız bağlantı kontrolüyle koşuldu.

## Sınırlar
- Runbook, hatasız çalışan ideal bir insanı temsil eder.
- Eski primary'nin ikinci primary olarak geri gelmesine karşı koruma yok; yalnız Service ona yönlendirmiyor.
- İki profilin süreleri varsayımdır.
