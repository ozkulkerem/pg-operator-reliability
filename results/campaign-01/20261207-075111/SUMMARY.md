# Deney sonucu: cnpg × node-freeze

- Başlangıç: 2026-12-07T07:51:11+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 60.167 | None | None | 68.28 | 465 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-2 | 60.599 | **64.766** | 4.215 | 60.147 | 53.896 | 62.48 | 72.639 | 470 | 4 | **0** | 0 | 0 |
| 3 | pg-exp-2 → pg-exp-1 | 60.611 | **63.732** | 3.168 | 60.159 | 45.776 | 62.505 | 70.721 | 452 | 3 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-2 | 60.595 | **68.882** | 8.335 | 60.143 | 54.701 | 63.264 | 78.124 | 497 | 9 | **0** | 0 | 0 |
| 5 | pg-exp-2 → pg-exp-1 | 60.59 | **72.934** | 12.391 | 60.138 | 45.755 | 68.669 | 80.779 | 469 | 12 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-2 | 60.592 | **72.95** | 12.405 | 60.14 | 49.672 | 68.364 | 98.295 | 819 | 12 | **0** | 0 | 0 |
| 7 | pg-exp-2 → pg-exp-1 | 60.576 | **68.867** | 8.338 | 60.124 | 50.791 | 63.626 | 90.558 | 746 | 9 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-2 | 60.553 | **67.769** | 7.263 | 60.151 | 49.639 | 62.496 | 108.345 | 1123 | 7 | **0** | 0 | 0 |
| 9 | pg-exp-2 → pg-exp-1 | 60.677 | **73.029** | 12.398 | 60.125 | 51.149 | 67.888 | 110.653 | 1067 | 12 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-2 | 60.713 | **67.93** | 7.263 | 60.159 | 49.973 | 62.829 | 157.925 | 2114 | 7 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 62.09 ± 22.06 · [46.31, 77.86] · 68.40 · 0.00–73.03
- `outage_window_s`: n=9 · 8.42 ± 3.45 · [5.76, 11.07] · 8.34 · 3.17–12.40
- `max_commit_gap_s`: n=10 · 60.15 ± 0.01 · [60.14, 60.16] · 60.14 · 60.12–60.17
- `primary_switched_s`: n=9 · 64.68 ± 2.75 · [62.56, 66.80] · 63.26 · 62.48–68.67
- `full_recovery_s`: n=10 · 93.63 ± 27.25 · [74.14, 113.13] · 85.67 · 68.28–157.93
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 60.10 ± 0.01 · [60.09, 60.11] · 60.10 · 60.08–60.12

## Otomatik ön yorum

- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 60,1 s, koşu 2: 60,1 s, koşu 3: 60,1 s, koşu 4: 60,1 s, koşu 5: 60,1 s, koşu 6: 60,1 s, koşu 7: 60,1 s, koşu 8: 60,1 s, koşu 9: 60,1 s, koşu 10: 60,1 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 60,2 s, koşu 2: 60,1 s, koşu 3: 60,2 s, koşu 4: 60,1 s, koşu 5: 60,1 s, koşu 6: 60,1 s, koşu 7: 60,1 s, koşu 8: 60,2 s, koşu 9: 60,1 s, koşu 10: 60,2 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
