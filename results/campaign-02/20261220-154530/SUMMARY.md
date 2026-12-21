# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-20T15:45:59+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 203.0 | **203.067** | 0.115 | 0.115 | 54.244 | 70.674 | 221.604 | 4740 | 1 | **4052** | 2646 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 205.1 | **205.165** | 0.112 | 0.112 | 56.131 | 72.926 | 223.704 | 4782 | 1 | **4080** | 2643 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 204.05 | **204.124** | 0.119 | 0.3 | 55.09 | 72.082 | 222.673 | 4757 | 1 | **4073** | 2639 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 205.176 | **205.254** | 0.123 | 0.269 | 56.422 | 73.29 | 223.661 | 4775 | 1 | **4094** | 2636 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 204.018 | **204.091** | 0.119 | 0.286 | 54.994 | 71.841 | 222.512 | 4751 | 1 | **4055** | 2643 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 205.32 | **205.39** | 0.116 | 0.315 | 56.224 | 73.112 | 223.896 | 4778 | 1 | **4083** | 2643 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 204.021 | **204.099** | 0.124 | 0.163 | 55.035 | 71.85 | 222.681 | 4760 | 1 | **4058** | 2642 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 214.965 | **215.037** | 0.117 | 0.303 | 66.159 | 83.234 | 233.677 | 4973 | 1 | **4231** | 2633 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 203.979 | **204.057** | 0.124 | 0.247 | 55.144 | 72.032 | 222.488 | 4748 | 1 | **4069** | 2638 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 205.281 | **205.352** | 0.116 | 0.499 | 56.166 | 73.36 | 223.811 | 4775 | 1 | **4097** | 2637 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 205.56 ± 3.42 · [203.12, 208.01] · 204.64 · 203.07–215.04
- `outage_window_s`: n=10 · 0.12 ± 0.00 · [0.12, 0.12] · 0.12 · 0.11–0.12
- `max_commit_gap_s`: n=10 · 0.26 ± 0.11 · [0.18, 0.34] · 0.28 · 0.11–0.50
- `primary_switched_s`: n=10 · 73.44 ± 3.54 · [70.91, 75.97] · 72.50 · 70.67–83.23
- `full_recovery_s`: n=10 · 224.07 ± 3.46 · [221.60, 226.54] · 223.17 · 221.60–233.68
- `rpo_lost_count`: n=10 · 4089.20 ± 52.19 · [4051.87, 4126.53] · 4076.50 · 4052.00–4231.00
- `split_brain_writes`: n=10 · 2640.00 ± 4.03 · [2637.12, 2642.88] · 2640.50 · 2633.00–2646.00
- `longest_attempt_s`: n=10 · 0.21 ± 0.13 · [0.12, 0.30] · 0.23 · 0.02–0.46

## Otomatik ön yorum

- **Split-brain: iki primary aynı anda yazma kabul etti.** Yeni primary devreye girdikten sonra eski primary açık bağlantıdan yazma kabul etmeye devam etti (medyan ~132,0 s); bu yazmalar 'kaydedildi' denmesine rağmen kayboldu: koşu 1: 2646, koşu 2: 2643, koşu 3: 2639, koşu 4: 2636, koşu 5: 2643, koşu 6: 2643, koşu 7: 2642, koşu 8: 2633, koşu 9: 2638, koşu 10: 2637. Dokümana göre izole primary smart shutdown ile yeniden başlatılır; açık oturumlar smartShutdownTimeout (180 s) dolana kadar yazmaya devam edebilir. Doküman bunun yazma penceresini daralttığını ama kapatmadığını söyler ve pencere önemliyse smartShutdownTimeout: 0 önerir. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Ayrım başlar başlamaz yazılanlar da kayboldu.** Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: koşu 1: 1406, koşu 2: 1437, koşu 3: 1434, koşu 4: 1458, koşu 5: 1412, koşu 6: 1440, koşu 7: 1416, koşu 8: 1598, koşu 9: 1431, koşu 10: 1460. PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler standby'a ulaşmadan primary kaybedilirse veri kaybolur. ([kaynak](https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION))
- **İzleme split-brain'i göstermedi.** Prometheus'a göre aynı anda en çok 1 primary vardı, ama yazıcı ölçümü iki primary'nin aynı anda yazma kabul ettiğini gösteriyor. Örnek 4'te nedeni görüldü: eski primary smart shutdown sırasında yeni bağlantıları reddettiği için metrik toplayıcısı onu ölçemedi (cnpg_collector_up = 0). RPO'yu yalnız uygulama tarafı ölçüm yakaladı.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4052 kayıt, koşu 2: 4080 kayıt, koşu 3: 4073 kayıt, koşu 4: 4094 kayıt, koşu 5: 4055 kayıt, koşu 6: 4083 kayıt, koşu 7: 4058 kayıt, koşu 8: 4231 kayıt, koşu 9: 4069 kayıt, koşu 10: 4097 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
