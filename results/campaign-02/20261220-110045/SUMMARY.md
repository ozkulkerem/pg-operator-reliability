# Deney sonucu: cnpg × node-freeze

- Başlangıç: 2026-12-20T11:01:14+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 0.2 | **72.902** | 72.751 | 72.751 | 49.804 | 66.563 | None | 14899 | 47 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-2 | 0.2 | **72.988** | 72.836 | 72.836 | 50.144 | 66.875 | None | 14904 | 49 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 0.2 | **69.818** | 69.664 | 69.664 | 47.105 | 64.234 | None | 14960 | 45 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-2 | 0.2 | **71.987** | 71.835 | 71.835 | 49.305 | 66.026 | None | 14892 | 48 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 0.2 | **72.992** | 72.84 | 72.84 | 50.558 | 67.295 | None | 15400 | 48 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-2 | 0.2 | **69.831** | 69.679 | 69.679 | 47.11 | 64.22 | None | 14971 | 45 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 0.2 | **71.873** | 71.721 | 71.721 | 49.726 | 66.469 | None | 14921 | 46 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-2 | 0.2 | **73.03** | 72.876 | 72.876 | 50.597 | 67.722 | None | 14907 | 48 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 0.2 | **65.868** | 65.714 | 65.714 | 43.707 | 60.44 | None | 15043 | 44 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-2 | 0.2 | **69.764** | 69.612 | 69.612 | 46.675 | 63.777 | None | 14963 | 45 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 71.11 ± 2.31 · [69.45, 72.76] · 71.93 · 65.87–73.03
- `outage_window_s`: n=10 · 70.95 ± 2.31 · [69.30, 72.60] · 71.78 · 65.71–72.88
- `max_commit_gap_s`: n=10 · 70.95 ± 2.31 · [69.30, 72.60] · 71.78 · 65.71–72.88
- `primary_switched_s`: n=10 · 65.36 ± 2.21 · [63.78, 66.94] · 66.25 · 60.44–67.72
- `full_recovery_s`: —
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Bir kopya geride kaldı.** Küme sağlıklı göründü ama şu kopyalar primary'yi izlemedi: koşu 1: pg-exp-3; koşu 2: pg-exp-3; koşu 3: pg-exp-3; koşu 4: pg-exp-3; koşu 5: pg-exp-3; koşu 6: pg-exp-3; koşu 7: pg-exp-3; koşu 8: pg-exp-3; koşu 9: pg-exp-3; koşu 10: pg-exp-3. Bu koşularda tam toparlanma süresi yok. Kopyaların günlükleri koşunun after/ klasöründe; sonraki koşudan önce küme yeniden kuruldu.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
