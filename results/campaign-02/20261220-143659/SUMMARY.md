# Deney sonucu: manual × chaos-partition-peers

- Başlangıç: 2026-12-20T14:37:12+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.058 | None | None | 96.394 | 2243 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.053 | None | None | 96.419 | 2244 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.06 | None | None | 96.35 | 2243 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.054 | None | None | 96.265 | 2241 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.053 | None | None | 96.403 | 2244 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.053 | None | None | 96.15 | 2238 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.058 | None | None | 96.517 | 2246 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.06 | None | None | 96.528 | 2246 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.054 | None | None | 96.525 | 2246 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.055 | None | None | 96.386 | 2244 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.06 ± 0.00 · [0.05, 0.06] · 0.05 · 0.05–0.06
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 96.39 ± 0.12 · [96.31, 96.48] · 96.40 · 96.15–96.53
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.01 ± 0.00 · [0.01, 0.01] · 0.01 · 0.01–0.01

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
