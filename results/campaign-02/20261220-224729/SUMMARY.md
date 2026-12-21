# Deney sonucu: percona × backup-under-load

- Başlangıç: 2026-12-20T22:47:48+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-dtlt-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-b78t-0 → pg-exp-instance1-b78t-0 | None | **0.0** | None | 0.164 | None | None | 246.024 | 6236 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-mv88-0 → pg-exp-instance1-mv88-0 | None | **0.0** | None | 0.109 | None | None | 266.766 | 6657 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-w89h-0 → pg-exp-instance1-w89h-0 | None | **0.0** | None | 0.111 | None | None | 256.558 | 6448 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-5g6j-0 → pg-exp-instance1-5g6j-0 | None | **0.0** | None | 0.195 | None | None | 262.456 | 6564 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-v5rx-0 → pg-exp-instance1-v5rx-0 | None | **0.0** | None | 0.225 | None | None | 246.119 | 6239 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-gd5f-0 → pg-exp-instance1-gd5f-0 | None | **0.0** | None | 0.177 | None | None | 261.032 | 6536 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-nwm7-0 → pg-exp-instance1-nwm7-0 | None | **0.0** | None | 0.208 | None | None | 246.478 | 6241 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-rlwg-0 → pg-exp-instance1-rlwg-0 | None | **0.0** | None | 0.142 | None | None | 261.656 | 6546 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-qcs8-0 → pg-exp-instance1-qcs8-0 | None | **0.0** | None | 0.084 | None | None | 256.648 | 6451 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-4nrb-0 → pg-exp-instance1-4nrb-0 | None | **0.0** | None | 0.15 | None | None | 261.222 | 6542 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.16 ± 0.05 · [0.12, 0.19] · 0.16 · 0.08–0.23
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 256.50 ± 7.66 · [251.02, 261.98] · 258.84 · 246.02–266.77
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.11 ± 0.05 · [0.08, 0.15] · 0.11 · 0.04–0.18

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
