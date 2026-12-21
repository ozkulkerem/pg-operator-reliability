# Deney sonucu: manual × chaos-partition-full

- Başlangıç: 2026-12-20T14:59:38+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.063 | None | None | 96.392 | 2244 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.056 | None | None | 96.512 | 2246 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.057 | None | None | 96.035 | 2236 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.055 | None | None | 96.047 | 2236 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.056 | None | None | 96.378 | 2243 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.065 | None | None | 96.623 | 2249 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.071 | None | None | 96.198 | 2239 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.077 | None | None | 96.306 | 2242 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.056 | None | None | 96.79 | 2252 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | None | **0.0** | None | 0.054 | None | None | 96.696 | 2250 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.06 ± 0.01 · [0.06, 0.07] · 0.06 · 0.05–0.08
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 96.40 ± 0.26 · [96.21, 96.58] · 96.38 · 96.03–96.79
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.02 ± 0.01 · [0.01, 0.02] · 0.01 · 0.01–0.03

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
