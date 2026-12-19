# Deney sonucu: percona × restore-latest-crash

- Başlangıç: 2026-12-09T15:41:05+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-x74w-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-4z55-0 → pg-exp-instance1-85b7-0 | 0.269 | **37.618** | 37.397 | 37.397 | 37.911 | 37.911 | 57.63 | 1706 | 392 | **338** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 37.62 · 37.62 · 37.62–37.62
- `outage_window_s`: n=1 · 37.40 · 37.40 · 37.40–37.40
- `max_commit_gap_s`: n=1 · 37.40 · 37.40 · 37.40–37.40
- `primary_switched_s`: n=1 · 37.91 · 37.91 · 37.91–37.91
- `full_recovery_s`: n=1 · 57.63 · 57.63 · 57.63–57.63
- `rpo_lost_count`: n=1 · 338.00 · 338.00 · 338.00–338.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.20 · 2.20 · 2.20–2.20

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 338 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
