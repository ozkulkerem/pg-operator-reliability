# Deney sonucu: cnpg × restore-pitr

- Başlangıç: 2026-12-21T18:51:14+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 1.346 | **49.22** | 47.919 | 47.919 | None | None | 92.095 | 2631 | 67 | **465** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 1.331 | **49.184** | 47.899 | 47.899 | None | None | 89.635 | 2585 | 66 | **465** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 0.946 | **43.873** | 42.972 | 42.972 | None | None | 85.232 | 2592 | 68 | **458** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 1.337 | **41.813** | 40.522 | 40.522 | None | None | 83.781 | 2601 | 58 | **465** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 2.254 | **46.935** | 44.724 | 44.724 | None | None | 90.987 | 2665 | 47 | **484** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 1.574 | **50.175** | 48.647 | 48.647 | None | None | 90.357 | 2581 | 62 | **469** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 1.563 | **45.059** | 43.542 | 43.542 | None | None | 86.556 | 2605 | 59 | **469** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 1.302 | **48.301** | 47.045 | 47.045 | None | None | 94.007 | 2669 | 70 | **464** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 1.395 | **47.071** | 45.723 | 45.723 | None | None | 90.058 | 2632 | 65 | **468** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 2.224 | **48.016** | 45.837 | 45.837 | None | None | 89.728 | 2621 | 47 | **483** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 46.96 ± 2.64 · [45.07, 48.86] · 47.54 · 41.81–50.17
- `outage_window_s`: n=10 · 45.48 ± 2.57 · [43.64, 47.32] · 45.78 · 40.52–48.65
- `max_commit_gap_s`: n=10 · 45.48 ± 2.57 · [43.64, 47.32] · 45.78 · 40.52–48.65
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 89.24 ± 3.15 · [86.99, 91.50] · 89.89 · 83.78–94.01
- `rpo_lost_count`: n=10 · 469.00 ± 8.27 · [463.08, 474.92] · 466.50 · 458.00–484.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.00 · [1.03, 1.04] · 1.03 · 1.03–1.04

## Otomatik ön yorum

- **PITR doğru.** Hedef andan önce onaylanıp geri gelmeyen yazma: 0. Hedeften sonra başlayıp geri gelen yazma: 0. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
