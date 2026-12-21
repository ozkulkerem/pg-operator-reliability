# Deney sonucu: manual × minor-upgrade-switchover

- Başlangıç: 2026-12-20T19:26:22+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-2 | 5.0 | **5.969** | 1.015 | 1.015 | 4.96 | 4.96 | 8.222 | 462 | 19 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 6.349 | **7.719** | 1.414 | 1.414 | 6.78 | 8.103 | 9.399 | 478 | 27 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 5.45 | **6.574** | 1.17 | 1.17 | 5.535 | 6.812 | 8.138 | 458 | 22 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 5.95 | **7.376** | 1.471 | 1.471 | 6.141 | 7.416 | 11.359 | 516 | 28 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 5.799 | **7.066** | 1.313 | 1.313 | 6.196 | 7.506 | 8.789 | 468 | 25 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 4.899 | **6.387** | 1.532 | 1.532 | 4.944 | 6.968 | 8.292 | 454 | 29 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 4.849 | **5.975** | 1.174 | 1.174 | 4.918 | 6.197 | 7.473 | 444 | 22 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 4.499 | **5.665** | 1.213 | 1.213 | 4.893 | 6.191 | 7.477 | 444 | 23 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 5.249 | **6.361** | 1.159 | 1.159 | 5.556 | 6.874 | 11.381 | 522 | 22 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 5.149 | **5.863** | 0.761 | 0.761 | 5.564 | 6.216 | 7.516 | 453 | 14 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 6.50 ± 0.69 · [6.00, 6.99] · 6.37 · 5.67–7.72
- `outage_window_s`: n=10 · 1.22 ± 0.23 · [1.06, 1.39] · 1.19 · 0.76–1.53
- `max_commit_gap_s`: n=10 · 1.22 ± 0.23 · [1.06, 1.39] · 1.19 · 0.76–1.53
- `primary_switched_s`: n=10 · 6.72 ± 0.88 · [6.09, 7.36] · 6.84 · 4.96–8.10
- `full_recovery_s`: n=10 · 8.80 ± 1.48 · [7.74, 9.86] · 8.26 · 7.47–11.38
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.03 ± 0.01 · [0.03, 0.04] · 0.03 · 0.01–0.04

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
