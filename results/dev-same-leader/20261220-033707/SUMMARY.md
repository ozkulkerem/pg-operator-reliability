# Deney sonucu: percona × primary-pod-kill

- Başlangıç: 2026-12-20T03:37:08+03:00 · Tekrar: 5 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-lthw-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-lthw-0 → pg-exp-instance1-n5fp-0 | 0.561 | **3.868** | 3.354 | 3.354 | 2.083 | 2.083 | 7.605 | 409 | 26 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-n5fp-0 | 0.483 | **5.742** | 5.306 | 5.306 | None | None | 8.202 | 382 | 26 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-n5fp-0 | 0.521 | **5.843** | 5.37 | 5.37 | None | None | 8.205 | 381 | 28 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-n5fp-0 | 0.46 | **5.7** | 5.287 | 5.287 | None | None | 8.759 | 395 | 26 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-n5fp-0 → pg-exp-instance1-whjr-0 | 0.407 | **3.656** | 3.295 | 3.295 | 2.079 | 1.501 | 14.188 | 542 | 25 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=5 · 4.96 ± 1.10 · [3.60, 6.33] · 5.70 · 3.66–5.84
- `outage_window_s`: n=5 · 4.52 ± 1.09 · [3.16, 5.88] · 5.29 · 3.29–5.37
- `max_commit_gap_s`: n=5 · 4.52 ± 1.09 · [3.16, 5.88] · 5.29 · 3.29–5.37
- `primary_switched_s`: n=2 · 1.79 ± 0.41 · [-1.91, 5.49] · 1.79 · 1.50–2.08
- `full_recovery_s`: n=5 · 9.39 ± 2.71 · [6.02, 12.76] · 8.21 · 7.61–14.19
- `rpo_lost_count`: n=5 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=5 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=5 · 1.62 ± 0.53 · [0.96, 2.28] · 2.00 · 1.04–2.01

## Otomatik ön yorum

- **Patroni lider anahtarını kapanırken bıraktı.** Yeni primary medyan 1,8 s'de devreye girdi; lider anahtarının süresi (ttl 30 s) beklenmedi. Pod silinince Patroni kapatma sinyali alır; kaynak koduna göre lider, standby'ların son kontrol noktasını aldığını biliyorsa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Bu yüzden pod silme Patroni için gerçek bir çökme değildir; çökme için node arızası ya da ağ ayrımı kullanılmalı. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py))
- **Veri kaybı yok.** 5 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
