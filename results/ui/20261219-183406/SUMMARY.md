# Deney sonucu: manual × node-freeze

- Başlangıç: 2026-12-19T18:34:07+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-1 | 0.235 | **20.3** | 20.11 | 20.11 | 20.979 | 20.979 | 81.79 | 1531 | 10 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 20.30 · 20.30 · 20.30–20.30
- `outage_window_s`: n=1 · 20.11 · 20.11 · 20.11–20.11
- `max_commit_gap_s`: n=1 · 20.11 · 20.11 · 20.11–20.11
- `primary_switched_s`: n=1 · 20.98 · 20.98 · 20.98–20.98
- `full_recovery_s`: n=1 · 81.79 · 81.79 · 81.79–81.79
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.01 · 2.01 · 2.01–2.01

## Otomatik ön yorum

- **Failover'ı nöbetçi (runbook) yaptı.** koşu 1: alarm 10,3 s'de, müdahaleye başlama 5,0 s, betik 4,9 s (promote bitene kadar).
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
