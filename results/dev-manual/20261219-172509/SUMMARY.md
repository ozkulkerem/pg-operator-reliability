# Deney sonucu: manual × restore-pitr

- Başlangıç: 2026-12-19T17:25:10+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 0.13 | **22.219** | 22.137 | 22.137 | None | None | 30.945 | 1330 | 50 | **455** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 22.22 · 22.22 · 22.22–22.22
- `outage_window_s`: n=1 · 22.14 · 22.14 · 22.14–22.14
- `max_commit_gap_s`: n=1 · 22.14 · 22.14 · 22.14–22.14
- `primary_switched_s`: —
- `full_recovery_s`: n=1 · 30.95 · 30.95 · 30.95–30.95
- `rpo_lost_count`: n=1 · 455.00 · 455.00 · 455.00–455.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.01 · 2.01 · 2.01–2.01

## Otomatik ön yorum

- **PITR doğru.** Hedef andan önce onaylanıp geri gelmeyen yazma: 0. Hedeften sonra başlayıp geri gelen yazma: 0. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
