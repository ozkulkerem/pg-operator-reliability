# Deney sonucu: percona × chaos-partition-peers

- Başlangıç: 2026-12-20T14:13:41+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-whjr-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.095 | None | None | 99.522 | 2305 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.062 | None | None | 102.133 | 2357 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.091 | None | None | 102.092 | 2357 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.089 | None | None | 102.521 | 2365 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.09 | None | None | 102.341 | 2362 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.098 | None | None | 102.338 | 2362 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.12 | None | None | 102.112 | 2357 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.124 | None | None | 102.327 | 2360 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.109 | None | None | 102.097 | 2357 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | None | **0.0** | None | 0.127 | None | None | 102.096 | 2356 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.10 ± 0.02 · [0.09, 0.11] · 0.10 · 0.06–0.13
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 101.96 ± 0.87 · [101.34, 102.58] · 102.12 · 99.52–102.52
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.05 ± 0.02 · [0.04, 0.07] · 0.05 · 0.01–0.08

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
