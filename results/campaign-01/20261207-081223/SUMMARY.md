# Deney sonucu: cnpg × node-freeze

- Başlangıç: 2026-12-07T08:12:23+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-2 | 0.25 | **66.905** | 66.701 | 66.701 | None | None | 65.594 | 280 | 41 | **0** | 0 | 1 |
| 2 | pg-exp-2 → pg-exp-1 | 0.25 | **70.991** | 70.786 | 70.786 | 54.753 | 67.586 | 159.092 | 2068 | 46 | **0** | 0 | 1 |
| 3 | pg-exp-1 → pg-exp-2 | 0.25 | **72.038** | 71.833 | 71.833 | 50.081 | 67.195 | 238.236 | 3630 | 47 | **0** | 0 | 1 |
| 4 | pg-exp-2 → pg-exp-1 | 0.25 | **65.832** | 65.627 | 65.627 | 51.598 | 62.464 | 240.636 | 3803 | 39 | **0** | 0 | 1 |
| 5 | pg-exp-1 → pg-exp-2 | 0.25 | **67.724** | 67.519 | 67.519 | 55.389 | 62.068 | 358.395 | 6119 | 38 | **0** | 0 | 1 |
| 6 | pg-exp-2 → pg-exp-1 | 0.25 | **67.002** | 66.798 | 66.798 | 46.493 | 63.29 | 220.146 | 3369 | 43 | **0** | 0 | 1 |
| 7 | pg-exp-1 → pg-exp-2 | 0.25 | **75.252** | 75.047 | 75.047 | 45.699 | 69.813 | 88.098 | 563 | 53 | **0** | 0 | 1 |
| 8 | pg-exp-2 → pg-exp-1 | 0.25 | **67.887** | 67.685 | 67.685 | 52.269 | 63.193 | 80.719 | 563 | 42 | **0** | 0 | 1 |
| 9 | pg-exp-1 → pg-exp-2 | 0.25 | **73.088** | 72.884 | 72.884 | 51.148 | 67.891 | 98.262 | 810 | 48 | **0** | 0 | 1 |
| 10 | pg-exp-2 → pg-exp-1 | 0.25 | **65.929** | 65.727 | 65.727 | 47.396 | 62.19 | 90.667 | 801 | 41 | **0** | 0 | 1 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 69.26 ± 3.32 · [66.89, 71.64] · 67.81 · 65.83–75.25
- `outage_window_s`: n=10 · 69.06 ± 3.32 · [66.69, 71.43] · 67.60 · 65.63–75.05
- `max_commit_gap_s`: n=10 · 69.06 ± 3.32 · [66.69, 71.43] · 67.60 · 65.63–75.05
- `primary_switched_s`: n=9 · 65.08 ± 3.00 · [62.77, 67.38] · 63.29 · 62.07–69.81
- `full_recovery_s`: n=10 · 163.98 ± 96.86 · [94.70, 233.27] · 128.68 · 65.59–358.39
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.02, 2.02] · 2.02 · 2.02–2.02

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Belirsiz yazma var.** Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında koptu): koşu 1: 1, koşu 2: 1, koşu 3: 1, koşu 4: 1, koşu 5: 1, koşu 6: 1, koşu 7: 1, koşu 8: 1, koşu 9: 1, koşu 10: 1. Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
