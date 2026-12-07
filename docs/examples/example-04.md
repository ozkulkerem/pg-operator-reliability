# Örnek 4 — Chaos Mesh ile arıza: Rapor (ilk koşular)

> Tarih: **2026-12-07** · Hazırlayan: Claude · Ham veri: `results/example-04/`
> **İlk deneme raporu:** her arıza türü için **1 koşu**. Sayılar tezin nihai bulgusu değil; düzeneğin çalıştığını ve ilk gözlemleri gösterir. Saatler yerel saattir (UTC+3); pod günlükleri UTC yazar.

---

## 1. Ne yaptık?
1. **Chaos Mesh v2.8.9** kuruldu: Helm v3.22.2 ile, `deploy/chaos-mesh/values.yaml`. Helm resmî sürümünün SHA-256'sı resmî `.sha256sum` dosyasıyla aynıydı.
   - Kind containerd kullanıyor: `chaosDaemon.runtime=containerd`, `socketPath=/run/containerd/containerd.sock` ([Chaos Mesh Helm kurulum dokümanı](https://github.com/chaos-mesh/website/blob/master/docs/production-installation-using-helm.mdx), 2026-12-07).
   - Bellek için 1 kontrolcü (varsayılan 3), dashboard ve DNS sunucusu kapalı.
2. Deney motoruna **arıza katmanı** eklendi (`backend/pgrel/faults.py`). Ölçüm kodu değişmedi. Üç yeni arıza:

| Arıza | Ne yapar |
|---|---|
| `chaos-pod-kill` | PodChaos `pod-kill`, `gracePeriod: 0`: primary pod'u öldürür |
| `chaos-partition-peers` | NetworkChaos `partition`: primary ↔ standby'lar ve primary ↔ CNPG operatörü kesilir; Kubernetes API açık kalır |
| `chaos-partition-full` | Yukarıdakine ek olarak primary → Kubernetes API (`10.96.0.1`) kesilir |

   - Ağ ayrımlarında **uygulama trafiği kesilmez.** Yazıcı NodePort üzerinden eski primary'ye yazmaya devam edebilir. Split-brain riskini görmek için bu bilinçli bir tercih.
3. Yeni ölçütler: **çift primary yazması** (`split_brain_writes`), **devir öncesi kayıp** (`lost_before_switch`) ve **metriklerde görülen en çok primary** (`metrics_max_primaries`).
4. Panelde 5 arıza türü seçilebiliyor; ağ ayrımı için süre alanı var.

**Bilinen sınır:** Chaos Mesh'in Kubernetes modunda node kapatma yok. Node yeniden başlatma yalnız AWS, GCP gibi bulut ortamlarında var ([Chaos Mesh basic features](https://github.com/chaos-mesh/website/blob/master/docs/basic-features.md), 2026-12-07). Kind'da node kapatma Docker ile yapılacak.

---

## 2. Sonuçlar (1'er koşu)

| Arıza | RTO (yazma) | Kesinti | Primary değişti | Tam toparlanma | RPO kayıp | Çift primary yazması |
|---|---|---|---|---|---|---|
| Chaos Mesh pod öldürme | 20,8 s | 18,6 s | 19,3 s | 31,1 s | **0** | 0 |
| Ağ ayrımı (komşular), 45 s | 0 | yok | değişmedi | 45,1 s (ayrım bitince) | **0** | 0 |
| Ağ ayrımı (tam), 90 s | 204,0 s | 0,12 s | 73,0 s | 222,3 s | **4061** | **2619** |

---

## 3. Gözlemler ve doğrulanmış açıklamalar

### Gözlem 1 — Chaos Mesh pod öldürme = kubectl sert öldürme
RTO 20,8 s; Örnek 1'deki kubectl ile sert öldürmenin aralığında (19,7–21,6 s). Chaos Mesh pod-kill'de `gracePeriod` varsayılanı da 0 ([PodChaos dokümanı](https://github.com/chaos-mesh/website/blob/master/docs/simulate-pod-chaos-on-kubernetes.md)). İki yöntem aynı arızayı veriyor ve Örnek 1 sonuçları Chaos Mesh sonuçlarıyla karşılaştırılabilir.

### Gözlem 2 — Komşu ayrımında failover yok, yazıcı kesinti görmedi
- **Ayrım gerçekten uygulandı:** Standby `pg-exp-3`'ün günlüğünde ayrım başladıktan sonra `terminating walreceiver due to timeout` ve "primary'ye bağlanılamıyor" kayıtları var; ayrım bitince akış yeniden başladı.
- Eski primary'nin günlüğünde 10 saniyede bir `Instance connectivity error - liveness probe succeeding because the API server is reachable` kaydı var.
- **Doğrulanmış açıklama:** CNPG bir primary'yi ancak **iki koşul birlikte** sağlanırsa izole sayar: Kubernetes API'ye ulaşamıyor **ve** hiçbir diğer sunucuya ulaşamıyor ([CNPG instance manager, Primary Isolation](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md), 2026-12-07). API açık olduğu için primary canlı sayıldı ve kirasını tuttu.
- **Dikkat çekici:** Ayrım boyunca CNPG kümeyi "Cluster in healthy state, 3/3 hazır" göstermeye devam etti. Oysa standby'lar ~40 s primary'den kopuktu. Bu sırada primary çökseydi o süredeki yazmalar kaybolabilirdi. Bunu ayrıca ölçmedik.

### Gözlem 3 — Tam ayrımda split-brain ve 4061 kayıp onaylı yazma
Zaman çizelgesi. T0 = 04:22:20; günlük saatleri UTC'den çevrildi:

| T0'a göre | Olay | Kaynak |
|---|---|---|
| +3 s | Eski primary: `liveness probe failing` (API ve komşular yok → izole) | pg-exp-1 günlüğü |
| +12 s | `Failed to renew lease` | pg-exp-1 günlüğü |
| +23 s | `Received termination signal` → `Requesting smart shutdown` | pg-exp-1 günlüğü |
| +55,9 s | Operatör yeni aday seçti (`pg-exp-2`) | Cluster durumu |
| +73,0 s | `pg-exp-2` primary oldu | Cluster durumu, Prometheus |
| +90 s | Ayrım bitti | Chaos Mesh süresi |
| +203,9 s | Eski primary açık bağlantıyı kesti (`AdminShutdown`); yazıcı yeni primary'ye geçti | Yazıcı kaydı |

- Yazıcı 0,9 s ile 203,9 s arasında **eski primary'ye her yazmayı başarıyla** yaptı. Bu yazmaların **hepsi** (4061) kayboldu:
  - **1442 tanesi yeni primary devreye girmeden önce:** standby'lar kopuktu, yazmalar onlara ulaşmadı. PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkron; primary kaybedilirse commit edilmiş ama standby'a ulaşmamış işlemler kaybolur ([PostgreSQL 18, 26.2.8](https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION), 2026-12-07).
  - **2619 tanesi yeni primary devredeyken** (~131 s): iki primary aynı anda yazma kabul etti. Bu, split-brain.
- **Doğrulanmış açıklama:** İzole primary'nin konteyneri smart shutdown ile yeniden başlatılır. Bu yol yeni bağlantıları reddeder ama açık oturumların `.spec.smartShutdownTimeout` (varsayılan 180 s) dolana kadar commit etmesine izin verir. Doküman bunun yazma penceresini *"daralttığını ama kapatmadığını"* söyler ve pencere önemliyse `smartShutdownTimeout: 0` önerir ([CNPG failover, Relationship with the primary isolation check](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md), 2026-12-07). Ölçüm bununla birebir uyumlu: smart shutdown +23 s'de başladı, açık bağlantı +203,9 s'de (≈ 23 + 180) kesildi.

### Gözlem 4 — İzleme split-brain'i göremedi
Prometheus'a göre aynı anda en çok 1 primary vardı. Nedeni: eski primary smart shutdown'a girdiği andan (04:22:43) yeniden başlayana kadar (04:25:53) CNPG metrik toplayıcısı onu ölçemedi (`cnpg_collector_up = 0`). Smart shutdown yeni bağlantıları reddettiği için toplayıcı da bağlanamadı. **Veri kaybını yalnız uygulama tarafındaki ölçüm (yazıcı + doğrulayıcı) yakaladı.** Bu, tezin yöntem seçimi için güçlü bir gerekçe.

### Gözlem 5 — `smartShutdownTimeout: 0` ile tam ayrım (dokümanın önerdiği ayar)
**Ayar ne demek?** CNPG bir PostgreSQL'i kapatırken önce **smart shutdown** ister. PostgreSQL dokümanına göre smart shutdown'da sunucu yeni bağlantıları reddeder ama açık oturumların işlerini normal bitirmesine izin verir. `smartShutdownTimeout` bu bekleyişin en uzun süresidir (varsayılan 180 s). Süre dolunca **fast shutdown** gelir: açık işlemler iptal edilir ve süreçler hemen kapanır ([PostgreSQL 18, Shutting Down the Server](https://www.postgresql.org/docs/18/server-shutdown.html); `kubectl explain cluster.spec.smartShutdownTimeout`, 2026-12-07). Değer **0** ise beklemeden doğrudan fast shutdown yapılır. CNPG dokümanı izole primary için bunu öneriyor.

Deneyde ayar yalnız bu deney için 0 yapıldı ve deney bitince 180'e geri yüklendi (`config.json` → `smart_shutdown_timeout_s: 0`). Ayarı değiştirmek pod'ları yeniden başlatmadı; önceden ayrıca kontrol edildi.

| Tam ayrım, 90 s | smartShutdownTimeout 180 (varsayılan) | smartShutdownTimeout 0 |
|---|---|---|
| Eski primary yazma kabul etmeyi bıraktı | +203,9 s | **+29,9 s** (`Requesting fast shutdown`) |
| Yazıcının gördüğü kesinti | 0,12 s (fark etmedi) | **78,1 s** (hata aldı) |
| Yeni primary devrede | +73,0 s | +105,8 s |
| Kaybolan onaylı yazma | **4061** | **589** |
| — devir öncesi (asenkron replikasyon) | 1442 | 589 |
| — çift primary penceresinde (split-brain) | **2619** | **0** |

**Yorum (1'er koşu, kesin değil):**
- Ayar, split-brain yazmalarını tamamen önledi. Kalan 589 kayıp, ayrım başladıktan sonra eski primary'nin henüz kapanmadığı ~30 s içinde yazılıp standby'lara ulaşmayan yazmalar; bunlar asenkron replikasyonun bedeli.
- **Takas açık:** 180 s'de uygulama hiç hata görmedi ama verisi *sessizce* kayboldu. 0 s'de uygulama ~78 s hata aldı ama kaybolan veri çok daha az ve "kaydedildi" denip kaybolan yazma penceresi çok daha kısa. Bu, "erişilebilirlik mi tutarlılık mı" sorusunun ölçülmüş bir örneği.
- **Açık soru:** Bu koşuda operatör yeni adayı ancak 89. saniyede seçti (180'li koşuda 55,9 s). Neden geciktiği incelenmedi; tekrarlarla bakılmalı.

---

## 4. Ölçüm düzeneği hakkında
| Konu | Durum |
|---|---|
| Chaos nesneleri her koşudan sonra siliniyor; yarım kalan koşudan kalanlar bir sonraki koşunun başında temizleniyor | ✅ |
| Ağ ayrımı "kendiliğinden biten" arıza: deney, ayrım bitip küme sağlıklı olunca bitiyor | ✅ |
| `metrics_max_primaries` güvenilir değil (Gözlem 4) | ⚠️ Yalnız yardımcı bilgi |
| Komşu ayrımı sırasındaki "görünmez" replikasyon kopukluğu ölçülmüyor | Açık soru: standby gecikmesi ayrıca ölçülmeli mi? (CNPG'nin `cnpg_pg_replication_lag` metriği bu sırada 0 gösterdi) |
| Tam ayrımda operatörün adayı neden 55,9. saniyede seçtiği | Açık soru: günlüklerden incelenmedi |

## 5. Sonraki adım önerileri
1. ✅ `smartShutdownTimeout: 0` ile tam ayrım yapıldı (Gözlem 5). Tekrarlarla doğrulanmalı.
2. **Senkron replikasyonla tam ayrım:** devir öncesi kaybın (1442) kaybolup kaybolmadığını görmek için.
3. Node kapatma (Docker ile) ve 10'ar tekrar.
4. Percona ile aynı arızalar. Patroni'nin ayrımdaki davranışıyla karşılaştırma tezin en güçlü kısmı olabilir.
