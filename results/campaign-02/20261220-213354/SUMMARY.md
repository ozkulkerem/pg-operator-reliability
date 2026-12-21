# Deney sonucu: cnpg × backup-under-load

- Başlangıç: 2026-12-20T21:33:55+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-3'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.17 | None | None | 273.527 | 6779 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.074 | None | None | 273.192 | 6774 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.103 | None | None | 272.99 | 6770 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.135 | None | None | 273.019 | 6771 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.136 | None | None | 272.759 | 6765 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.115 | None | None | 272.518 | 6764 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.132 | None | None | 273.481 | 6781 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.075 | None | None | 272.193 | 6755 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.126 | None | None | 273.278 | 6776 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.14 | None | None | 272.932 | 6768 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.12 ± 0.03 · [0.10, 0.14] · 0.13 · 0.07–0.17
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 272.99 ± 0.42 · [272.69, 273.29] · 273.00 · 272.19–273.53
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.07 ± 0.03 · [0.05, 0.10] · 0.08 · 0.03–0.12

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
