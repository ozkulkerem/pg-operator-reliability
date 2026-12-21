# Deney sonucu: percona × primary-pod-delete-graceful

- Başlangıç: 2026-12-20T05:14:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-lthw-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.335 | **2.585** | 2.298 | 2.298 | 1.643 | 1.643 | 9.508 | 467 | 25 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.628 | **3.74** | 3.159 | 3.159 | 2.213 | 2.213 | 9.638 | 453 | 22 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.526 | **3.72** | 3.24 | 3.24 | 2.198 | 1.631 | 9.512 | 449 | 24 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.616 | **3.823** | 3.254 | 3.254 | 2.173 | 2.173 | 10.092 | 461 | 24 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.332 | **3.593** | 3.309 | 3.309 | 1.674 | 1.674 | 9.531 | 447 | 25 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.232 | **3.388** | 3.204 | 3.204 | 1.608 | 1.608 | 9.539 | 449 | 23 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.136 | **3.312** | 3.223 | 3.223 | 1.645 | 1.645 | 13.818 | 535 | 23 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.336 | **3.658** | 3.369 | 3.369 | 1.612 | 1.612 | 9.957 | 455 | 26 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.185 | **3.359** | 3.222 | 3.222 | 1.62 | 1.62 | 9.529 | 449 | 23 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.535 | **2.747** | 2.259 | 2.259 | 2.196 | 1.655 | 11.181 | 501 | 24 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 3.39 ± 0.42 · [3.09, 3.69] · 3.49 · 2.58–3.82
- `outage_window_s`: n=10 · 3.05 ± 0.41 · [2.76, 3.35] · 3.22 · 2.26–3.37
- `max_commit_gap_s`: n=10 · 3.05 ± 0.41 · [2.76, 3.35] · 3.22 · 2.26–3.37
- `primary_switched_s`: n=10 · 1.75 ± 0.24 · [1.58, 1.92] · 1.64 · 1.61–2.21
- `full_recovery_s`: n=10 · 10.23 ± 1.36 · [9.26, 11.21] · 9.59 · 9.51–13.82
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.01 · [1.03, 1.05] · 1.04 · 1.02–1.05

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,6 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
