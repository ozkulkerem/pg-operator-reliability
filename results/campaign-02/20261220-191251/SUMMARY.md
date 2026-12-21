# Deney sonucu: manual × minor-upgrade

- Başlangıç: 2026-12-20T19:12:52+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 4.65 | **7.022** | 2.418 | 2.418 | None | None | 10.782 | 486 | 8 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | 4.099 | **6.549** | 2.495 | 2.495 | None | None | 10.224 | 473 | 9 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | 4.25 | **6.576** | 2.372 | 2.372 | None | None | 10.115 | 473 | 7 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | 4.899 | **7.401** | 2.549 | 2.549 | None | None | 11.351 | 495 | 10 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | 4.699 | **8.27** | 3.614 | 3.614 | None | None | 10.74 | 462 | 11 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | 4.099 | **6.532** | 2.475 | 2.475 | None | None | 10.15 | 472 | 9 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | 5.599 | **8.039** | 2.485 | 2.485 | None | None | 11.518 | 500 | 9 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | 4.499 | **6.837** | 2.385 | 2.385 | None | None | 10.081 | 472 | 7 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | 4.599 | **6.942** | 2.391 | 2.391 | None | None | 10.143 | 473 | 7 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | 4.549 | **6.827** | 2.326 | 2.326 | None | None | 10.118 | 474 | 6 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 7.10 ± 0.62 · [6.66, 7.54] · 6.89 · 6.53–8.27
- `outage_window_s`: n=10 · 2.55 ± 0.38 · [2.28, 2.82] · 2.45 · 2.33–3.61
- `max_commit_gap_s`: n=10 · 2.55 ± 0.38 · [2.28, 2.82] · 2.45 · 2.33–3.61
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 10.52 ± 0.55 · [10.13, 10.91] · 10.19 · 10.08–11.52
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.01 ± 0.01 · [2.01, 2.02] · 2.01 · 2.00–2.02

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
