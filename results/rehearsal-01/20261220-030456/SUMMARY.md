# Deney sonucu: cnpg × node-freeze

- Başlangıç: 2026-12-20T03:05:26+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 0.25 | **72.871** | 72.668 | 72.668 | 50.001 | 67.187 | None | 14907 | 47 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 72.87 · 72.87 · 72.87–72.87
- `outage_window_s`: n=1 · 72.67 · 72.67 · 72.67–72.67
- `max_commit_gap_s`: n=1 · 72.67 · 72.67 · 72.67–72.67
- `primary_switched_s`: n=1 · 67.19 · 67.19 · 67.19–67.19
- `full_recovery_s`: —
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.01 · 2.01 · 2.01–2.01

## Otomatik ön yorum

- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Bir kopya geride kaldı.** Küme sağlıklı göründü ama şu kopyalar primary'yi izlemedi: koşu 1: pg-exp-3. Bu koşularda tam toparlanma süresi yok. Kopyaların günlükleri koşunun after/ klasöründe; sonraki koşudan önce küme yeniden kuruldu.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
