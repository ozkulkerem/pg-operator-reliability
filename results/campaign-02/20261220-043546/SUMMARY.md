# Deney sonucu: cnpg × primary-pod-delete-graceful

- Başlangıç: 2026-12-20T04:35:47+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 180.439 | **182.531** | 2.138 | 2.138 | 181.354 | 182.126 | 193.599 | 4142 | 2 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 180.583 | **182.699** | 2.162 | 2.162 | 181.609 | 182.383 | 193.94 | 4149 | 2 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 180.442 | **183.569** | 3.173 | 3.173 | 181.496 | 182.283 | 194.083 | 4132 | 3 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 180.541 | **184.707** | 4.211 | 4.211 | 181.562 | 182.719 | 193.847 | 4106 | 4 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 180.545 | **182.637** | 2.138 | 2.138 | 181.425 | 182.59 | 193.659 | 4144 | 2 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 180.435 | **182.553** | 2.163 | 2.163 | 181.132 | 181.895 | 192.998 | 4130 | 2 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 180.582 | **182.701** | 2.164 | 2.164 | 181.216 | 182.366 | 193.041 | 4130 | 2 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 180.546 | **182.657** | 2.156 | 2.156 | 181.59 | 182.368 | 193.813 | 4146 | 2 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 180.543 | **182.649** | 2.153 | 2.153 | 181.449 | 182.216 | 192.93 | 4129 | 2 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 180.441 | **182.549** | 2.156 | 2.156 | 181.083 | 181.848 | 192.931 | 4129 | 2 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 182.93 ± 0.70 · [182.43, 183.42] · 182.65 · 182.53–184.71
- `outage_window_s`: n=10 · 2.46 ± 0.69 · [1.97, 2.96] · 2.16 · 2.14–4.21
- `max_commit_gap_s`: n=10 · 2.46 ± 0.69 · [1.97, 2.96] · 2.16 · 2.14–4.21
- `primary_switched_s`: n=10 · 182.28 ± 0.27 · [182.08, 182.48] · 182.32 · 181.85–182.72
- `full_recovery_s`: n=10 · 193.48 ± 0.46 · [193.16, 193.81] · 193.63 · 192.93–194.08
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.00 · [1.04, 1.04] · 1.04 · 1.04–1.04

## Otomatik ön yorum

- **Eski primary smart shutdown süresince yazmaya devam etti.** İlk hata medyan 180,5 s'de geldi; bu, smartShutdownTimeout (180 s) ile uyumlu. Smart shutdown yeni bağlantıları reddeder ama açık bağlantıların çalışmasına izin verir; yazıcı tek bağlantıyı açık tuttuğu için bu sürede kesinti görmedi. Yeni bağlantı açmak isteyen bir uygulama ise bu sürede hata alabilir (bu deneyde ölçülmedi). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
