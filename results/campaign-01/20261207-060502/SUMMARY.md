# Deney sonucu: percona × primary-pod-kill

- Başlangıç: 2026-12-07T06:05:02+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-vv4t-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 0.399 | **3.637** | 3.276 | 3.276 | 1.883 | 1.883 | 1.883 | 274 | 24 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.449 | **3.709** | 3.306 | 3.306 | 2.274 | 1.694 | 8.643 | 409 | 25 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.399 | **2.556** | 2.204 | 2.204 | 1.621 | 1.621 | 1.621 | 290 | 23 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 0.199 | **3.417** | 3.26 | 3.26 | 1.696 | 1.696 | 1.696 | 271 | 24 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.599 | **2.865** | 2.311 | 2.311 | 2.148 | 2.148 | 7.878 | 413 | 25 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 0.349 | **2.66** | 2.356 | 2.356 | 1.649 | 1.649 | 1.649 | 288 | 26 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-pj68-0 | 0.449 | **3.547** | 3.146 | 3.146 | 1.649 | 1.649 | 1.649 | 273 | 22 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-pj68-0 → pg-exp-instance1-z79l-0 | 0.599 | **3.818** | 3.266 | 3.266 | 2.133 | 2.133 | 7.929 | 396 | 24 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-z79l-0 → pg-exp-instance1-z79l-0 | 0.15 | **6.381** | 6.275 | 6.275 | None | None | None | 6182 | 46 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-z79l-0 → pg-exp-instance1-z79l-0 | 0.199 | **5.686** | 5.531 | 5.531 | None | None | None | 6198 | 30 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 3.83 ± 1.26 · [2.93, 4.73] · 3.59 · 2.56–6.38
- `outage_window_s`: n=10 · 3.49 ± 1.36 · [2.52, 4.46] · 3.26 · 2.20–6.28
- `max_commit_gap_s`: n=10 · 3.49 ± 1.36 · [2.52, 4.46] · 3.26 · 2.20–6.28
- `primary_switched_s`: n=8 · 1.81 ± 0.22 · [1.63, 1.99] · 1.69 · 1.62–2.15
- `full_recovery_s`: n=8 · 4.12 ± 3.35 · [1.32, 6.92] · 1.79 · 1.62–8.64
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.24 ± 0.41 · [0.94, 1.53] · 1.04 · 1.03–2.02

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,7 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
