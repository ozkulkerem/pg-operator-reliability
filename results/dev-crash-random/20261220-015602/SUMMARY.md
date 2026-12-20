# Deney sonucu: manual × restore-latest-crash

- Başlangıç: 2026-12-20T01:56:02+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.247 | **30.536** | 30.338 | 30.338 | None | None | 31.34 | 10419 | 1 | **684** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 30.54 · 30.54 · 30.54–30.54
- `outage_window_s`: n=1 · 30.34 · 30.34 · 30.34–30.34
- `max_commit_gap_s`: n=1 · 30.34 · 30.34 · 30.34–30.34
- `primary_switched_s`: —
- `full_recovery_s`: n=1 · 31.34 · 31.34 · 31.34–31.34
- `rpo_lost_count`: n=1 · 684.00 · 684.00 · 684.00–684.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 30.11 · 30.11 · 30.11–30.11

## Otomatik ön yorum

- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 30,1 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 30,3 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 684 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
