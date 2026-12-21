# Deney sonucu: cnpg × restore-latest

- Başlangıç: 2026-12-21T06:02:52+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 2.262 | **48.157** | 45.941 | 45.941 | None | None | 89.312 | 11275 | 49 | **4559** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 1.049 | **48.065** | 47.062 | 47.062 | None | None | 91.159 | 7579 | 48 | **784** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 1.409 | **49.353** | 47.989 | 47.989 | None | None | 93.04 | 8063 | 68 | **1297** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 1.531 | **49.078** | 47.592 | 47.592 | None | None | 91.678 | 11918 | 62 | **5192** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 1.156 | **49.136** | 48.022 | 48.022 | None | None | 86.56 | 11397 | 69 | **4765** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 1.154 | **47.25** | 46.138 | 46.138 | None | None | 86.221 | 12119 | 72 | **5446** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 1.218 | **47.194** | 46.023 | 46.023 | None | None | 85.728 | 12608 | 69 | **5956** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 1.899 | **49.44** | 47.587 | 47.587 | None | None | 88.517 | 10424 | 60 | **3749** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 1.206 | **48.278** | 47.109 | 47.109 | None | None | 86.92 | 9311 | 70 | **2640** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 1.378 | **49.368** | 48.034 | 48.034 | None | None | 87.779 | 10957 | 71 | **4306** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 48.53 ± 0.86 · [47.91, 49.15] · 48.68 · 47.19–49.44
- `outage_window_s`: n=10 · 47.15 ± 0.84 · [46.55, 47.75] · 47.35 · 45.94–48.03
- `max_commit_gap_s`: n=10 · 47.15 ± 0.84 · [46.55, 47.75] · 47.35 · 45.94–48.03
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 88.69 ± 2.53 · [86.88, 90.50] · 88.15 · 85.73–93.04
- `rpo_lost_count`: n=10 · 3869.40 ± 1754.99 · [2614.04, 5124.76] · 4432.50 · 784.00–5956.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.14 ± 0.31 · [0.91, 1.36] · 1.04 · 1.03–2.03

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4559 kayıt, koşu 2: 784 kayıt, koşu 3: 1297 kayıt, koşu 4: 5192 kayıt, koşu 5: 4765 kayıt, koşu 6: 5446 kayıt, koşu 7: 5956 kayıt, koşu 8: 3749 kayıt, koşu 9: 2640 kayıt, koşu 10: 4306 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
