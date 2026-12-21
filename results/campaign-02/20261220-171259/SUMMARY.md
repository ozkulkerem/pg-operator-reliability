# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-20T17:13:32+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-n5fp-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': {'synchronous_mode': 'quorum', 'synchronous_node_count': 1, 'synchronous_mode_strict': True}, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.4 | **28.71** | 28.356 | 28.356 | 91.589 | 28.987 | 99.553 | 1733 | 264 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.4 | **25.016** | 24.656 | 24.656 | 90.702 | 25.143 | 96.927 | 1761 | 268 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 0.4 | **33.781** | 33.427 | 33.427 | 91.662 | 33.757 | 97.837 | 1605 | 282 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.4 | **31.694** | 31.34 | 31.34 | 91.08 | 31.737 | 97.82 | 1646 | 273 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.4 | **29.693** | 29.339 | 29.339 | 91.659 | 29.573 | 98.852 | 1707 | 267 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 0.4 | **26.688** | 26.335 | 26.335 | 91.575 | 26.656 | 96.023 | 1711 | 265 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.45 | **26.341** | 25.937 | 25.937 | 91.221 | 26.475 | 98.525 | 1771 | 266 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.5 | **33.362** | 32.903 | 32.903 | 91.172 | 33.604 | 98.532 | 1622 | 279 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.449 | **30.61** | 30.203 | 30.203 | 91.2 | 30.68 | 96.786 | 1643 | 265 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.4 | **29.548** | 29.195 | 29.195 | 90.875 | 29.445 | 97.11 | 1666 | 271 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 29.54 ± 2.94 · [27.44, 31.65] · 29.62 · 25.02–33.78
- `outage_window_s`: n=10 · 29.17 ± 2.93 · [27.07, 31.27] · 29.27 · 24.66–33.43
- `max_commit_gap_s`: n=10 · 29.17 ± 2.93 · [27.07, 31.27] · 29.27 · 24.66–33.43
- `primary_switched_s`: n=10 · 29.61 ± 2.94 · [27.50, 31.71] · 29.51 · 25.14–33.76
- `full_recovery_s`: n=10 · 97.80 ± 1.09 · [97.02, 98.58] · 97.83 · 96.02–99.55
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.01, 2.02] · 2.02 · 2.01–2.02

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 29,5 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 0,4 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 28,4 s, koşu 2: 24,7 s, koşu 3: 33,4 s, koşu 4: 31,3 s, koşu 5: 29,3 s, koşu 6: 26,3 s, koşu 7: 25,9 s, koşu 8: 32,9 s, koşu 9: 30,2 s, koşu 10: 29,2 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
