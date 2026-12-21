# Deney sonucu: manual × chaos-partition-full

- Başlangıç: 2026-12-20T17:36:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': {'standby_names': 'ANY 1 ("pg-exp-0", "pg-exp-1", "pg-exp-2")'}, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-1 | 0.489 | **67.802** | 67.36 | 67.36 | 65.697 | 65.697 | 195.685 | 2848 | 33 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-0 | 0.738 | **68.773** | 68.074 | 68.074 | 66.86 | 66.86 | 195.746 | 2836 | 33 | **0** | 0 | 0 |
| 3 | pg-exp-0 → pg-exp-1 | 0.729 | **68.893** | 68.207 | 68.207 | 66.679 | 66.679 | 195.401 | 2828 | 33 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-0 | 0.489 | **67.455** | 67.006 | 67.006 | 65.428 | 65.428 | 195.232 | 2848 | 33 | **0** | 0 | 0 |
| 5 | pg-exp-0 → pg-exp-1 | 0.465 | **67.545** | 67.125 | 67.125 | 65.584 | 65.584 | 195.358 | 2850 | 33 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-0 | 0.467 | **67.578** | 67.157 | 67.157 | 65.617 | 65.617 | 195.634 | 2856 | 33 | **0** | 0 | 0 |
| 7 | pg-exp-0 → pg-exp-1 | 0.439 | **67.403** | 67.009 | 67.009 | 65.748 | 65.748 | 195.8 | 2861 | 33 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-0 | 0.488 | **69.706** | 69.264 | 69.264 | 65.822 | 65.822 | 195.268 | 2837 | 34 | **0** | 0 | 1 |
| 9 | pg-exp-0 → pg-exp-1 | 0.489 | **67.343** | 66.901 | 66.901 | 65.944 | 65.944 | 195.55 | 2859 | 33 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-0 | 0.489 | **67.227** | 66.785 | 66.785 | 65.885 | 65.885 | 195.533 | 2861 | 33 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 67.97 ± 0.84 · [67.37, 68.58] · 67.56 · 67.23–69.71
- `outage_window_s`: n=10 · 67.49 ± 0.79 · [66.93, 68.05] · 67.14 · 66.78–69.26
- `max_commit_gap_s`: n=10 · 67.49 ± 0.79 · [66.93, 68.05] · 67.14 · 66.78–69.26
- `primary_switched_s`: n=10 · 65.93 ± 0.47 · [65.59, 66.26] · 65.78 · 65.43–66.86
- `full_recovery_s`: n=10 · 195.52 ± 0.20 · [195.38, 195.66] · 195.54 · 195.23–195.80
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.01–2.02

## Otomatik ön yorum

- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 67,4 s, koşu 2: 68,1 s, koşu 3: 68,2 s, koşu 4: 67,0 s, koşu 5: 67,1 s, koşu 6: 67,2 s, koşu 7: 67,0 s, koşu 8: 69,3 s, koşu 9: 66,9 s, koşu 10: 66,8 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Failover'ı nöbetçi (runbook) yaptı.** koşu 1: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 2: alarm 31,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 3: alarm 31,7 s'de, müdahaleye başlama 30,0 s, betik 5,0 s (promote bitene kadar); koşu 4: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 5: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 6: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 7: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 5,0 s (promote bitene kadar); koşu 8: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 9: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar); koşu 10: alarm 30,7 s'de, müdahaleye başlama 30,0 s, betik 4,9 s (promote bitene kadar).
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Belirsiz yazma var.** Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında koptu): koşu 8: 1. Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
