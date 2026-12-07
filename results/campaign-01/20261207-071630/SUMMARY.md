# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-07T07:16:33+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-pj68-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': {'synchronous_mode': 'quorum', 'synchronous_node_count': 1, 'synchronous_mode_strict': True}, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.449 | **29.553** | 29.146 | 29.146 | 92.301 | 29.741 | 97.459 | 1666 | 273 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 0.449 | **29.29** | 28.883 | 28.883 | 91.463 | 29.108 | 100.846 | 1733 | 260 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-pj68-0 → pg-exp-instance1-z79l-0 | 0.449 | **25.636** | 25.229 | 25.229 | 151.83 | 25.569 | 159.377 | 2982 | 273 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-z79l-0 → pg-exp-instance1-vv4t-0 | 0.449 | **33.431** | 33.021 | 33.021 | 90.809 | 33.342 | 98.317 | 1599 | 259 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 0.449 | **32.336** | 31.929 | 31.929 | 91.394 | 32.175 | 98.934 | 1638 | 266 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.449 | **30.409** | 30.0 | 30.0 | 91.296 | 30.658 | 110.068 | 1903 | 261 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.399 | **27.642** | 27.289 | 27.289 | 91.207 | 27.655 | 98.095 | 1719 | 259 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 0.449 | **26.688** | 26.281 | 26.281 | 91.325 | 26.561 | 98.232 | 1740 | 266 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-z79l-0 → pg-exp-instance1-vv4t-0 | 0.399 | **25.634** | 25.281 | 25.281 | 90.275 | 25.801 | 96.524 | 1719 | 259 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 0.45 | **26.437** | 26.031 | 26.031 | 92.16 | 26.493 | 100.238 | 1776 | 273 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 28.71 ± 2.76 · [26.73, 30.68] · 28.47 · 25.63–33.43
- `outage_window_s`: n=10 · 28.31 ± 2.75 · [26.34, 30.28] · 28.09 · 25.23–33.02
- `max_commit_gap_s`: n=10 · 28.31 ± 2.75 · [26.34, 30.28] · 28.09 · 25.23–33.02
- `primary_switched_s`: n=10 · 28.71 ± 2.74 · [26.75, 30.67] · 28.38 · 25.57–33.34
- `full_recovery_s`: n=10 · 105.81 ± 19.21 · [92.07, 119.55] · 98.63 · 96.52–159.38
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 15.01 ± 2.87 · [12.95, 17.06] · 14.87 · 11.49–20.04

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 28,4 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 0,4 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 15,4 s, koşu 2: 15,8 s, koşu 3: 11,5 s, koşu 4: 20,0 s, koşu 5: 18,6 s, koşu 6: 16,9 s, koşu 7: 14,3 s, koşu 8: 12,9 s, koşu 9: 12,3 s, koşu 10: 12,3 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 29,1 s, koşu 2: 28,9 s, koşu 3: 25,2 s, koşu 4: 33,0 s, koşu 5: 31,9 s, koşu 6: 30,0 s, koşu 7: 27,3 s, koşu 8: 26,3 s, koşu 9: 25,3 s, koşu 10: 26,0 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 29,1 s, koşu 2: 28,9 s, koşu 3: 25,2 s, koşu 4: 33,0 s, koşu 5: 31,9 s, koşu 6: 30,0 s, koşu 7: 27,3 s, koşu 8: 26,3 s, koşu 9: 25,3 s, koşu 10: 26,0 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
