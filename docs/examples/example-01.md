# Örnek 1 — CNPG + primary pod öldürme: Rapor

> Tarih: **2026-12-07** · Hazırlayan: Claude · Ham veri: `results/example-01/` (ilk hâli `sonuclar/ornek-01/` idi; `backend/scripts/migrate_example01.py` ile yeni adlara taşındı, bütün metrikler birebir aynı çıktı)
> Bu bir **ilk deneme** raporudur: 3'er tekrar, lokal Kind kümesi. Sayılar tezin nihai bulgusu değil; ölçüm düzeneğinin çalıştığını ve ilk gözlemleri gösterir.

---

## 1. Ne yaptık?
Büyük resmin (`docs/UYGULAMA-PLANI.md`) en küçük hâlini baştan sona çalıştırdık:

1. **Kind kümesi** `pgtez`: 1 kontrol + 3 işçi node (Kubernetes v1.37.0)
2. **CloudNativePG v1.30.2** operatörü (manifestin SHA-256'sı resmî sürüm sayfasındakiyle aynı: `ea4cc355…c68c`)
3. **PostgreSQL 18.7** kümesi `pgdeney`: 1 primary + 2 standby, her biri ayrı node'da, replikasyon CNPG varsayılanı (senkron değil)
4. **Yazıcı** (Python, `psycopg` 3.3.9): bilgisayardan NodePort ile (`127.0.0.1:15432`) her 50 ms'de bir, numaralı tek satır yazdı
5. **Arıza:** primary pod'u silmek, iki türlü:
   - **Sert:** `kubectl delete pod --grace-period=0 --force` (çökme benzeri)
   - **Nazik:** normal `kubectl delete pod` (bakım sırasında pod'un taşınması gibi)
6. Her türden **3 tekrar**. Her koşuda: 10 s ısınma → arıza (T0) → küme yeniden sağlıklı olana kadar izleme (T2) → 5 s daha yazma → doğrulama

---

## 2. Sonuçlar

### Sert öldürme (çökme)
| Koşu | Eski → yeni primary | İlk hata | **RTO (yazma)** | Kesinti penceresi | Yeni primary devrede | Tam toparlanma (T2) | **RPO kayıp** |
|---|---|---|---|---|---|---|---|
| 1 | pgdeney-2 → pgdeney-1 | 2,10 s | **21,62 s** | 19,57 s | 19,90 s | 30,76 s | **0** |
| 2 | pgdeney-1 → pgdeney-2 | 2,10 s | **21,62 s** | 19,56 s | 19,88 s | 30,75 s | **0** |
| 3 | pgdeney-2 → pgdeney-1 | 2,15 s | **19,67 s** | 17,57 s | 19,47 s | 30,29 s | **0** |

Medyan: **RTO ≈ 21,6 s**, kesinti penceresi ≈ 19,6 s, tam toparlanma ≈ 30,8 s, **veri kaybı yok**.

### Nazik silme
| Koşu | Eski → yeni primary | İlk hata | RTO (T0'dan) | **Kesinti penceresi** | Yeni primary devrede | Tam toparlanma (T2) | **RPO kayıp** |
|---|---|---|---|---|---|---|---|
| 1 | pgdeney-1 → pgdeney-2 | 180,6 s | 189,88 s | **9,32 s** | 188,79 s | 200,18 s | **0** |
| 2 | pgdeney-2 → pgdeney-1 | 180,6 s | 182,75 s | **2,20 s** | 182,37 s | 193,69 s | **0** |
| 3 | pgdeney-1 → pgdeney-2 | 180,6 s | 182,71 s | **2,16 s** | 182,24 s | 193,94 s | **0** |

Medyan: **kesinti penceresi ≈ 2,2 s**, ama failover ancak **~182. saniyede** oluyor. Veri kaybı yok.

> **Metrik notu:** "RTO (yazma)" = T1 − T0. "Kesinti penceresi" = ilk hatadan önceki son başarılı yazmadan T1'e kadar geçen süre. Sert öldürmede ikisi birbirine yakın. Nazik silmede çok farklı, çünkü eski primary arızadan sonra da 180 s boyunca yazma kabul etti (aşağıda).

---

## 3. Ne gördük ve neden? (gözlem + doğrulanmış açıklama)

### Gözlem 1 — Sert öldürmede ~17 saniyenin kaynağı: "primary lease"
Zaman çizelgesi (sert, koşu örneği): operatör yeni primary adayını **~3. saniyede** seçiyor (`targetPrimary`), ama aday ancak **~19,5-19,9. saniyede** primary oluyor.

Yeni primary'nin günlüğü aradaki farkı açıklıyor (deneme koşusu, 2026-12-07):
```
23:21:40.655  Acquiring primary lease
23:21:56.696  Acquired primary lease        ← ~16 s bekleme
23:21:56.702  Promoting instance
23:21:57.488  The PostgreSQL instance has been promoted successfully
```
**Doğrulanmış açıklama:** CNPG, aynı anda iki primary olmasın diye bir Kubernetes `Lease` nesnesi kullanıyor. Eski primary kirayı temiz bırakamazsa (çökme), aday *"must observe the lease unchanged for a full `leaseDurationSeconds`"* bekliyor. `leaseDurationSeconds` varsayılanı **15 s** ([CNPG failover dokümanı, release-1.30](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md), 2026-12-07). Kümemizdeki kira nesnesinde de `leaseDurationSeconds: 15` görüldü (`kubectl get lease pgdeney`).

**Benzetme:** Eski müdür odayı terk etmeden yeni müdür kapıyı açamıyor. Eski müdür anahtarı bırakmadan kaybolursa (çökme), yeni müdür 15 saniye "geri gelir mi?" diye bekliyor. Bu bekleme yavaşlık değil, **split-brain'e karşı sigorta**. Tezde RTO'nun önemli bir kısmının bu güvenlik bekleyişinden geldiği gösterilebilir.

### Gözlem 2 — Nazik silmede 180 saniyelik "smart shutdown"
Nazik silmede yazıcı **180 s boyunca eski primary'ye yazmaya devam etti** (her koşuda ~3.600 başarılı yazma). 180,6. saniyede `AdminShutdown: terminating connection due to administrator command` hatası geldi, ardından ~2 s içinde yeni primary devreye girdi.

**Doğrulanmış açıklama:** CNPG pod kapatılırken önce `CHECKPOINT` alıp **smart shutdown** başlatıyor: yeni bağlantıları reddediyor, açık bağlantıların çalışmasına izin veriyor. Bu adım `.spec.smartShutdownTimeout` kadar sürüyor (varsayılan **180 s**). Sonra **fast shutdown** ile açık bağlantıları kesiyor ([CNPG instance manager dokümanı, release-1.30](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md), 2026-12-07).

**Anlamı (yorum):** Bizim yazıcı tek bir bağlantıyı açık tuttuğu için 180 s boyunca kesinti görmedi. Ama bu sürede **yeni bağlantı açmak isteyen** bir uygulama hata alır (dokümana göre smart shutdown yeni bağlantıları reddeder; bunu biz henüz ölçmedik). Yani "nazik" silme, bağlantı havuzu kullanan bir uygulama için 3 dakikalık kısmi kesinti demek olabilir. Bu tezde ayrı bir senaryo olmaya değer.

### Gözlem 3 — Veri kaybı yok
6 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Hata dönüp de tabloya yazılmış "belirsiz" kayıt da yok. **Dikkat:** Bu, asenkron replikasyonun her zaman kayıpsız olduğunu göstermez. Yük çok hafifti (saniyede 20 tek satırlık yazma), standby'lar geride kalmadı. Ağır yük (pgbench) ve ağ arızası senaryolarında farklı çıkabilir.

---

## 4. Ölçüm düzeneği hakkında öğrendiklerimiz
| Konu | Durum |
|---|---|
| NodePort ile ölçüm | ✅ Çalışıyor. Failover sonrası yazıcı yeni primary'ye kendiliğinden ulaştı (servis seçicisini CNPG yönetiyor) |
| T0/T1 aynı saat | ✅ Hepsi aynı Python süreci içinde, `perf_counter` ile ölçülüyor |
| **Kesinti sırasında ölçüm çözünürlüğü ≈ 1 s** | ⚠️ Kesinti sırasında her bağlantı denemesi ~1 s sonra "server closed the connection unexpectedly" ile dönüyor. Bu yüzden T1 en fazla ~1 s geç yakalanabilir. Nedeni henüz incelenmedi (**açık soru**) |
| Sert öldürmede ilk hata ~2,1 s sonra | Pod nesnesi hemen silinse de yazmalar ~2 s daha başarılı oldu. Konteynerin ne zaman durduğu henüz incelenmedi (**açık soru**) |
| T2 çözünürlüğü | `kubectl` ile ~0,3 s aralıkla soruluyor; her çağrı ~0,1-0,4 s sürüyor |
| Nazik koşu 1'deki fark | Kesinti 9,3 s (diğerlerinde ~2,2 s); yeni primary 6,8 s geç devreye girdi. Nedeni incelenmedi (**açık soru**; günlükler `kosu-01/operator.log`) |
| Ölçüm tanımı düzeltildi | İlk sürüm "kesinti penceresi"ni T0'dan önceki son yazmadan hesaplıyordu; nazik silmede yanlış sonuç verdi. Düzeltildi, tüm sonuçlar ham CSV'den yeniden hesaplandı (bugün: `python -m pgrel.recompute`) |

---

## 5. Sonraki adım önerileri
1. **Örnek 2 — Percona:** Aynı iki deneyi Percona operatörüyle yapmak. Patroni'nin kira/kilit mekanizmasıyla CNPG'nin 15 s'lik kirası yan yana konunca güzel bir karşılaştırma olur.
2. **Ölçüm iyileştirmesi (küçük):** ~1 s'lik bağlantı denemesinin nedenini bulup çözünürlüğü artırmak. "Yeni bağlantı açan istemci" ile "açık bağlantıyı kullanan istemci"yi aynı anda ölçmek (Gözlem 2 için).
3. **Tez için not:** İki gözlem (lease bekleyişi, smart shutdown) "iç mimari analizi" bölümüne doğrudan bağlanıyor: ölçülen süre → hangi tasarım kararı → hangi ayar.
