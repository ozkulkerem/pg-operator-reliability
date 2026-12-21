# Deney sonucu: manual × node-freeze

- Başlangıç: 2026-12-20T05:30:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-1 | 0.221 | **63.442** | 63.27 | 63.27 | 64.198 | 64.198 | 622.724 | 11504 | 31 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-0 | 0.24 | **63.47** | 63.276 | 63.276 | 63.236 | 63.236 | 621.879 | 11485 | 33 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-1 | 0.24 | **65.629** | 65.435 | 65.435 | 65.276 | 65.276 | 621.76 | 11439 | 35 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-0 | 0.24 | **65.635** | 65.443 | 65.443 | 65.709 | 65.709 | 621.717 | 11438 | 36 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-1 | 0.217 | **63.46** | 63.289 | 63.289 | 64.262 | 64.262 | 622.593 | 11500 | 32 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-0 | 0.188 | **64.48** | 64.336 | 64.336 | 64.231 | 64.231 | 621.81 | 11463 | 34 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-1 | 0.189 | **65.497** | 65.353 | 65.353 | 66.149 | 66.149 | 621.855 | 11443 | 34 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-0 | 0.217 | **63.493** | 63.321 | 63.321 | 64.137 | 64.137 | 621.896 | 11484 | 35 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-1 | 0.227 | **63.543** | 63.363 | 63.363 | 64.192 | 64.192 | 622.981 | 11505 | 34 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-0 | 0.19 | **65.403** | 65.258 | 65.258 | 65.878 | 65.878 | 622.732 | 11462 | 33 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 64.41 ± 1.03 · [63.67, 65.14] · 64.01 · 63.44–65.64
- `outage_window_s`: n=10 · 64.23 ± 1.03 · [63.50, 64.97] · 63.85 · 63.27–65.44
- `max_commit_gap_s`: n=10 · 64.23 ± 1.03 · [63.50, 64.97] · 63.85 · 63.27–65.44
- `primary_switched_s`: n=10 · 64.73 ± 0.96 · [64.04, 65.41] · 64.25 · 63.24–66.15
- `full_recovery_s`: n=10 · 622.19 ± 0.50 · [621.84, 622.55] · 621.89 · 621.72–622.98
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Failover'ı nöbetçi (runbook) yaptı.** koşu 1: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 2,9 s (promote bitene kadar); koşu 2: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 3,0 s (promote bitene kadar); koşu 3: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 4: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 5: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 2,9 s (promote bitene kadar); koşu 6: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 3,9 s (promote bitene kadar); koşu 7: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 8: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 2,9 s (promote bitene kadar); koşu 9: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 2,9 s (promote bitene kadar); koşu 10: alarm 30,3 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar).
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
