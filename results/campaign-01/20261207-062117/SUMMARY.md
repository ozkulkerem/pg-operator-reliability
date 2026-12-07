# Deney sonucu: percona × node-freeze

- Başlangıç: 2026-12-07T06:21:17+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-z79l-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 60.511 | **60.586** | 0.122 | 60.154 | 62.072 | 32.207 | 62.66 | 352 | 1 | **3** | 3 | 0 |
| 2 | pg-exp-instance1-pj68-0 → pg-exp-instance1-z79l-0 | 60.492 | **60.557** | 0.113 | 60.19 | 61.593 | 26.804 | 61.593 | 330 | 1 | **3** | 3 | 0 |
| 3 | pg-exp-instance1-z79l-0 → pg-exp-instance1-vv4t-0 | 60.43 | **60.499** | 0.113 | 60.176 | 62.024 | 32.836 | 66.132 | 421 | 1 | **2** | 2 | 0 |
| 4 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 60.511 | **60.579** | 0.112 | 60.258 | 61.659 | 24.177 | 63.977 | 376 | 1 | **2** | 2 | 0 |
| 5 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 60.472 | **60.539** | 0.113 | 60.167 | 61.629 | 27.991 | 63.965 | 377 | 1 | **3** | 3 | 0 |
| 6 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 60.488 | **60.595** | 0.152 | 60.184 | 61.895 | 31.296 | 61.895 | 336 | 1 | **3** | 3 | 0 |
| 7 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 60.481 | **60.553** | 0.115 | 60.178 | 61.769 | 26.944 | 65.856 | 415 | 1 | **3** | 3 | 0 |
| 8 | pg-exp-instance1-z79l-0 → pg-exp-instance1-pj68-0 | 0.249 | **60.46** | 60.256 | 60.256 | 61.757 | 28.696 | 63.452 | 366 | 1 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-pj68-0 → pg-exp-instance1-vv4t-0 | 60.452 | **60.527** | 0.122 | 60.149 | 61.919 | 32.996 | 61.919 | 337 | 1 | **3** | 3 | 0 |
| 10 | pg-exp-instance1-vv4t-0 → pg-exp-instance1-z79l-0 | 60.426 | **60.492** | 0.115 | 60.174 | 61.552 | 28.612 | 66.285 | 424 | 1 | **2** | 2 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 60.54 ± 0.04 · [60.51, 60.57] · 60.55 · 60.46–60.59
- `outage_window_s`: n=10 · 6.13 ± 19.02 · [-7.47, 19.74] · 0.12 · 0.11–60.26
- `max_commit_gap_s`: n=10 · 60.19 ± 0.04 · [60.16, 60.22] · 60.18 · 60.15–60.26
- `primary_switched_s`: n=10 · 29.26 ± 2.97 · [27.13, 31.38] · 28.65 · 24.18–33.00
- `full_recovery_s`: n=10 · 63.77 ± 1.81 · [62.48, 65.07] · 63.71 · 61.59–66.28
- `rpo_lost_count`: n=10 · 2.40 ± 0.97 · [1.71, 3.09] · 3.00 · 0.00–3.00
- `split_brain_writes`: n=10 · 2.40 ± 0.97 · [1.71, 3.09] · 3.00 · 0.00–3.00
- `longest_attempt_s`: n=10 · 60.14 ± 0.03 · [60.12, 60.16] · 60.13 · 60.10–60.21

## Otomatik ön yorum

- **Devir, lider anahtarının süresiyle uyumlu.** Yeni primary medyan 28,7 s'de devreye girdi; Patroni'nin ttl'si 30 s. Doküman ttl'yi 'otomatik failover başlamadan önceki süre' diye tanımlar: eski lider anahtarı yenileyemeyince standby'lar bu süre dolduktan sonra yarışa girer. ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/dynamic_configuration.rst))
- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 60,1 s, koşu 2: 60,1 s, koşu 3: 60,1 s, koşu 4: 60,2 s, koşu 5: 60,1 s, koşu 6: 60,1 s, koşu 7: 60,1 s, koşu 8: 60,2 s, koşu 9: 60,1 s, koşu 10: 60,1 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 60,2 s, koşu 2: 60,2 s, koşu 3: 60,2 s, koşu 4: 60,3 s, koşu 5: 60,2 s, koşu 6: 60,2 s, koşu 7: 60,2 s, koşu 8: 60,3 s, koşu 9: 60,1 s, koşu 10: 60,2 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 3 kayıt, koşu 2: 3 kayıt, koşu 3: 2 kayıt, koşu 4: 2 kayıt, koşu 5: 3 kayıt, koşu 6: 3 kayıt, koşu 7: 3 kayıt, koşu 9: 3 kayıt, koşu 10: 2 kayıt.
- **Aykırı koşu.** Kesinti penceresi medyanın (0,1 s) iki katını aştı: koşu 8 (60,3 s). Nedeni otomatik bilinmiyor; o koşunun olay çizelgesine ve operatör günlüğüne bakılmalı.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
