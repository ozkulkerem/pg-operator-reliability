# Deney sonucu: manual × primary-pod-kill

- Başlangıç: 2026-12-19T17:16:43+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.127 | **2.501** | 2.419 | 2.419 | None | None | 5.791 | 426 | 8 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 2.50 · 2.50 · 2.50–2.50
- `outage_window_s`: n=1 · 2.42 · 2.42 · 2.42–2.42
- `max_commit_gap_s`: n=1 · 2.42 · 2.42 · 2.42–2.42
- `primary_switched_s`: —
- `full_recovery_s`: n=1 · 5.79 · 5.79 · 5.79–5.79
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.01 · 2.01 · 2.01–2.01

## Otomatik ön yorum

- **Alarm hiç çalmadı.** Koşu 1: yazmalar, fark etme süresi (30,0 s) dolacak kadar kesintisiz başarısız olmadı. Kimse müdahale etmedi.
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
