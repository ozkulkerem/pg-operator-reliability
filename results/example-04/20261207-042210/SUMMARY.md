# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-07T04:22:10+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 203.949 | **204.023** | 0.12 | 0.12 | 55.879 | 72.978 | 222.32 | 4706 | 1 | **4061** | 2619 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 204.02 · 204.02 · 204.02–204.02
- `outage_window_s`: n=1 · 0.12 · 0.12 · 0.12–0.12
- `max_commit_gap_s`: n=1 · 0.12 · 0.12 · 0.12–0.12
- `primary_switched_s`: n=1 · 72.98 · 72.98 · 72.98–72.98
- `full_recovery_s`: n=1 · 222.32 · 222.32 · 222.32–222.32
- `rpo_lost_count`: n=1 · 4061.00 · 4061.00 · 4061.00–4061.00
- `split_brain_writes`: n=1 · 2619.00 · 2619.00 · 2619.00–2619.00
- `longest_attempt_s`: n=1 · 0.06 · 0.06 · 0.06–0.06

## Otomatik ön yorum

- **Split-brain: iki primary aynı anda yazma kabul etti.** Yeni primary devreye girdikten sonra eski primary açık bağlantıdan yazma kabul etmeye devam etti (medyan ~130,9 s); bu yazmalar 'kaydedildi' denmesine rağmen kayboldu: koşu 1: 2619. Dokümana göre izole primary smart shutdown ile yeniden başlatılır; açık oturumlar smartShutdownTimeout (180 s) dolana kadar yazmaya devam edebilir. Doküman bunun yazma penceresini daralttığını ama kapatmadığını söyler ve pencere önemliyse smartShutdownTimeout: 0 önerir. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Ayrım başlar başlamaz yazılanlar da kayboldu.** Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: koşu 1: 1442. PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler standby'a ulaşmadan primary kaybedilirse veri kaybolur. ([kaynak](https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION))
- **İzleme split-brain'i göstermedi.** Prometheus'a göre aynı anda en çok 1 primary vardı, ama yazıcı ölçümü iki primary'nin aynı anda yazma kabul ettiğini gösteriyor. Örnek 4'te nedeni görüldü: eski primary smart shutdown sırasında yeni bağlantıları reddettiği için metrik toplayıcısı onu ölçemedi (cnpg_collector_up = 0). RPO'yu yalnız uygulama tarafı ölçüm yakaladı.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4061 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
