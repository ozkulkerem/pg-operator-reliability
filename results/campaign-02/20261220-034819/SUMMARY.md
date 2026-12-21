# Deney sonucu: cnpg × primary-pod-kill

- Başlangıç: 2026-12-20T03:48:47+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 2.129 | **21.633** | 19.549 | 19.549 | 2.858 | 19.575 | 30.635 | 533 | 19 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 2.13 | **20.622** | 18.537 | 18.537 | 2.863 | 19.539 | 30.65 | 555 | 18 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 2.095 | **21.626** | 19.579 | 19.579 | 2.859 | 19.554 | 30.699 | 534 | 19 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 2.094 | **20.589** | 18.542 | 18.542 | 2.847 | 19.561 | 30.608 | 553 | 18 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 2.141 | **19.772** | 17.678 | 17.678 | 2.845 | 19.583 | 30.669 | 573 | 21 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 2.14 | **20.642** | 18.549 | 18.549 | 2.861 | 19.59 | 30.651 | 555 | 18 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 2.093 | **20.591** | 18.543 | 18.543 | 2.851 | 19.613 | 30.702 | 556 | 18 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 2.143 | **21.646** | 19.549 | 19.549 | 2.846 | 19.919 | 30.658 | 536 | 19 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 2.132 | **21.66** | 19.576 | 19.576 | 2.865 | 19.568 | 30.709 | 532 | 19 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 2.143 | **20.621** | 18.523 | 18.523 | 2.866 | 19.598 | 30.7 | 557 | 18 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 20.94 ± 0.66 · [20.47, 21.41] · 20.63 · 19.77–21.66
- `outage_window_s`: n=10 · 18.86 ± 0.66 · [18.39, 19.33] · 18.55 · 17.68–19.58
- `max_commit_gap_s`: n=10 · 18.86 ± 0.66 · [18.39, 19.33] · 18.55 · 17.68–19.58
- `primary_switched_s`: n=10 · 19.61 ± 0.11 · [19.53, 19.69] · 19.58 · 19.54–19.92
- `full_recovery_s`: n=10 · 30.67 ± 0.03 · [30.64, 30.69] · 30.66 · 30.61–30.71
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.01 · [1.03, 1.05] · 1.04 · 1.03–1.06

## Otomatik ön yorum

- **Bekleyişin büyük kısmı primary lease.** Operatör yeni primary adayını medyan 2,9 s'de seçti, aday 19,6 s'de primary oldu. Aradaki ~16,7 s, CNPG'nin primary lease süresiyle (15 s) uyumlu. Eski primary çöktüğü için kirayı bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
