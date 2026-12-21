# Deney sonucu: cnpg × minor-upgrade

- Başlangıç: 2026-12-20T20:12:24+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | 205.4 | **219.789** | 14.434 | 14.434 | None | None | 220.646 | 4435 | 14 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | 205.099 | **218.488** | 13.435 | 13.435 | None | None | 220.903 | 4462 | 13 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | 204.249 | **216.602** | 12.4 | 12.4 | None | None | 219.456 | 4453 | 12 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | 204.599 | **217.963** | 13.411 | 13.411 | None | None | 220.494 | 4454 | 13 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | 204.65 | **218.029** | 13.424 | 13.424 | None | None | 220.623 | 4456 | 13 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | 204.64 | **219.031** | 14.436 | 14.436 | None | None | 220.455 | 4431 | 14 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | 204.392 | **217.76** | 13.414 | 13.414 | None | None | 220.376 | 4451 | 13 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | 204.499 | **216.868** | 12.416 | 12.416 | None | None | 219.607 | 4456 | 12 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | 204.249 | **217.628** | 13.424 | 13.424 | None | None | 219.556 | 4435 | 13 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | 205.349 | **218.708** | 13.403 | 13.403 | None | None | 221.264 | 4469 | 13 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 218.09 ± 0.96 · [217.40, 218.78] · 218.00 · 216.60–219.79
- `outage_window_s`: n=10 · 13.42 ± 0.68 · [12.94, 13.90] · 13.42 · 12.40–14.44
- `max_commit_gap_s`: n=10 · 13.42 ± 0.68 · [12.94, 13.90] · 13.42 · 12.40–14.44
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 220.34 ± 0.61 · [219.90, 220.77] · 220.47 · 219.46–221.26
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 1.04 ± 0.00 · [1.04, 1.04] · 1.04 · 1.03–1.05

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
