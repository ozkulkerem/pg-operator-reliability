# Deney sonucu: cnpg × restore-latest-crash

- Başlangıç: 2026-12-20T02:25:39+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.245 | **47.418** | 47.221 | 47.221 | None | None | 87.005 | 11195 | 48 | **4503** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 47.42 · 47.42 · 47.42–47.42
- `outage_window_s`: n=1 · 47.22 · 47.22 · 47.22–47.22
- `max_commit_gap_s`: n=1 · 47.22 · 47.22 · 47.22–47.22
- `primary_switched_s`: —
- `full_recovery_s`: n=1 · 87.00 · 87.00 · 87.00–87.00
- `rpo_lost_count`: n=1 · 4503.00 · 4503.00 · 4503.00–4503.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 2.24 · 2.24 · 2.24–2.24

## Otomatik ön yorum

- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 4503 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
