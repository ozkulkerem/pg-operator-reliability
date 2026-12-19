# Deney sonucu: percona × restore-pitr

- Başlangıç: 2026-12-18T12:02:00+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-pvrv-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-hnr5-0 → pg-exp-instance1-85b7-0 | 0.789 | **35.217** | 34.463 | 34.463 | 34.802 | 34.802 | 55.051 | 2139 | 533 | **439** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 35.22 · 35.22 · 35.22–35.22
- `outage_window_s`: n=1 · 34.46 · 34.46 · 34.46–34.46
- `max_commit_gap_s`: n=1 · 34.46 · 34.46 · 34.46–34.46
- `primary_switched_s`: n=1 · 34.80 · 34.80 · 34.80–34.80
- `full_recovery_s`: n=1 · 55.05 · 55.05 · 55.05–55.05
- `rpo_lost_count`: n=1 · 439.00 · 439.00 · 439.00–439.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.04 · 1.04 · 1.04–1.04

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 439 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
