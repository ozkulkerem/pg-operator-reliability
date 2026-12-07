# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-07T08:45:20+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 208.8 | **212.966** | 4.212 | 4.212 | 87.798 | 211.083 | 227.275 | 4763 | 4 | **4168** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 211.7 | **211.792** | 0.139 | 0.749 | 62.906 | 79.603 | 230.435 | 4883 | 1 | **4226** | 2641 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 209.0 | **209.067** | 0.115 | 0.115 | 60.188 | 76.886 | 227.555 | 4851 | 1 | **4164** | 2642 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 211.599 | **211.664** | 0.112 | 0.112 | 62.579 | 79.343 | 230.058 | 4901 | 1 | **4209** | 2645 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 209.249 | **209.342** | 0.14 | 0.243 | 60.617 | 77.316 | 227.728 | 4849 | 1 | **4168** | 2638 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 211.799 | **211.884** | 0.13 | 0.431 | 62.666 | 79.808 | 230.437 | 4873 | 1 | **4220** | 2639 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 209.099 | **209.165** | 0.113 | 0.113 | 59.939 | 77.049 | 227.46 | 4849 | 1 | **4173** | 2641 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 211.749 | **211.815** | 0.114 | 0.218 | 63.006 | 79.77 | 230.442 | 4896 | 1 | **4211** | 2639 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 209.15 | **209.223** | 0.12 | 1.498 | 60.24 | 76.947 | 227.794 | 4812 | 1 | **4164** | 2644 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 211.499 | **211.569** | 0.115 | 1.748 | 62.497 | 79.577 | 230.11 | 4863 | 1 | **4204** | 2638 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 210.85 ± 1.47 · [209.80, 211.90] · 211.62 · 209.07–212.97
- `outage_window_s`: n=10 · 0.53 ± 1.29 · [-0.39, 1.46] · 0.12 · 0.11–4.21
- `max_commit_gap_s`: n=10 · 0.94 ± 1.29 · [0.02, 1.87] · 0.34 · 0.11–4.21
- `primary_switched_s`: n=10 · 91.74 ± 41.95 · [61.73, 121.75] · 79.46 · 76.89–211.08
- `full_recovery_s`: n=10 · 228.93 ± 1.45 · [227.89, 229.97] · 228.93 · 227.28–230.44
- `rpo_lost_count`: n=10 · 4190.70 ± 25.38 · [4172.54, 4208.86] · 4188.50 · 4164.00–4226.00
- `split_brain_writes`: n=10 · 2376.70 ± 835.09 · [1779.35, 2974.05] · 2640.00 · 0.00–2645.00
- `longest_attempt_s`: n=10 · 0.58 ± 0.62 · [0.13, 1.02] · 0.29 · 0.03–1.71

## Otomatik ön yorum

- **Split-brain: iki primary aynı anda yazma kabul etti.** Yeni primary devreye girdikten sonra eski primary açık bağlantıdan yazma kabul etmeye devam etti (medyan ~132,0 s); bu yazmalar 'kaydedildi' denmesine rağmen kayboldu: koşu 2: 2641, koşu 3: 2642, koşu 4: 2645, koşu 5: 2638, koşu 6: 2639, koşu 7: 2641, koşu 8: 2639, koşu 9: 2644, koşu 10: 2638. Dokümana göre izole primary smart shutdown ile yeniden başlatılır; açık oturumlar smartShutdownTimeout (180 s) dolana kadar yazmaya devam edebilir. Doküman bunun yazma penceresini daralttığını ama kapatmadığını söyler ve pencere önemliyse smartShutdownTimeout: 0 önerir. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Ayrım başlar başlamaz yazılanlar da kayboldu.** Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: koşu 1: 4168, koşu 2: 1585, koşu 3: 1522, koşu 4: 1564, koşu 5: 1530, koşu 6: 1581, koşu 7: 1532, koşu 8: 1572, koşu 9: 1520, koşu 10: 1566. PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler standby'a ulaşmadan primary kaybedilirse veri kaybolur. ([kaynak](https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION))
- **İzleme split-brain'i göstermedi.** Prometheus'a göre aynı anda en çok 1 primary vardı, ama yazıcı ölçümü iki primary'nin aynı anda yazma kabul ettiğini gösteriyor. Örnek 4'te nedeni görüldü: eski primary smart shutdown sırasında yeni bağlantıları reddettiği için metrik toplayıcısı onu ölçemedi (cnpg_collector_up = 0). RPO'yu yalnız uygulama tarafı ölçüm yakaladı.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4168 kayıt, koşu 2: 4226 kayıt, koşu 3: 4164 kayıt, koşu 4: 4209 kayıt, koşu 5: 4168 kayıt, koşu 6: 4220 kayıt, koşu 7: 4173 kayıt, koşu 8: 4211 kayıt, koşu 9: 4164 kayıt, koşu 10: 4204 kayıt.
- **Aykırı koşu.** Kesinti penceresi medyanın (0,1 s) iki katını aştı: koşu 1 (4,2 s). Nedeni otomatik bilinmiyor; o koşunun olay çizelgesine ve operatör günlüğüne bakılmalı.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
