# Deney sonucu: manual × chaos-pod-kill

- Başlangıç: 2026-12-20T04:07:55+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 0.241 | **2.668** | 2.472 | 2.472 | None | None | 5.778 | 445 | 9 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | 0.269 | **2.557** | 2.331 | 2.331 | None | None | 5.814 | 450 | 6 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | 0.267 | **2.762** | 2.539 | 2.539 | None | None | 5.774 | 444 | 10 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | 0.3 | **3.664** | 3.407 | 3.407 | None | None | 5.815 | 429 | 7 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | 0.269 | **2.647** | 2.423 | 2.423 | None | None | 5.819 | 446 | 8 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | 0.246 | **2.63** | 2.429 | 2.429 | None | None | 5.8 | 447 | 8 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | 0.301 | **2.688** | 2.427 | 2.427 | None | None | 5.827 | 447 | 8 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | 0.265 | **2.597** | 2.377 | 2.377 | None | None | 5.786 | 447 | 7 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | 0.282 | **2.677** | 2.434 | 2.434 | None | None | 5.842 | 448 | 8 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | 0.263 | **2.657** | 2.44 | 2.44 | None | None | 5.8 | 446 | 8 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 2.75 ± 0.32 · [2.52, 2.99] · 2.66 · 2.56–3.66
- `outage_window_s`: n=10 · 2.53 ± 0.31 · [2.30, 2.75] · 2.43 · 2.33–3.41
- `max_commit_gap_s`: n=10 · 2.53 ± 0.31 · [2.30, 2.75] · 2.43 · 2.33–3.41
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 5.81 ± 0.02 · [5.79, 5.82] · 5.81 · 5.77–5.84
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.01 ± 0.00 · [2.01, 2.01] · 2.01 · 2.00–2.02

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
