# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-07T05:34:35+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-pj68-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 20.949 | **34.073** | 13.172 | 13.172 | 34.252 | 34.252 | 95.811 | 1915 | 262 | **398** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 34.07 · 34.07 · 34.07–34.07
- `outage_window_s`: n=1 · 13.17 · 13.17 · 13.17–13.17
- `max_commit_gap_s`: n=1 · 13.17 · 13.17 · 13.17–13.17
- `primary_switched_s`: n=1 · 34.25 · 34.25 · 34.25–34.25
- `full_recovery_s`: n=1 · 95.81 · 95.81 · 95.81–95.81
- `rpo_lost_count`: n=1 · 398.00 · 398.00 · 398.00–398.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 0.03 · 0.03 · 0.03–0.03

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 34,3 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 20,9 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 398 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
