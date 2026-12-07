# Örnek 2 — Percona Operator for PostgreSQL: ilk koşular ve CNPG ile karşılaştırma

> Tarih: **2026-12-07** · Hazırlayan: Claude · Ham veri: `results/example-02/`
> **İlk deneme raporu:** her arıza türü için **1 koşu**. Farklar 10'ar tekrarla doğrulanmadan tez bulgusu sayılmamalı. Saatler yerel (UTC+3); pod günlükleri UTC yazar.

---

## 1. Ne kurduk?
| | CNPG (Örnek 1, 4) | Percona (bu örnek) |
|---|---|---|
| Operatör | CloudNativePG v1.30.2 | Percona Operator for PostgreSQL **v3.1.1** (yayın 2026-12-01) |
| HA mekanizması | Kendi instance manager'ı + Kubernetes Lease (15 s) | **Patroni 4.1.5**; lider anahtarı Kubernetes API'de, `pg-exp-ha` Endpoints nesnesinin açıklamalarında (`leader`, `ttl: 30`) |
| PostgreSQL | 18.7 | 18.7 (Percona Server for PostgreSQL 18.7.1) |
| Sunucu | 3 (1 primary + 2 standby), her biri ayrı işçi node'da | aynı (zorunlu anti-affinity) |
| Kaynak | 512Mi/250m istek, 1Gi sınır, 1Gi disk | aynı |
| Primary'ye bağlantı | CNPG'nin yönettiği `rw` NodePort servisi | Patroni'nin yönettiği `pg-exp-ha` servisi (Percona dokümanına göre dışarı açılabilen tek servis), NodePort |
| Replikasyon | asenkron (varsayılan) | asenkron (Patroni `synchronous_mode` tanımsız) |

- Kurulum: `deploy/percona/bundle-3.1.1.yaml` (resmî depo, etiket `v3.1.1`; SHA-256 `88fe1f79…3001`), küme `deploy/percona/cluster.yaml`. Alanlar `deploy/cr.yaml` ve `deploy/crd.yaml` (v3.1.1) ile kontrol edildi.
- Ölçümle ilgisi olmadığı ve bellek harcadığı için kapatılanlar: yedekleme (Percona dokümanı tek kullanımlık test kümeleri için uygun görüyor), pgBouncer, PMM, log toplayıcı.
- Operatör CNPG'de olduğu gibi kontrol düzlemi node'unda (`deploy/percona/operator-placement.yaml`).
- **Aynı anda tek küme çalışıyor** (bellek). `python -m pgrel.switch cnpg|percona` biri etkinleşirken diğerini durduruyor (CNPG: hibernation; Percona: `pause`) ve 30432 kapısını devrediyor; veri (PVC) korunuyor. İki yönde de denendi (~35 s), CNPG uyandığında önceki tablo yerindeydi. Panelde "Bu hedefi etkinleştir" düğmesi var.
- Adaptör: `backend/pgrel/targets/percona.py`. Primary = Patroni'nin kaydettiği lider; ek olarak `role=primary` etiketli pod sayısına bakılıyor (birden fazlaysa `multiple`).

**Ön düzeltme:** Chaos Mesh daemon'u kontrol düzleminde çalışmadığı için primary ↔ operatör ayrımının operatör tarafı uygulanamıyor, temizlik takılıyordu. Daemon'a kontrol düzlemi toleransı eklendi ve temizlik her nesneyi ayrı ayrı, beklemeden silecek şekilde sağlamlaştırıldı. Ayrım primary tarafında uygulandığı için o koşunun ölçümü geçerli.

---

## 2. Sonuçlar (1'er koşu) ve CNPG ile karşılaştırma

| Arıza | | Yeni primary devrede | Uygulamanın en uzun commit boşluğu | Kaybolan onaylı yazma |
|---|---|---|---|---|
| **Sert pod öldürme** | CNPG | 19,5–19,9 s (3 koşu) | 17,6–19,6 s | 0 |
| | **Percona** | **2,3 s** | **2,4 s** | 0 |
| **Node dondurma, 60 s** | CNPG | 67,2 s (node çözüldükten sonra) | 60,2 s | 0 |
| | **Percona** | **29,9 s** | 60,3 s (istek askıda) | 0 |
| **Tam ağ ayrımı, 90 s** (varsayılan ayarlar) | CNPG | 73,0 s | 0,1 s (fark etmedi) | **4061** (2619 çift primary) |
| | **Percona** | 34,3 s | 13,2 s | **398** (0 çift primary) |
| **Komşu ayrımı, 45 s** | CNPG | failover yok | 0,05 s | 0 |
| | **Percona** | failover yok | 0,1 s | 0 |

---

## 3. Gözlemler ve doğrulanmış açıklamalar

### Gözlem 1 — Pod öldürmede Percona çok hızlı, çünkü Patroni kilidi bırakıyor
- Yeni primary 2,3 s'de devreye girdi. Yeni primary'nin Patroni günlüğü (02:31:51 UTC): iki standby aynı anda `promoted self to leader by acquiring session lock` için yarıştı; kazanan primary oldu, diğeri `following new leader after trying and failing to obtain lock` dedi. Yani o an lider kilidi **boştu.**
- **Doğrulanmış açıklama:** Patroni'nin kaynak kodu (v4.1.5, `patroni/ha.py`, `shutdown()`): lider kapatılırken, standby'ların son kontrol noktasını aldığını biliyorsa *"we can remove the leader key and allow them to start leader race"* ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py), 2026-12-07). `kubectl delete --grace-period=0 --force` pod nesnesini hemen siler ama konteyner yine kapatma sinyali alır (Örnek 1'de yazmalar ~2 s daha sürmüştü); Patroni bu sinyalle kilidi bırakıyor.
- CNPG'de aynı silmede kira bırakılmadı ve aday 15 s bekledi (Örnek 1, Gözlem 1).
- **Yöntemsel sonuç:** "Pod öldürme" Patroni için gerçek bir çökme değil, düzenli bir devir. **Operatörleri çökmede karşılaştırmak için node dondurma ve ağ ayrımı kullanılmalı.**

### Gözlem 2 — Node dondurmada devir Patroni'nin ttl'si kadar sürdü, ama uygulama yine 60 s bekledi
- Yeni primary 29,9 s'de devreye girdi; Patroni'nin `ttl`'si 30 s. Patroni dokümanı `ttl`'yi *"otomatik failover başlamadan önceki süre"* diye tanımlıyor ([dynamic_configuration.rst](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst), 2026-12-07). Donmuş lider anahtarı yenileyemedi, standby'lar ttl dolunca yarıştı.
- CNPG'de yeni primary 67,2 s'de, node çözüldükten sonra gelmişti (operatör primary'yi +47 s'de sağlıksız saydı, ardından 15 s kira bekleyişi).
- **Ama yazıcı her iki operatörde de ~60 s yazamadı:** tek bir isteği donmuş eski primary'de askıda kaldı ve ancak node çözülünce (hatayla) döndü. Percona'da yeni primary 30. saniyede hazırken bile uygulama bunu bilemedi. **Uygulamanın gördüğü kesinti, istemcinin zaman aşımı yoksa sunucu tarafındaki devirden bağımsız olarak arızanın süresine eşit oluyor.** Bu, "istemci zaman aşımı" parametresiyle ayrıca ölçülmeli.

### Gözlem 3 — Tam ağ ayrımında Percona'da split-brain yazması yok
- Eski primary 20,9 s'de yazma kabul etmeyi bıraktı (yazıcı `AdminShutdown` aldı), yeni primary 34,3 s'de geldi. Yeni primary geldiğinde eski primary artık yazmıyordu: **çift primary yazması 0.**
- Kaybolan 398 yazma, ayrımın ilk 20,9 saniyesinde eski primary'nin onayladığı ama standby'lara ulaşmayan yazmalar (asenkron replikasyon; PostgreSQL dokümanı, Örnek 4).
- **Açıklama (kısmen doğrulanmış):** Patroni dokümanı `retry_timeout` (varsayılan 10 s) için *"bundan kısa DCS ve ağ sorunları lideri indirmez"* diyor. Yani daha uzun bir DCS kopukluğu lideri indirir. Percona'da DCS Kubernetes API olduğu için API'den koparılan lider kendini indirdi. Eski primary'nin günlüğü pod yeniden oluşturulduğu için alınamadı; indirmenin tam anı yalnız yazıcıdan biliniyor (20,9 s). **Açık soru.**
- **CNPG ile fark (varsayılan ayarlar):** CNPG'de izole primary smart shutdown (180 s) boyunca açık bağlantılardan yazma kabul etti, 4061 yazma (2619'u çift primary penceresinde) kayboldu. Percona'da eski primary ~21 s'de durdu. Bu 1'er koşuluk fark, tezin en önemli karşılaştırma adaylarından biri; tekrarlarla doğrulanmalı.
- Ayrım boyunca iki pod birden `role=primary` etiketi taşıdı (olay kaydında `multiple`, 34,3–90,6 s). API'ye ulaşamayan eski primary kendi etiketini güncelleyemedi. Etikete bakan istemciler için olası bir risk; ayrıca incelenmedi.

### Gözlem 4 — Komşu ayrımında iki operatör de aynı
API'ye ulaşabilen primary görevde kaldı, failover olmadı, kayıp yok.

### Gözlem 5 — İstemci zaman aşımı (yeni parametre)
**Ne?** `client_timeout_s`: yazıcı bir yazmayı en fazla bu kadar saniye bekler; süre dolarsa denemeyi "zaman aşımı" hatası sayar, bağlantıyı bırakır ve yeni bağlantıyla dener (`--client-timeout`, panelde "İstemci zaman aşımı"). Boş bırakılınca eskisi gibi zaman aşımı olmayan bir uygulama gibi davranır.
- **Neden böyle uygulandı?** Donmuş sunucuya giden istek cevap beklerken sunucu tarafı zaman aşımı (`statement_timeout`) işe yaramaz. Windows'ta libpq'nun TCP zaman aşımı yok. Soketi kapatma denemesi de bekleyen isteği kesmedi (test: istek ancak 10 s sonra, sunucu cevap verince düştü). Bu yüzden her yazma bir yardımcı thread'de çalışıyor ve süre dolunca bırakılıyor. Bırakılan istek sonradan commit olursa doğrulayıcı onu "belirsiz yazma" olarak raporluyor.

**Sonuç (Percona, node dondurma 60 s, zaman aşımı 2 s, 1 koşu):**

| | Zaman aşımı yok | Zaman aşımı 2 s |
|---|---|---|
| Yeni primary devrede | 29,9 s | 32,2 s |
| Uygulamanın en uzun commit boşluğu | 60,3 s | **32,2 s** |
| En uzun tek deneme | 60,2 s | 2,0 s |
| Kayıp / belirsiz yazma | 0 / 0 | 0 / 0 |

Zaman aşımıyla uygulama, yeni primary gelir gelmez yeniden yazabildi. Uygulamanın gördüğü kesinti hem operatöre hem **istemci ayarına** bağlı; tezde ikisi ayrı raporlanmalı.

### Gözlem 6 — Percona'da senkron replikasyon (Patroni)
**Ayar:** `spec.patroni.dynamicConfiguration`: `synchronous_mode: quorum`, `synchronous_node_count: 1`, `synchronous_mode_strict: true`. Patroni dokümanına göre `synchronous_mode` tek başına, uygun standby yokken primary'nin yazmaya **devam etmesine** izin verir; `synchronous_mode_strict` ise senkron standby gelene kadar yazmaları durdurur ([Patroni replication_modes.rst](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst), 2026-12-07). CNPG'deki `dataDurability: required`'ın karşılığı strict mod; CNPG'de `ANY 1` kullandığımız için Patroni'de de `quorum` seçildi. PostgreSQL'de iki operatörde de aynı satır görüldü: `synchronous_standby_names = ANY 1 (...)`. Pod'lar yeniden başlamadı. Ayar deney sonunda kapatıldı.
- **Gecikme bulgusu:** CR değişikliği Patroni'nin kaydına birkaç saniye sonra geçiyor. Deney motoru artık ayar etkin olana kadar bekliyor; bu koşuda ayar başlangıçta zaten etkindi (kayıt: `quorum, strict`).

**Tam ağ ayrımı (90 s), senkron, 1'er koşu:**

| | CNPG (senkron × smart 180) | Percona (senkron, strict) |
|---|---|---|
| Yeni primary devrede | 210,7 s | **33,8 s** |
| Uygulamanın en uzun commit boşluğu | 215,8 s | **33,1 s** |
| Kaybolan onaylı yazma | 0 | 0 |

- İki operatörde de senkron replikasyon veri kaybını önledi.
- Percona'da kesinti CNPG'nin varsayılan smart shutdown'ındaki gibi uzamadı. CNPG'de eski primary ayrım bitince kirayı geri alıp 180 s tutmuştu (Örnek 4, Gözlem 6). CNPG'de smart shutdown 0 iken kesinti 110,8 s'ydi.

---

## 4. Açık sorular ve sonraki adımlar
1. **10'ar tekrar:** özellikle tam ayrım (CNPG 4061 ↔ Percona 398) ve node dondurma.
2. ✅ İstemci zaman aşımı eklendi (Gözlem 5).
3. ✅ Percona'da senkron replikasyon (Gözlem 6). Kalan: Percona'nın asenkron × senkron karşılaştırması tekrarlarla.
4. Tam ayrımda eski Percona primary'sinin indirme anını günlükten doğrulamak (pod yeniden oluşmadan önce günlüğü kaydetmek).
5. Prometheus'ta Percona PostgreSQL metrikleri yok (PMM kapalı); Grafana'nın rol panelleri yalnız CNPG için dolu.
