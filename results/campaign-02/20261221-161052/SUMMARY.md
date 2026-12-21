# Deney sonucu: manual × restore-pitr

- Başlangıç: 2026-12-21T16:10:54+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'none (StatefulSet + runbook)', 'postgres_image': 'docker.io/library/postgres:18.7-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': None, 'synchronous': None, 'lease_duration_s': None, 'lease_holder': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 0.169 | **23.185** | 23.062 | 23.062 | None | None | 32.456 | 1958 | 46 | **456** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 0.138 | **23.217** | 23.124 | 23.124 | None | None | 32.698 | 1961 | 50 | **454** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 0.132 | **22.054** | 21.968 | 21.968 | None | None | 32.816 | 1987 | 47 | **455** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 0.151 | **22.084** | 21.978 | 21.978 | None | None | 33.248 | 1987 | 48 | **455** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 0.132 | **22.064** | 21.979 | 21.979 | None | None | 32.942 | 1984 | 48 | **455** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 0.147 | **21.149** | 21.047 | 21.047 | None | None | 32.583 | 1997 | 47 | **455** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 0.149 | **21.103** | 21.0 | 21.0 | None | None | 32.715 | 1998 | 47 | **455** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 0.172 | **22.176** | 22.045 | 22.045 | None | None | 32.494 | 1971 | 50 | **456** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 0.179 | **22.255** | 22.117 | 22.117 | None | None | 32.221 | 1960 | 50 | **455** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 0.154 | **22.384** | 22.271 | 22.271 | None | None | 31.437 | 1944 | 48 | **455** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 22.17 ± 0.70 · [21.67, 22.67] · 22.13 · 21.10–23.22
- `outage_window_s`: n=10 · 22.06 ± 0.70 · [21.56, 22.56] · 22.01 · 21.00–23.12
- `max_commit_gap_s`: n=10 · 22.06 ± 0.70 · [21.56, 22.56] · 22.01 · 21.00–23.12
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 32.56 ± 0.49 · [32.21, 32.91] · 32.64 · 31.44–33.25
- `rpo_lost_count`: n=10 · 455.10 ± 0.57 · [454.69, 455.51] · 455.00 · 454.00–456.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.01 · [2.02, 2.02] · 2.02 · 2.01–2.03

## Otomatik ön yorum

- **PITR doğru.** Hedef andan önce onaylanıp geri gelmeyen yazma: 0. Hedeften sonra başlayıp geri gelen yazma: 0. Tablodaki 'RPO kayıp' sayısı hedeften sonraki yazmalardır; geri yükleme onları bilerek dışarıda bırakır, veri kaybı sayılmaz.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
