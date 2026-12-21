# Deney sonucu: cnpg × chaos-pod-kill

- Başlangıç: 2026-12-20T04:24:32+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 2.24 | **20.748** | 18.553 | 18.553 | 3.028 | 19.754 | 31.296 | 557 | 18 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 2.244 | **20.744** | 18.545 | 18.545 | 3.046 | 19.779 | 30.536 | 543 | 18 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 2.236 | **20.733** | 18.545 | 18.545 | 2.95 | 19.689 | 31.207 | 553 | 18 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 2.244 | **21.76** | 19.565 | 19.565 | 2.929 | 19.639 | 30.74 | 537 | 19 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 2.244 | **19.816** | 17.62 | 17.62 | 3.026 | 19.784 | 31.24 | 585 | 20 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 2.243 | **19.722** | 17.528 | 17.528 | 2.921 | 19.656 | 30.415 | 571 | 17 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 2.234 | **19.695** | 17.508 | 17.508 | 2.954 | 19.642 | 30.417 | 572 | 17 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 2.244 | **20.777** | 18.58 | 18.58 | 2.952 | 19.671 | 30.413 | 550 | 20 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 2.266 | **19.776** | 17.559 | 17.559 | 2.971 | 19.72 | 30.485 | 572 | 19 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 2.238 | **19.843** | 17.653 | 17.653 | 2.936 | 19.683 | 30.444 | 569 | 21 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 20.36 ± 0.69 · [19.87, 20.86] · 20.29 · 19.70–21.76
- `outage_window_s`: n=10 · 18.17 ± 0.69 · [17.67, 18.66] · 18.10 · 17.51–19.57
- `max_commit_gap_s`: n=10 · 18.17 ± 0.69 · [17.67, 18.66] · 18.10 · 17.51–19.57
- `primary_switched_s`: n=10 · 19.70 ± 0.05 · [19.66, 19.74] · 19.69 · 19.64–19.78
- `full_recovery_s`: n=10 · 30.72 ± 0.38 · [30.45, 30.99] · 30.51 · 30.41–31.30
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.01 · [1.03, 1.04] · 1.04 · 1.03–1.05

## Otomatik ön yorum

- **Bekleyişin büyük kısmı primary lease.** Operatör yeni primary adayını medyan 3,0 s'de seçti, aday 19,7 s'de primary oldu. Aradaki ~16,7 s, CNPG'nin primary lease süresiyle (15 s) uyumlu. Eski primary çöktüğü için kirayı bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
