# Deney sonucu: manual × restore-latest

- Başlangıç: 2026-12-21T01:10:32+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.144 | **23.126** | 23.029 | 23.029 | None | None | 32.278 | 10590 | 48 | **706** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 0.182 | **23.152** | 23.014 | 23.014 | None | None | 32.533 | 6882 | 49 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 0.15 | **20.952** | 20.85 | 20.85 | None | None | 32.261 | 7403 | 44 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 0.126 | **20.972** | 20.894 | 20.894 | None | None | 33.09 | 11268 | 45 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 0.149 | **21.123** | 21.016 | 21.016 | None | None | 32.574 | 10859 | 47 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 0.178 | **21.183** | 21.049 | 21.049 | None | None | 32.965 | 11546 | 49 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 0.151 | **23.218** | 23.112 | 23.112 | None | None | 32.731 | 12003 | 51 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 0.118 | **21.147** | 21.077 | 21.077 | None | None | 32.278 | 9829 | 48 | **1116** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 0.166 | **23.198** | 23.076 | 23.076 | None | None | 33.046 | 8716 | 49 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 0.176 | **21.132** | 21.001 | 21.001 | None | None | 32.074 | 10380 | 47 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 21.92 ± 1.08 · [21.15, 22.69] · 21.16 · 20.95–23.22
- `outage_window_s`: n=10 · 21.81 ± 1.07 · [21.04, 22.58] · 21.06 · 20.85–23.11
- `max_commit_gap_s`: n=10 · 21.81 ± 1.07 · [21.04, 22.58] · 21.06 · 20.85–23.11
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 32.58 ± 0.36 · [32.32, 32.84] · 32.55 · 32.07–33.09
- `rpo_lost_count`: n=10 · 182.20 ± 396.08 · [-101.12, 465.52] · 0.00 · 0.00–1116.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.03 ± 0.01 · [2.02, 2.03] · 2.02 · 2.02–2.04

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 706 kayıt, koşu 8: 1116 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
