# Deney sonucu: percona × minor-upgrade

- Başlangıç: 2026-12-09T01:07:45+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-464x-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-l95b-0 → pg-exp-instance1-fqt9-0 | 21.581 | **23.782** | 2.247 | 2.247 | 22.961 | 22.961 | 33.832 | 937 | 24 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 23.78 · 23.78 · 23.78–23.78
- `outage_window_s`: n=1 · 2.25 · 2.25 · 2.25–2.25
- `max_commit_gap_s`: n=1 · 2.25 · 2.25 · 2.25–2.25
- `primary_switched_s`: n=1 · 22.96 · 22.96 · 22.96–22.96
- `full_recovery_s`: n=1 · 33.83 · 33.83 · 33.83–33.83
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.02 · 1.02 · 1.02–1.02

## Otomatik ön yorum

- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
