# Deney sonucu: cnpg × primary-pod-delete-graceful

- Başlangıç: 2026-12-20T02:58:53+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-1 | 180.55 | **184.713** | 4.209 | 4.209 | 181.504 | 182.309 | 193.579 | 4098 | 4 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 184.71 · 184.71 · 184.71–184.71
- `outage_window_s`: n=1 · 4.21 · 4.21 · 4.21–4.21
- `max_commit_gap_s`: n=1 · 4.21 · 4.21 · 4.21–4.21
- `primary_switched_s`: n=1 · 182.31 · 182.31 · 182.31–182.31
- `full_recovery_s`: n=1 · 193.58 · 193.58 · 193.58–193.58
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.04 · 1.04 · 1.04–1.04

## Otomatik ön yorum

- **Eski primary smart shutdown süresince yazmaya devam etti.** İlk hata medyan 180,6 s'de geldi; bu, smartShutdownTimeout (180 s) ile uyumlu. Smart shutdown yeni bağlantıları reddeder ama açık bağlantıların çalışmasına izin verir; yazıcı tek bağlantıyı açık tuttuğu için bu sürede kesinti görmedi. Yeni bağlantı açmak isteyen bir uygulama ise bu sürede hata alabilir (bu deneyde ölçülmedi). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
