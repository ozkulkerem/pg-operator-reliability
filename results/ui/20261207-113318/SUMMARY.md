# Deney sonucu: cnpg × node-freeze

- Başlangıç: 2026-12-07T11:33:18+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-1 | 60.801 | **64.942** | 4.187 | 60.211 | 44.226 | 61.1 | 125.375 | 1524 | 4 | **8** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 64.94 · 64.94 · 64.94–64.94
- `outage_window_s`: n=1 · 4.19 · 4.19 · 4.19–4.19
- `max_commit_gap_s`: n=1 · 60.21 · 60.21 · 60.21–60.21
- `primary_switched_s`: n=1 · 61.10 · 61.10 · 61.10–61.10
- `full_recovery_s`: n=1 · 125.38 · 125.38 · 125.38–125.38
- `rpo_lost_count`: n=1 · 8.00 · 8.00 · 8.00–8.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 60.16 · 60.16 · 60.16–60.16

## Otomatik ön yorum

- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 60,2 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 60,2 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 8 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
