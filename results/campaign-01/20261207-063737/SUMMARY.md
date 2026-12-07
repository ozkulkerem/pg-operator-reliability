# Deney sonucu: percona × node-freeze

- Başlangıç: 2026-12-07T06:37:37+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-z79l-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.249 | **30.393** | 30.189 | 30.189 | 61.767 | 29.223 | 62.918 | 953 | 15 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.25 | **24.339** | 24.135 | 24.135 | 61.924 | 23.505 | 61.924 | 1058 | 12 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 0.25 | **30.379** | 30.176 | 30.176 | 61.777 | 29.187 | 65.88 | 1016 | 15 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-pj68-0 → pg-exp-instance1-z79l-0 | 0.25 | **32.385** | 32.181 | 32.181 | 61.766 | 30.946 | 61.766 | 894 | 16 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-z79l-0 → pg-exp-instance1-vv4t-0 | 0.25 | **28.373** | 28.169 | 28.169 | 61.691 | 26.968 | 66.348 | 1060 | 14 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 0.25 | **28.41** | 28.205 | 28.205 | 61.878 | 28.164 | 63.604 | 1005 | 14 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-pj68-0 → pg-exp-instance1-z79l-0 | 0.25 | **32.417** | 32.213 | 32.213 | 62.05 | 32.013 | 62.05 | 894 | 16 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.25 | **28.423** | 28.219 | 28.219 | 62.096 | 27.419 | 65.558 | 1044 | 14 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.25 | **30.422** | 30.218 | 30.218 | 61.962 | 29.697 | 61.962 | 937 | 15 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 0.25 | **26.347** | 26.143 | 26.143 | 61.786 | 25.307 | 65.868 | 1095 | 13 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 29.19 ± 2.55 · [27.37, 31.01] · 29.40 · 24.34–32.42
- `outage_window_s`: n=10 · 28.98 ± 2.55 · [27.16, 30.81] · 29.20 · 24.14–32.21
- `max_commit_gap_s`: n=10 · 28.98 ± 2.55 · [27.16, 30.81] · 29.20 · 24.14–32.21
- `primary_switched_s`: n=10 · 28.24 ± 2.56 · [26.41, 30.07] · 28.68 · 23.50–32.01
- `full_recovery_s`: n=10 · 63.79 ± 1.92 · [62.42, 65.16] · 63.26 · 61.77–66.35
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.01 ± 0.00 · [2.01, 2.02] · 2.02 · 2.01–2.02

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 28,7 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
