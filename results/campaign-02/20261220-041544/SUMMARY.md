# Deney sonucu: percona × chaos-pod-kill

- Başlangıç: 2026-12-20T04:16:14+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-n5fp-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.383 | **3.594** | 3.256 | 3.256 | 1.652 | 1.652 | 8.255 | 424 | 24 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.629 | **3.853** | 3.27 | 3.27 | 2.135 | 2.135 | 8.169 | 421 | 24 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-lthw-0 → pg-exp-instance1-lthw-0 | 0.683 | **5.923** | 5.287 | 5.287 | None | None | 8.117 | 381 | 26 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-lthw-0 → pg-exp-instance1-lthw-0 | 0.481 | **5.829** | 5.393 | 5.393 | None | None | 8.285 | 382 | 28 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.378 | **3.687** | 3.354 | 3.354 | 1.659 | 1.659 | 7.748 | 411 | 26 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.673 | **3.834** | 3.205 | 3.205 | 2.133 | 2.133 | 8.178 | 422 | 23 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.431 | **3.696** | 3.311 | 3.311 | 2.187 | 1.624 | 8.283 | 423 | 25 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-whjr-0 → pg-exp-instance1-n5fp-0 | 0.73 | **3.94** | 3.256 | 3.256 | 2.131 | 2.131 | 8.159 | 422 | 24 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.484 | **3.59** | 3.152 | 3.152 | 2.209 | 1.654 | 8.238 | 424 | 22 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.431 | **3.589** | 3.198 | 3.198 | 1.629 | 1.629 | 14.19 | 543 | 23 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 4.15 ± 0.92 · [3.50, 4.81] · 3.77 · 3.59–5.92
- `outage_window_s`: n=10 · 3.67 ± 0.88 · [3.04, 4.30] · 3.26 · 3.15–5.39
- `max_commit_gap_s`: n=10 · 3.67 ± 0.88 · [3.04, 4.30] · 3.26 · 3.15–5.39
- `primary_switched_s`: n=8 · 1.83 ± 0.25 · [1.62, 2.04] · 1.66 · 1.62–2.13
- `full_recovery_s`: n=10 · 8.76 ± 1.91 · [7.39, 10.13] · 8.21 · 7.75–14.19
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.24 ± 0.41 · [0.94, 1.53] · 1.04 · 1.04–2.02

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,7 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
