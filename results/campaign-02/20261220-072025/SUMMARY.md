# Deney sonucu: manual × node-freeze

- Başlangıç: 2026-12-20T07:20:27+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-1 | 0.219 | **303.718** | 303.545 | 303.545 | 304.504 | 304.504 | 622.018 | 6682 | 163 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-0 | 0.24 | **307.055** | 306.861 | 306.861 | 307.522 | 307.522 | 621.749 | 6611 | 173 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-1 | 0.23 | **306.062** | 305.878 | 305.878 | 306.267 | 306.267 | 622.014 | 6637 | 173 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-0 | 0.191 | **303.867** | 303.722 | 303.722 | 303.881 | 303.881 | 621.689 | 6672 | 168 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-1 | 0.237 | **306.889** | 306.697 | 306.697 | 306.573 | 306.573 | 622.734 | 6634 | 170 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-0 | 0.219 | **306.387** | 306.214 | 306.214 | 306.446 | 306.446 | 621.67 | 6623 | 177 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-1 | 0.22 | **306.101** | 305.926 | 305.926 | 305.837 | 305.837 | 621.582 | 6630 | 175 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-0 | 0.231 | **306.61** | 306.427 | 306.427 | 306.902 | 306.902 | 621.572 | 6619 | 165 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-1 | 0.219 | **305.62** | 305.449 | 305.449 | 305.283 | 305.283 | 621.656 | 6622 | 189 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-0 | 0.188 | **303.942** | 303.799 | 303.799 | 304.207 | 304.207 | 621.95 | 6680 | 196 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 305.63 ± 1.30 · [304.70, 306.55] · 306.08 · 303.72–307.06
- `outage_window_s`: n=10 · 305.45 ± 1.28 · [304.53, 306.37] · 305.90 · 303.55–306.86
- `max_commit_gap_s`: n=10 · 305.45 ± 1.28 · [304.53, 306.37] · 305.90 · 303.55–306.86
- `primary_switched_s`: n=10 · 305.74 ± 1.23 · [304.86, 306.62] · 306.05 · 303.88–307.52
- `full_recovery_s`: n=10 · 621.86 ± 0.35 · [621.61, 622.11] · 621.72 · 621.57–622.73
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Failover'ı nöbetçi (runbook) yaptı.** koşu 1: alarm 60,3 s'de, müdahaleye başlama 240,0 s, betik 2,9 s (promote bitene kadar); koşu 2: alarm 61,5 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 3: alarm 60,4 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 4: alarm 60,4 s'de, müdahaleye başlama 240,0 s, betik 2,9 s (promote bitene kadar); koşu 5: alarm 61,4 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 6: alarm 61,4 s'de, müdahaleye başlama 240,0 s, betik 5,0 s (promote bitene kadar); koşu 7: alarm 60,4 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 8: alarm 61,4 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 9: alarm 60,3 s'de, müdahaleye başlama 240,0 s, betik 4,9 s (promote bitene kadar); koşu 10: alarm 60,4 s'de, müdahaleye başlama 240,0 s, betik 2,9 s (promote bitene kadar).
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
