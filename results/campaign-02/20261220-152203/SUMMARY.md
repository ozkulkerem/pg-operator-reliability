# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-20T15:22:31+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-whjr-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 17.499 | **31.152** | 13.698 | 13.698 | 91.029 | 31.126 | 97.685 | 1995 | 272 | **341** | 0 | 0 |
| 2 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 15.5 | **29.144** | 13.692 | 13.692 | 91.411 | 29.372 | 98.569 | 2011 | 272 | **302** | 0 | 0 |
| 3 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 13.05 | **26.373** | 13.369 | 13.369 | 91.865 | 26.466 | 96.305 | 1970 | 266 | **250** | 0 | 0 |
| 4 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 12.8 | **25.771** | 13.018 | 13.018 | 96.334 | 25.904 | 101.931 | 2095 | 259 | **248** | 0 | 0 |
| 5 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 16.3 | **29.544** | 13.292 | 13.292 | 90.6 | 29.753 | 98.41 | 2015 | 264 | **318** | 0 | 0 |
| 6 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 13.15 | **26.673** | 13.569 | 13.569 | 96.733 | 26.636 | 103.464 | 2105 | 270 | **253** | 0 | 0 |
| 7 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 15.5 | **28.871** | 13.418 | 13.418 | 91.715 | 28.928 | 97.936 | 2008 | 267 | **301** | 0 | 0 |
| 8 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 13.65 | **26.522** | 12.919 | 12.919 | 91.679 | 26.647 | 97.622 | 2014 | 257 | **261** | 0 | 0 |
| 9 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 10.95 | **24.523** | 13.62 | 13.62 | 94.129 | 24.557 | 99.838 | 2041 | 271 | **210** | 0 | 0 |
| 10 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 17.3 | **30.225** | 12.972 | 12.972 | 91.527 | 30.527 | 106.046 | 2178 | 258 | **335** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 27.88 ± 2.18 · [26.32, 29.44] · 27.77 · 24.52–31.15
- `outage_window_s`: n=10 · 13.36 ± 0.30 · [13.14, 13.57] · 13.39 · 12.92–13.70
- `max_commit_gap_s`: n=10 · 13.36 ± 0.30 · [13.14, 13.57] · 13.39 · 12.92–13.70
- `primary_switched_s`: n=10 · 27.99 ± 2.22 · [26.41, 29.58] · 27.79 · 24.56–31.13
- `full_recovery_s`: n=10 · 99.78 ± 3.08 · [97.58, 101.98] · 98.49 · 96.31–106.05
- `rpo_lost_count`: n=10 · 281.90 ± 43.45 · [250.82, 312.98] · 281.00 · 210.00–341.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.13 ± 0.14 · [0.03, 0.23] · 0.10 · 0.03–0.49

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 27,8 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 14,6 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 341 kayıt, koşu 2: 302 kayıt, koşu 3: 250 kayıt, koşu 4: 248 kayıt, koşu 5: 318 kayıt, koşu 6: 253 kayıt, koşu 7: 301 kayıt, koşu 8: 261 kayıt, koşu 9: 210 kayıt, koşu 10: 335 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
