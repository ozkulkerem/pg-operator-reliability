# Deney sonucu: cnpg × primary-pod-kill

- Başlangıç: 2026-12-07T05:52:18+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-1 | 2.24 | **20.731** | 18.537 | 18.537 | 3.003 | 20.151 | 41.081 | 754 | 18 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 20.73 · 20.73 · 20.73–20.73
- `outage_window_s`: n=1 · 18.54 · 18.54 · 18.54–18.54
- `max_commit_gap_s`: n=1 · 18.54 · 18.54 · 18.54–18.54
- `primary_switched_s`: n=1 · 20.15 · 20.15 · 20.15–20.15
- `full_recovery_s`: n=1 · 41.08 · 41.08 · 41.08–41.08
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.05 · 1.05 · 1.05–1.05

## Otomatik ön yorum

- **Bekleyişin büyük kısmı primary lease.** Operatör yeni primary adayını medyan 3,0 s'de seçti, aday 20,2 s'de primary oldu. Aradaki ~17,1 s, CNPG'nin primary lease süresiyle (15 s) uyumlu. Eski primary çöktüğü için kirayı bırakamadı; aday, iki primary oluşmasın diye kiranın dolmasını bekledi. Bu bekleme yavaşlık değil, split-brain'e karşı bir güvenlik önlemi. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
