# Deney sonucu: cnpg × primary-pod-kill

- Başlangıç: 2026-12-07T02:23:16+03:00 · Tekrar: 3 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie'}
- Ayarlar: {'lease_duration_s': 15, 'smart_shutdown_timeout_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pgdeney-2 → pgdeney-1 | 2.099 | **21.622** | 19.568 | 19.568 | 2.905 | 19.898 | 30.761 | 525 | 19 | **0** | 0 | 0 |
| 2 | pgdeney-1 → pgdeney-2 | 2.099 | **21.618** | 19.564 | 19.564 | 2.92 | 19.882 | 30.745 | 524 | 19 | **0** | 0 | 0 |
| 3 | pgdeney-2 → pgdeney-1 | 2.149 | **19.667** | 17.566 | 17.566 | 2.895 | 19.474 | 30.29 | 557 | 18 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=3 · 20.97 ± 1.13 · [18.17, 23.77] · 21.62 · 19.67–21.62
- `outage_window_s`: n=3 · 18.90 ± 1.15 · [16.03, 21.77] · 19.56 · 17.57–19.57
- `max_commit_gap_s`: n=3 · 18.90 ± 1.15 · [16.03, 21.77] · 19.56 · 17.57–19.57
- `primary_switched_s`: n=3 · 19.75 ± 0.24 · [19.15, 20.35] · 19.88 · 19.47–19.90
- `full_recovery_s`: n=3 · 30.60 ± 0.27 · [29.93, 31.26] · 30.75 · 30.29–30.76
- `rpo_lost_count`: n=3 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=3 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=3 · 1.04 ± 0.00 · [1.04, 1.04] · 1.04 · 1.04–1.04

## Otomatik ön yorum

- **Bekleyişin büyük kısmı primary lease.** Operatör yeni primary adayını medyan 2,9 s'de seçti, aday 19,9 s'de primary oldu. Aradaki ~17,0 s, CNPG'nin primary lease süresiyle (15 s) uyumlu. Eski primary çöktüğü için kirayı bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Veri kaybı yok.** 3 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
