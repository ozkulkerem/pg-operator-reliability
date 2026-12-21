# Deney sonucu: cnpg × restore-latest-crash

- Başlangıç: 2026-12-21T08:41:46+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.23 | **49.493** | 49.309 | 49.309 | None | None | 91.227 | 11236 | 52 | **4529** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 0.27 | **47.288** | 47.065 | 47.065 | None | None | 90.367 | 7559 | 47 | **814** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 0.25 | **48.543** | 48.339 | 48.339 | None | None | 88.449 | 7971 | 51 | **1284** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 0.249 | **49.666** | 49.462 | 49.462 | None | None | 92.847 | 11900 | 54 | **5156** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 0.273 | **50.602** | 50.375 | 50.375 | None | None | 92.511 | 11456 | 52 | **4738** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 0.265 | **43.878** | 43.661 | 43.661 | None | None | 85.553 | 12145 | 43 | **5429** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 0.249 | **47.431** | 47.226 | 47.226 | None | None | 90.758 | 12677 | 51 | **5933** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 0.249 | **49.254** | 49.05 | 49.05 | None | None | 87.056 | 10369 | 48 | **3717** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 0.249 | **49.381** | 49.178 | 49.178 | None | None | 88.809 | 9304 | 50 | **2635** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 0.267 | **47.298** | 47.078 | 47.078 | None | None | 87.753 | 10970 | 50 | **4278** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 48.28 ± 1.92 · [46.91, 49.65] · 48.90 · 43.88–50.60
- `outage_window_s`: n=10 · 48.07 ± 1.92 · [46.70, 49.45] · 48.69 · 43.66–50.38
- `max_commit_gap_s`: n=10 · 48.07 ± 1.92 · [46.70, 49.45] · 48.69 · 43.66–50.38
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 89.53 ± 2.40 · [87.82, 91.25] · 89.59 · 85.55–92.85
- `rpo_lost_count`: n=10 · 3851.30 ± 1740.56 · [2606.26, 5096.34] · 4403.50 · 814.00–5933.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.81 ± 1.24 · [1.92, 3.70] · 2.24 · 2.18–5.22

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4529 kayıt, koşu 2: 814 kayıt, koşu 3: 1284 kayıt, koşu 4: 5156 kayıt, koşu 5: 4738 kayıt, koşu 6: 5429 kayıt, koşu 7: 5933 kayıt, koşu 8: 3717 kayıt, koşu 9: 2635 kayıt, koşu 10: 4278 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
