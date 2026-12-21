# Deney sonucu: percona × restore-latest

- Başlangıç: 2026-12-21T03:20:23+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-m6bj-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-zzdg-0 → pg-exp-instance1-85b7-0 | 0.595 | **43.291** | 42.742 | 42.742 | 43.408 | 43.408 | 62.47 | 10808 | 538 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-zhcs-0 → pg-exp-instance1-85b7-0 | 0.845 | **41.619** | 40.818 | 40.818 | 41.362 | 41.362 | 61.493 | 7120 | 499 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-6hb6-0 → pg-exp-instance1-85b7-0 | 0.349 | **38.336** | 38.031 | 38.031 | 38.526 | 37.97 | 59.844 | 7608 | 464 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-zdld-0 → pg-exp-instance1-85b7-0 | 0.849 | **41.658** | 40.855 | 40.855 | 42.013 | 42.013 | 63.377 | 11499 | 542 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-7hm5-0 → pg-exp-instance1-85b7-0 | 1.249 | **43.13** | 41.926 | 41.926 | 43.453 | 43.453 | 65.003 | 11093 | 564 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-pw2b-0 → pg-exp-instance1-85b7-0 | 0.632 | **36.85** | 36.266 | 36.266 | 37.071 | 37.071 | 56.628 | 11733 | 450 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-t4tk-0 → pg-exp-instance1-85b7-0 | 0.586 | **42.948** | 42.41 | 42.41 | 43.109 | 43.109 | 64.397 | 12256 | 571 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-hk9w-0 → pg-exp-instance1-85b7-0 | 0.552 | **43.761** | 43.253 | 43.253 | 43.901 | 43.901 | 63.09 | 10011 | 549 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-pxfh-0 → pg-exp-instance1-85b7-0 | 0.599 | **44.497** | 43.944 | 43.944 | 44.283 | 44.283 | 65.707 | 8957 | 560 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-57rx-0 → pg-exp-instance1-85b7-0 | 0.607 | **38.12** | 37.552 | 37.552 | 38.36 | 38.36 | 57.865 | 10575 | 434 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 41.42 ± 2.69 · [39.50, 43.34] · 42.30 · 36.85–44.50
- `outage_window_s`: n=10 · 40.78 ± 2.63 · [38.90, 42.66] · 41.39 · 36.27–43.94
- `max_commit_gap_s`: n=10 · 40.78 ± 2.63 · [38.90, 42.66] · 41.39 · 36.27–43.94
- `primary_switched_s`: n=10 · 41.49 ± 2.70 · [39.56, 43.43] · 42.56 · 37.07–44.28
- `full_recovery_s`: n=10 · 61.99 ± 3.03 · [59.82, 64.16] · 62.78 · 56.63–65.71
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.33 ± 0.47 · [0.99, 1.67] · 1.04 · 1.03–2.03

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
