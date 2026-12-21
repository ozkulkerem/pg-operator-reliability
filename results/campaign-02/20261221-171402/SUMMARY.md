# Deney sonucu: percona × restore-pitr

- Başlangıç: 2026-12-21T17:14:21+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-brwn-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-wjjl-0 → pg-exp-instance1-85b7-0 | 0.426 | **42.335** | 41.953 | 41.953 | 42.641 | 42.055 | 62.641 | 2157 | 518 | **433** | 0 | 0 |
| 2 | pg-exp-instance1-qv4p-0 → pg-exp-instance1-85b7-0 | 0.458 | **45.079** | 44.665 | 44.665 | 44.825 | 44.825 | 64.796 | 2171 | 552 | **459** | 0 | 0 |
| 3 | pg-exp-instance1-slst-0 → pg-exp-instance1-85b7-0 | 0.818 | **46.176** | 45.393 | 45.393 | 46.583 | 45.976 | 70.397 | 2264 | 589 | **466** | 0 | 0 |
| 4 | pg-exp-instance1-9hhl-0 → pg-exp-instance1-85b7-0 | 0.595 | **37.784** | 37.235 | 37.235 | 38.102 | 37.5 | 58.057 | 2188 | 449 | **463** | 0 | 0 |
| 5 | pg-exp-instance1-6rdg-0 → pg-exp-instance1-85b7-0 | 0.443 | **43.215** | 42.813 | 42.813 | 43.503 | 43.503 | 66.42 | 2199 | 557 | **431** | 0 | 0 |
| 6 | pg-exp-instance1-2ssd-0 → pg-exp-instance1-85b7-0 | 0.488 | **44.192** | 43.748 | 43.748 | 44.216 | 44.216 | 66.834 | 2224 | 536 | **460** | 0 | 0 |
| 7 | pg-exp-instance1-tkrk-0 → pg-exp-instance1-85b7-0 | 0.819 | **41.958** | 41.18 | 41.18 | 41.886 | 41.886 | 61.65 | 2151 | 546 | **439** | 0 | 0 |
| 8 | pg-exp-instance1-ks6n-0 → pg-exp-instance1-85b7-0 | 0.468 | **44.937** | 44.513 | 44.513 | 45.311 | 44.721 | 70.787 | 2292 | 571 | **460** | 0 | 0 |
| 9 | pg-exp-instance1-ts6q-0 → pg-exp-instance1-85b7-0 | 0.831 | **42.829** | 42.039 | 42.039 | 42.961 | 42.961 | 62.091 | 2172 | 564 | **468** | 0 | 0 |
| 10 | pg-exp-instance1-9sp8-0 → pg-exp-instance1-85b7-0 | 0.493 | **36.761** | 36.314 | 36.314 | 35.921 | 35.921 | 57.679 | 2163 | 391 | **433** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 42.53 ± 3.07 · [40.33, 44.73] · 43.02 · 36.76–46.18
- `outage_window_s`: n=10 · 41.99 ± 3.06 · [39.80, 44.18] · 42.43 · 36.31–45.39
- `max_commit_gap_s`: n=10 · 41.99 ± 3.06 · [39.80, 44.18] · 42.43 · 36.31–45.39
- `primary_switched_s`: n=10 · 42.36 ± 3.25 · [40.03, 44.68] · 43.23 · 35.92–45.98
- `full_recovery_s`: n=10 · 64.14 ± 4.57 · [60.87, 67.40] · 63.72 · 57.68–70.79
- `rpo_lost_count`: n=10 · 451.20 ± 15.19 · [440.34, 462.06] · 459.50 · 431.00–468.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.62 ± 0.50 · [1.26, 1.98] · 2.01 · 1.03–2.02

## Otomatik ön yorum

- **PITR doğru.** Hedef andan önce onaylanıp geri gelmeyen yazma: 0. Hedeften sonra başlayıp geri gelen yazma: 0. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
