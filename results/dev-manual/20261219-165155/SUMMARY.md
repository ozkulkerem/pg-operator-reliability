# Deney sonucu: manual × node-freeze

- Başlangıç: 2026-12-19T16:51:55+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-0 → pg-exp-1 | 0.249 | **36.358** | 36.155 | 36.155 | 36.271 | 36.271 | 81.57 | 1208 | 18 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 36.36 · 36.36 · 36.36–36.36
- `outage_window_s`: n=1 · 36.16 · 36.16 · 36.16–36.16
- `max_commit_gap_s`: n=1 · 36.16 · 36.16 · 36.16–36.16
- `primary_switched_s`: n=1 · 36.27 · 36.27 · 36.27–36.27
- `full_recovery_s`: n=1 · 81.57 · 81.57 · 81.57–81.57
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.02 · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Failover'ı runbook yaptı.** Koşu 1: 30,0 s tepki + 4,9 s betik (promote bitene kadar).
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
