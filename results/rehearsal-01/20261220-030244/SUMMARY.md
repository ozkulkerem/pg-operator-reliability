# Deney sonucu: percona × primary-pod-delete-graceful

- Başlangıç: 2026-12-20T03:03:03+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-whjr-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.3 | **3.581** | 3.326 | 3.326 | 1.537 | 1.537 | 13.929 | 529 | 25 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 3.58 · 3.58 · 3.58–3.58
- `outage_window_s`: n=1 · 3.33 · 3.33 · 3.33–3.33
- `max_commit_gap_s`: n=1 · 3.33 · 3.33 · 3.33–3.33
- `primary_switched_s`: n=1 · 1.54 · 1.54 · 1.54–1.54
- `full_recovery_s`: n=1 · 13.93 · 13.93 · 13.93–13.93
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.06 · 1.06 · 1.06–1.06

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,5 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
