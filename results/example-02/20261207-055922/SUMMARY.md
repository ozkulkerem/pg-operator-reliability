# Deney sonucu: percona × chaos-partition-full

- Başlangıç: 2026-12-07T05:59:23+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-z79l-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': {'synchronous_mode': 'quorum', 'synchronous_node_count': 1, 'synchronous_mode_strict': True}, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.749 | **33.835** | 33.129 | 33.129 | 91.711 | 33.839 | 101.168 | 1616 | 271 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 33.84 · 33.84 · 33.84–33.84
- `outage_window_s`: n=1 · 33.13 · 33.13 · 33.13–33.13
- `max_commit_gap_s`: n=1 · 33.13 · 33.13 · 33.13–33.13
- `primary_switched_s`: n=1 · 33.84 · 33.84 · 33.84–33.84
- `full_recovery_s`: n=1 · 101.17 · 101.17 · 101.17–101.17
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 19.48 · 19.48 · 19.48–19.48

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 33,8 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Eski primary kendini erken indirdi; çift primary yazması yok.** Kubernetes API'ye (Patroni'nin DCS'i) ulaşamayan eski primary medyan 0,7 s'de yazma kabul etmeyi bıraktı; yeni primary devreye girdiğinde eski primary artık yazmıyordu. Doküman, retry_timeout'tan kısa DCS sorunlarının lideri indirmediğini söyler (varsayılan 10 s); daha uzun kopukluk lideri indirir. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 19,5 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 33,1 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 33,1 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
