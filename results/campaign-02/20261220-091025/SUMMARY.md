# Deney sonucu: percona × node-freeze

- Başlangıç: 2026-12-20T09:10:56+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-n5fp-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.2 | **28.292** | 28.14 | 28.14 | 603.035 | 27.586 | 622.452 | 12197 | 14 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.2 | **32.341** | 32.187 | 32.187 | 602.794 | 31.382 | 612.842 | 11928 | 16 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.2 | **26.321** | 26.169 | 26.169 | 602.832 | 24.308 | 621.359 | 12220 | 13 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.2 | **30.333** | 30.181 | 30.181 | 603.881 | 29.166 | 621.335 | 12136 | 15 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.25 | **24.396** | 24.19 | 24.19 | 603.072 | 24.225 | 622.909 | 12281 | 12 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 0.2 | **28.298** | 28.144 | 28.144 | 603.688 | 27.449 | 619.678 | 12144 | 14 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.25 | **24.325** | 24.123 | 24.123 | 602.95 | 23.863 | 621.182 | 12256 | 12 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.2 | **30.324** | 30.172 | 30.172 | 602.674 | 28.694 | 622.028 | 12145 | 15 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.2 | **34.334** | 34.181 | 34.181 | 602.718 | 32.938 | 624.86 | 12120 | 17 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.25 | **24.332** | 24.127 | 24.127 | 603.038 | 24.318 | 620.66 | 12247 | 12 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 28.33 ± 3.52 · [25.81, 30.85] · 28.30 · 24.32–34.33
- `outage_window_s`: n=10 · 28.16 ± 3.54 · [25.63, 30.69] · 28.14 · 24.12–34.18
- `max_commit_gap_s`: n=10 · 28.16 ± 3.54 · [25.63, 30.69] · 28.14 · 24.12–34.18
- `primary_switched_s`: n=10 · 27.39 ± 3.21 · [25.09, 29.69] · 27.52 · 23.86–32.94
- `full_recovery_s`: n=10 · 620.93 ± 3.17 · [618.66, 623.20] · 621.35 · 612.84–624.86
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.01, 2.02] · 2.02 · 2.01–2.02

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 27,5 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
