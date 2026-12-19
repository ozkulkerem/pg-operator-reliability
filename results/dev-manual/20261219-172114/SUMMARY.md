# Deney sonucu: manual × chaos-partition-full

- Başlangıç: 2026-12-19T17:21:16+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': {'standby_names': 'ANY 1 ("pg-exp-0", "pg-exp-1", "pg-exp-2")'}, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-0 | 0.517 | **67.391** | 66.917 | 66.917 | 65.887 | 65.887 | 196.177 | 2852 | 33 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 67.39 · 67.39 · 67.39–67.39
- `outage_window_s`: n=1 · 66.92 · 66.92 · 66.92–66.92
- `max_commit_gap_s`: n=1 · 66.92 · 66.92 · 66.92–66.92
- `primary_switched_s`: n=1 · 65.89 · 65.89 · 65.89–65.89
- `full_recovery_s`: n=1 · 196.18 · 196.18 · 196.18–196.18
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.02 · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 66,9 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Failover'ı nöbetçi (runbook) yaptı.** koşu 1: alarm 30,6 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar).
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
