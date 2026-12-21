# Deney sonucu: percona × primary-pod-kill

- Başlangıç: 2026-12-20T03:40:39+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-whjr-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.329 | **3.557** | 3.274 | 3.274 | 1.554 | 1.554 | 7.646 | 412 | 24 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-lthw-0 → pg-exp-instance1-whjr-0 | 0.185 | **3.394** | 3.256 | 3.256 | 1.536 | 1.536 | 7.602 | 410 | 24 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | 0.374 | **6.065** | 5.736 | 5.736 | None | None | 8.595 | 382 | 35 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-whjr-0 → pg-exp-instance1-whjr-0 | 0.176 | **5.956** | 5.823 | 5.823 | None | None | 8.676 | 382 | 36 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-whjr-0 → pg-exp-instance1-lthw-0 | 0.586 | **3.733** | 3.191 | 3.191 | 2.094 | 2.094 | 7.575 | 411 | 23 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.542 | **3.749** | 3.253 | 3.253 | 2.038 | 2.038 | 8.204 | 423 | 24 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-lthw-0 | 0.167 | **3.313** | 3.188 | 3.188 | 1.524 | 1.524 | 7.532 | 411 | 23 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.282 | **3.605** | 3.369 | 3.369 | 1.547 | 1.547 | 8.152 | 419 | 26 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-n5fp-0 | 0.484 | **5.684** | 5.247 | 5.247 | None | None | 8.08 | 381 | 25 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-n5fp-0 | 0.135 | **5.529** | 5.438 | 5.438 | None | None | 9.087 | 397 | 29 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 4.46 ± 1.18 · [3.62, 5.30] · 3.74 · 3.31–6.07
- `outage_window_s`: n=10 · 4.18 ± 1.20 · [3.32, 5.04] · 3.32 · 3.19–5.82
- `max_commit_gap_s`: n=10 · 4.18 ± 1.20 · [3.32, 5.04] · 3.32 · 3.19–5.82
- `primary_switched_s`: n=6 · 1.72 ± 0.27 · [1.43, 2.00] · 1.55 · 1.52–2.09
- `full_recovery_s`: n=10 · 8.11 ± 0.54 · [7.73, 8.50] · 8.12 · 7.53–9.09
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.43 ± 0.50 · [1.07, 1.79] · 1.05 · 1.04–2.01

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,6 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
