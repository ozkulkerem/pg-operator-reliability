# Deney sonucu: cnpg × primary-pod-kill

- Başlangıç: 2026-12-07T07:40:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 2.149 | **21.675** | 19.574 | 19.574 | 2.959 | 19.725 | 30.472 | 520 | 19 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 2.149 | **21.662** | 19.557 | 19.557 | 2.95 | 19.694 | 31.556 | 542 | 19 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 2.149 | **19.779** | 17.677 | 17.677 | 2.948 | 19.714 | 30.765 | 561 | 21 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 2.149 | **21.648** | 19.544 | 19.544 | 2.951 | 19.711 | 30.339 | 518 | 19 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 2.149 | **19.706** | 17.604 | 17.604 | 2.973 | 19.704 | 30.694 | 564 | 20 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 2.149 | **21.675** | 19.571 | 19.571 | 2.953 | 19.738 | 30.349 | 511 | 19 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 2.149 | **19.789** | 17.686 | 17.686 | 2.975 | 19.747 | 30.797 | 564 | 21 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 2.149 | **20.629** | 18.527 | 18.527 | 2.973 | 20.045 | 31.496 | 559 | 18 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 2.149 | **21.707** | 19.603 | 19.603 | 2.933 | 20.05 | 30.711 | 523 | 20 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 2.149 | **20.64** | 18.537 | 18.537 | 2.932 | 19.649 | 31.581 | 551 | 18 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 20.89 ± 0.89 · [20.26, 21.52] · 21.14 · 19.71–21.71
- `outage_window_s`: n=10 · 18.79 ± 0.88 · [18.16, 19.42] · 19.04 · 17.60–19.60
- `max_commit_gap_s`: n=10 · 18.79 ± 0.88 · [18.16, 19.42] · 19.04 · 17.60–19.60
- `primary_switched_s`: n=10 · 19.78 ± 0.14 · [19.67, 19.88] · 19.72 · 19.65–20.05
- `full_recovery_s`: n=10 · 30.88 ± 0.49 · [30.53, 31.23] · 30.74 · 30.34–31.58
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.01 · [1.03, 1.04] · 1.04 · 1.03–1.05

## Otomatik ön yorum

- **Bekleyişin büyük kısmı primary lease.** Operatör yeni primary adayını medyan 3,0 s'de seçti, aday 19,7 s'de primary oldu. Aradaki ~16,8 s, CNPG'nin primary lease süresiyle (15 s) uyumlu. Eski primary çöktüğü için kirayı bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
