# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-07T06:53:56+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-z79l-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 12.75 | **26.226** | 13.522 | 13.522 | 90.807 | 26.41 | 96.579 | 1960 | 269 | **242** | 0 | 0 |
| 2 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 13.299 | **26.727** | 13.472 | 13.472 | 91.187 | 26.972 | 97.534 | 1973 | 268 | **257** | 0 | 0 |
| 3 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 13.199 | **26.529** | 13.375 | 13.375 | 96.872 | 26.456 | 116.685 | 2360 | 266 | **252** | 0 | 0 |
| 4 | pg-exp-instance1-z79l-0 → pg-exp-instance1-vv4t-0 | 13.899 | **27.025** | 13.171 | 13.171 | 91.785 | 27.034 | 97.529 | 1987 | 262 | **269** | 0 | 0 |
| 5 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 13.549 | **26.675** | 13.173 | 13.173 | 92.186 | 26.848 | 101.34 | 2064 | 262 | **263** | 0 | 0 |
| 6 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 19.549 | **32.569** | 13.065 | 13.065 | 91.228 | 32.709 | 96.927 | 1979 | 260 | **382** | 0 | 0 |
| 7 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 19.199 | **32.769** | 13.617 | 13.617 | 91.6 | 32.933 | 98.489 | 1999 | 271 | **371** | 0 | 0 |
| 8 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 18.299 | **31.219** | 12.968 | 12.968 | 91.198 | 31.368 | 98.097 | 2000 | 258 | **358** | 0 | 0 |
| 9 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 17.599 | **30.331** | 12.777 | 12.777 | 96.826 | 30.131 | 105.522 | 2132 | 254 | **343** | 0 | 0 |
| 10 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 18.649 | **32.116** | 13.512 | 13.512 | 92.119 | 32.363 | 99.035 | 2011 | 269 | **364** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 29.22 ± 2.81 · [27.21, 31.23] · 28.68 · 26.23–32.77
- `outage_window_s`: n=10 · 13.27 ± 0.28 · [13.07, 13.46] · 13.27 · 12.78–13.62
- `max_commit_gap_s`: n=10 · 13.27 ± 0.28 · [13.07, 13.46] · 13.27 · 12.78–13.62
- `primary_switched_s`: n=10 · 29.32 ± 2.83 · [27.30, 31.35] · 28.58 · 26.41–32.93
- `full_recovery_s`: n=10 · 100.77 ± 6.19 · [96.35, 105.20] · 98.29 · 96.58–116.69
- `rpo_lost_count`: n=10 · 310.10 ± 57.64 · [268.87, 351.33] · 306.00 · 242.00–382.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.23 ± 0.25 · [0.04, 0.41] · 0.17 · 0.03–0.90

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 28,6 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 15,7 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 242 kayıt, koşu 2: 257 kayıt, koşu 3: 252 kayıt, koşu 4: 269 kayıt, koşu 5: 263 kayıt, koşu 6: 382 kayıt, koşu 7: 371 kayıt, koşu 8: 358 kayıt, koşu 9: 343 kayıt, koşu 10: 364 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
