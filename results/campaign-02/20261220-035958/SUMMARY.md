# Deney sonucu: manual × primary-pod-kill

- Başlangıç: 2026-12-20T04:00:09+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 0.127 | **2.494** | 2.412 | 2.412 | None | None | 5.683 | 445 | 8 | **0** | 0 | 0 |
| 2 | pg-exp-0 → pg-exp-0 | 0.111 | **2.442** | 2.377 | 2.377 | None | None | 5.705 | 446 | 7 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-0 | 0.125 | **2.453** | 2.373 | 2.373 | None | None | 5.714 | 446 | 7 | **0** | 0 | 0 |
| 4 | pg-exp-0 → pg-exp-0 | 0.116 | **2.491** | 2.421 | 2.421 | None | None | 5.744 | 445 | 8 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-0 | 0.141 | **2.53** | 2.434 | 2.434 | None | None | 5.403 | 439 | 8 | **0** | 0 | 0 |
| 6 | pg-exp-0 → pg-exp-0 | 0.107 | **2.494** | 2.432 | 2.432 | None | None | 5.73 | 445 | 8 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-0 | 0.097 | **2.471** | 2.42 | 2.42 | None | None | 5.717 | 445 | 8 | **0** | 0 | 0 |
| 8 | pg-exp-0 → pg-exp-0 | 0.117 | **2.445** | 2.374 | 2.374 | None | None | 5.719 | 446 | 7 | **0** | 0 | 0 |
| 9 | pg-exp-0 → pg-exp-0 | 0.105 | **2.539** | 2.48 | 2.48 | None | None | 5.653 | 441 | 9 | **0** | 0 | 0 |
| 10 | pg-exp-0 → pg-exp-0 | 0.144 | **2.508** | 2.409 | 2.409 | None | None | 5.77 | 446 | 8 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 2.49 ± 0.03 · [2.46, 2.51] · 2.49 · 2.44–2.54
- `outage_window_s`: n=10 · 2.41 ± 0.03 · [2.39, 2.44] · 2.42 · 2.37–2.48
- `max_commit_gap_s`: n=10 · 2.41 ± 0.03 · [2.39, 2.44] · 2.42 · 2.37–2.48
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 5.68 ± 0.10 · [5.61, 5.76] · 5.72 · 5.40–5.77
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.00 ± 0.01 · [2.00, 2.01] · 2.00 · 1.99–2.02

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
