# Deney sonucu: manual × primary-pod-delete-graceful

- Başlangıç: 2026-12-20T05:22:40+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 0.142 | **3.635** | 3.537 | 3.537 | None | None | 5.559 | 420 | 10 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | 0.106 | **2.424** | 2.363 | 2.363 | None | None | 5.672 | 445 | 7 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | 0.111 | **3.393** | 3.328 | 3.328 | None | None | 5.695 | 427 | 6 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | 0.124 | **2.404** | 2.329 | 2.329 | None | None | 5.678 | 446 | 6 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | 0.111 | **3.414** | 3.351 | 3.351 | None | None | 5.67 | 426 | 6 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | 0.087 | **3.417** | 3.377 | 3.377 | None | None | 5.635 | 427 | 7 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | 0.101 | **3.481** | 3.427 | 3.427 | None | None | 5.667 | 424 | 8 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | 0.116 | **2.399** | 2.33 | 2.33 | None | None | 5.714 | 446 | 6 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | 0.125 | **3.365** | 3.286 | 3.286 | None | None | 5.703 | 427 | 5 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | 0.113 | **3.31** | 3.244 | 3.244 | None | None | 5.674 | 429 | 4 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 3.12 ± 0.50 · [2.77, 3.48] · 3.38 · 2.40–3.63
- `outage_window_s`: n=10 · 3.06 ± 0.50 · [2.70, 3.42] · 3.31 · 2.33–3.54
- `max_commit_gap_s`: n=10 · 3.06 ± 0.50 · [2.70, 3.42] · 3.31 · 2.33–3.54
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 5.67 ± 0.04 · [5.64, 5.70] · 5.67 · 5.56–5.71
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.01 ± 0.01 · [2.00, 2.01] · 2.00 · 1.99–2.02

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
