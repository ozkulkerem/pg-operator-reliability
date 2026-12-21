# Deney sonucu: percona × restore-latest-crash

- Başlangıç: 2026-12-21T11:21:03+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-rxvh-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-7cx8-0 → pg-exp-instance1-85b7-0 | 0.313 | **44.855** | 44.588 | 44.588 | 44.822 | 44.822 | 66.033 | 10842 | 570 | **1042** | 0 | 0 |
| 2 | pg-exp-instance1-79lt-0 → pg-exp-instance1-85b7-0 | 0.266 | **37.748** | 37.529 | 37.529 | 37.61 | 37.61 | 59.402 | 7139 | 431 | **616** | 0 | 0 |
| 3 | pg-exp-instance1-t8ns-0 → pg-exp-instance1-85b7-0 | 0.288 | **44.058** | 43.816 | 43.816 | 44.343 | 43.752 | 66.44 | 7617 | 555 | **217** | 0 | 0 |
| 4 | pg-exp-instance1-bwmv-0 → pg-exp-instance1-85b7-0 | 0.274 | **44.139** | 43.909 | 43.909 | 44.133 | 44.133 | 63.98 | 11450 | 534 | **480** | 0 | 0 |
| 5 | pg-exp-instance1-66xp-0 → pg-exp-instance1-85b7-0 | 0.274 | **39.772** | 39.543 | 39.543 | 40.015 | 39.446 | 61.47 | 11066 | 430 | **82** | 0 | 0 |
| 6 | pg-exp-instance1-kjxs-0 → pg-exp-instance1-85b7-0 | 0.253 | **45.907** | 45.699 | 45.699 | 46.015 | 45.453 | 68.422 | 11775 | 550 | **741** | 0 | 0 |
| 7 | pg-exp-instance1-k46d-0 → pg-exp-instance1-85b7-0 | 0.271 | **37.303** | 37.079 | 37.079 | 37.106 | 37.106 | 57.483 | 12227 | 421 | **41** | 0 | 0 |
| 8 | pg-exp-instance1-s8dv-0 → pg-exp-instance1-85b7-0 | 0.302 | **43.048** | 42.791 | 42.791 | 43.118 | 43.118 | 65.836 | 10075 | 532 | **297** | 0 | 0 |
| 9 | pg-exp-instance1-dk7r-0 → pg-exp-instance1-85b7-0 | 0.261 | **44.41** | 44.194 | 44.194 | 44.387 | 44.387 | 64.787 | 8929 | 558 | **311** | 0 | 0 |
| 10 | pg-exp-instance1-fvfz-0 → pg-exp-instance1-85b7-0 | 0.283 | **45.335** | 45.098 | 45.098 | 45.296 | 45.296 | 66.861 | 10594 | 558 | **851** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 42.66 ± 3.18 · [40.38, 44.93] · 44.10 · 37.30–45.91
- `outage_window_s`: n=10 · 42.42 ± 3.18 · [40.15, 44.70] · 43.86 · 37.08–45.70
- `max_commit_gap_s`: n=10 · 42.42 ± 3.18 · [40.15, 44.70] · 43.86 · 37.08–45.70
- `primary_switched_s`: n=10 · 42.51 ± 3.20 · [40.22, 44.80] · 43.94 · 37.11–45.45
- `full_recovery_s`: n=10 · 64.07 ± 3.52 · [61.55, 66.59] · 65.31 · 57.48–68.42
- `rpo_lost_count`: n=10 · 467.80 ± 336.81 · [226.88, 708.72] · 395.50 · 41.00–1042.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.27 ± 0.04 · [2.24, 2.30] · 2.28 · 2.21–2.33

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 1042 kayıt, koşu 2: 616 kayıt, koşu 3: 217 kayıt, koşu 4: 480 kayıt, koşu 5: 82 kayıt, koşu 6: 741 kayıt, koşu 7: 41 kayıt, koşu 8: 297 kayıt, koşu 9: 311 kayıt, koşu 10: 851 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
