# Deney sonucu: manual × restore-latest-crash

- Başlangıç: 2026-12-21T14:01:13+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.227 | **30.519** | 30.337 | 30.337 | None | None | 33.543 | 10471 | 1 | **713** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 0.24 | **30.436** | 30.244 | 30.244 | None | None | 32.738 | 6755 | 1 | **623** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 0.254 | **30.428** | 30.222 | 30.222 | None | None | 31.099 | 7189 | 1 | **1066** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 0.21 | **30.467** | 30.304 | 30.304 | None | None | 40.813 | 11253 | 1 | **178** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 0.219 | **30.398** | 30.223 | 30.223 | None | None | 32.246 | 10665 | 1 | **932** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 0.25 | **30.414** | 30.211 | 30.211 | None | None | 31.688 | 11342 | 1 | **418** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 0.223 | **30.427** | 30.25 | 30.25 | None | None | 32.072 | 11854 | 1 | **925** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 0.258 | **30.425** | 30.213 | 30.213 | None | None | 32.681 | 9659 | 1 | **1124** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 0.251 | **30.418** | 30.214 | 30.214 | None | None | 32.778 | 8572 | 1 | **30** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 0.252 | **30.421** | 30.209 | 30.209 | None | None | 33.36 | 10233 | 1 | **482** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 30.44 ± 0.03 · [30.41, 30.46] · 30.43 · 30.40–30.52
- `outage_window_s`: n=10 · 30.24 ± 0.04 · [30.21, 30.27] · 30.22 · 30.21–30.34
- `max_commit_gap_s`: n=10 · 30.24 ± 0.04 · [30.21, 30.27] · 30.22 · 30.21–30.34
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 33.30 ± 2.74 · [31.34, 35.26] · 32.71 · 31.10–40.81
- `rpo_lost_count`: n=10 · 649.10 ± 372.20 · [382.86, 915.34] · 668.00 · 30.00–1124.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 30.12 ± 0.02 · [30.11, 30.14] · 30.12 · 30.08–30.15

## Otomatik ön yorum

- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 30,1 s, koşu 2: 30,1 s, koşu 3: 30,1 s, koşu 4: 30,1 s, koşu 5: 30,1 s, koşu 6: 30,1 s, koşu 7: 30,1 s, koşu 8: 30,1 s, koşu 9: 30,1 s, koşu 10: 30,1 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 30,3 s, koşu 2: 30,2 s, koşu 3: 30,2 s, koşu 4: 30,3 s, koşu 5: 30,2 s, koşu 6: 30,2 s, koşu 7: 30,2 s, koşu 8: 30,2 s, koşu 9: 30,2 s, koşu 10: 30,2 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 713 kayıt, koşu 2: 623 kayıt, koşu 3: 1066 kayıt, koşu 4: 178 kayıt, koşu 5: 932 kayıt, koşu 6: 418 kayıt, koşu 7: 925 kayıt, koşu 8: 1124 kayıt, koşu 9: 30 kayıt, koşu 10: 482 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
