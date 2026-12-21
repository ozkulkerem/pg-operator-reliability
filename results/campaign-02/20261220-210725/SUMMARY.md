# Deney sonucu: cnpg × minor-upgrade-switchover

- Başlangıç: 2026-12-20T21:07:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-3 | 24.449 | **28.421** | 4.019 | 4.019 | 24.732 | 27.108 | 48.474 | 1202 | 20 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-2 | 24.549 | **28.677** | 4.175 | 4.175 | 24.6 | 27.432 | 49.373 | 1216 | 23 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 24.569 | **29.33** | 4.806 | 4.806 | 24.701 | 27.569 | 50.341 | 1222 | 16 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-3 | 25.288 | **29.223** | 3.978 | 3.978 | 25.427 | 28.288 | 51.198 | 1252 | 19 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 25.099 | **29.131** | 4.08 | 4.08 | 25.039 | 27.866 | 50.187 | 1234 | 21 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-3 | 24.349 | **28.44** | 4.139 | 4.139 | 24.198 | 27.036 | 51.125 | 1252 | 22 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-3 | 24.549 | **29.677** | 5.175 | 5.175 | 24.551 | 27.42 | 49.643 | 1202 | 22 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-2 | 25.048 | **29.038** | 4.037 | 4.037 | 24.978 | 27.81 | 50.08 | 1231 | 20 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-3 | 24.375 | **28.195** | 3.865 | 3.865 | 24.183 | 27.052 | 51.235 | 1252 | 17 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-3 | 24.399 | **28.483** | 4.131 | 4.131 | 24.604 | 27.007 | 50.331 | 1236 | 22 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 28.86 ± 0.48 · [28.51, 29.21] · 28.86 · 28.20–29.68
- `outage_window_s`: n=10 · 4.24 ± 0.41 · [3.94, 4.54] · 4.11 · 3.87–5.17
- `max_commit_gap_s`: n=10 · 4.24 ± 0.41 · [3.94, 4.54] · 4.11 · 3.87–5.17
- `primary_switched_s`: n=10 · 27.46 ± 0.43 · [27.15, 27.77] · 27.43 · 27.01–28.29
- `full_recovery_s`: n=10 · 50.20 ± 0.88 · [49.57, 50.83] · 50.26 · 48.47–51.23
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.02 · [1.03, 1.06] · 1.04 · 1.03–1.10

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
