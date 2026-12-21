# Deney sonucu: manual × backup-under-load

- Başlangıç: 2026-12-21T00:12:51+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.195 | None | None | 216.697 | 5646 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.082 | None | None | 217.156 | 5657 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.178 | None | None | 217.378 | 5656 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.244 | None | None | 217.496 | 5659 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.155 | None | None | 217.165 | 5657 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.18 | None | None | 217.518 | 5660 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.18 | None | None | 217.365 | 5658 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.161 | None | None | 217.058 | 5653 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.199 | None | None | 217.166 | 5650 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.164 | None | None | 216.798 | 5644 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.17 ± 0.04 · [0.14, 0.20] · 0.18 · 0.08–0.24
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 217.18 ± 0.28 · [216.98, 217.38] · 217.17 · 216.70–217.52
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.13 ± 0.04 · [0.10, 0.16] · 0.13 · 0.04–0.20

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
