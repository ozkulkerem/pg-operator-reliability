# Deney sonucu: cnpg × primary-pod-delete-graceful

- Başlangıç: 2026-12-07T02:26:17+03:00 · Tekrar: 3 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie'}
- Ayarlar: {'lease_duration_s': 15, 'smart_shutdown_timeout_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pgdeney-1 → pgdeney-2 | 180.6 | **189.878** | 9.324 | 9.324 | 181.997 | 188.79 | 200.182 | 4120 | 9 | **0** | 0 | 0 |
| 2 | pgdeney-2 → pgdeney-1 | 180.6 | **182.749** | 2.195 | 2.195 | 181.591 | 182.374 | 193.685 | 4131 | 4 | **0** | 0 | 0 |
| 3 | pgdeney-1 → pgdeney-2 | 180.6 | **182.714** | 2.16 | 2.16 | 181.465 | 182.243 | 193.943 | 4138 | 2 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=3 · 185.11 ± 4.13 · [174.86, 195.36] · 182.75 · 182.71–189.88
- `outage_window_s`: n=3 · 4.56 ± 4.13 · [-5.69, 14.81] · 2.19 · 2.16–9.32
- `max_commit_gap_s`: n=3 · 4.56 ± 4.13 · [-5.69, 14.81] · 2.19 · 2.16–9.32
- `primary_switched_s`: n=3 · 184.47 ± 3.74 · [175.17, 193.77] · 182.37 · 182.24–188.79
- `full_recovery_s`: n=3 · 195.94 ± 3.68 · [186.80, 205.08] · 193.94 · 193.69–200.18
- `rpo_lost_count`: n=3 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=3 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=3 · 1.03 ± 0.01 · [1.01, 1.06] · 1.04 · 1.02–1.04

## Otomatik ön yorum

- **Eski primary smart shutdown süresince yazmaya devam etti.** İlk hata medyan 180,6 s'de geldi; bu, smartShutdownTimeout (180 s) ile uyumlu. Smart shutdown yeni bağlantıları reddeder ama açık bağlantıların çalışmasına izin verir; yazıcı tek bağlantıyı açık tuttuğu için bu sürede kesinti görmedi. Yeni bağlantı açmak isteyen bir uygulama ise bu sürede hata alabilir (bu deneyde ölçülmedi). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Veri kaybı yok.** 3 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Aykırı koşu.** Kesinti penceresi medyanın (2,2 s) iki katını aştı: koşu 1 (9,3 s). Nedeni otomatik bilinmiyor; o koşunun olay çizelgesine ve operatör günlüğüne bakılmalı.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
