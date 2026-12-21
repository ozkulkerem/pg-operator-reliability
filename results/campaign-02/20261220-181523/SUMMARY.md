# Deney sonucu: manual × chaos-partition-full

- Başlangıç: 2026-12-20T18:15:26+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': {'standby_names': 'ANY 1 ("pg-exp-0", "pg-exp-1", "pg-exp-2")'}, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-0 | 0.469 | **95.974** | 95.552 | 95.552 | None | None | 96.057 | 4532 | 47 | **0** | 0 | 47 |
| 2 | pg-exp-0 → pg-exp-0 | 0.49 | **96.073** | 95.63 | 95.63 | None | None | 96.566 | 4525 | 47 | **0** | 0 | 47 |
| 3 | pg-exp-0 → pg-exp-0 | 0.474 | **96.098** | 95.671 | 95.671 | None | None | 96.439 | 4531 | 47 | **0** | 0 | 47 |
| 4 | pg-exp-0 → pg-exp-0 | 0.489 | **96.101** | 95.653 | 95.653 | None | None | 96.084 | 4532 | 47 | **0** | 0 | 47 |
| 5 | pg-exp-0 → pg-exp-0 | 0.523 | **96.025** | 95.545 | 95.545 | None | None | 96.184 | 4528 | 47 | **0** | 0 | 47 |
| 6 | pg-exp-0 → pg-exp-0 | 0.489 | **96.06** | 95.614 | 95.614 | None | None | 96.383 | 4524 | 47 | **0** | 0 | 47 |
| 7 | pg-exp-0 → pg-exp-0 | 0.49 | **96.121** | 95.674 | 95.674 | None | None | 96.52 | 4531 | 47 | **0** | 0 | 47 |
| 8 | pg-exp-0 → pg-exp-0 | 0.49 | **96.139** | 95.692 | 95.692 | None | None | 96.127 | 4530 | 47 | **0** | 0 | 47 |
| 9 | pg-exp-0 → pg-exp-0 | 0.79 | **96.36** | 95.614 | 95.614 | None | None | 96.464 | 4547 | 47 | **0** | 0 | 47 |
| 10 | pg-exp-0 → pg-exp-0 | 0.519 | **96.275** | 95.798 | 95.798 | None | None | 96.441 | 4526 | 47 | **0** | 0 | 47 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 96.12 ± 0.11 · [96.04, 96.20] · 96.10 · 95.97–96.36
- `outage_window_s`: n=10 · 95.64 ± 0.07 · [95.59, 95.70] · 95.64 · 95.55–95.80
- `max_commit_gap_s`: n=10 · 95.64 ± 0.07 · [95.59, 95.70] · 95.64 · 95.55–95.80
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 96.33 ± 0.19 · [96.19, 96.46] · 96.41 · 96.06–96.57
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (Patroni synchronous_mode_strict). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 95,6 s, koşu 2: 95,6 s, koşu 3: 95,7 s, koşu 4: 95,7 s, koşu 5: 95,5 s, koşu 6: 95,6 s, koşu 7: 95,7 s, koşu 8: 95,7 s, koşu 9: 95,6 s, koşu 10: 95,8 s). ([kaynak](https://github.com/patroni/patroni/blob/v4.1.5/docs/replication_modes.rst))
- **Alarm çaldı, müdahale gerekmedi.** Koşu 1, 2, 3, 4, 5, 6, 7, 8, 9, 10: nöbetçi işe başladığında yazmalar yeniden çalışıyordu; kimse promote edilmedi.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Belirsiz yazma var.** Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında koptu): koşu 1: 47, koşu 2: 47, koşu 3: 47, koşu 4: 47, koşu 5: 47, koşu 6: 47, koşu 7: 47, koşu 8: 47, koşu 9: 47, koşu 10: 47. Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
