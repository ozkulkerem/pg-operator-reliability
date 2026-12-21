# Deney sonucu: cnpg × chaos-partition-peers

- Başlangıç: 2026-12-20T13:52:10+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.055 | None | None | 91.017 | 2129 | 0 | **0** | 0 | 0 |
| 2 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.054 | None | None | 91.094 | 2131 | 0 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.06 | None | None | 90.3 | 2114 | 0 | **0** | 0 | 0 |
| 4 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.06 | None | None | 90.353 | 2116 | 0 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.071 | None | None | 90.285 | 2114 | 0 | **0** | 0 | 0 |
| 6 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.055 | None | None | 90.297 | 2114 | 0 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.118 | None | None | 90.195 | 2112 | 0 | **0** | 0 | 0 |
| 8 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.054 | None | None | 90.197 | 2112 | 0 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.065 | None | None | 91.114 | 2131 | 0 | **0** | 0 | 0 |
| 10 | pg-exp-1 → pg-exp-1 | None | **0.0** | None | 0.078 | None | None | 90.185 | 2113 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=10 · 0.07 ± 0.02 · [0.05, 0.08] · 0.06 · 0.05–0.12
- `primary_switched_s`: —
- `full_recovery_s`: n=10 · 90.50 ± 0.40 · [90.22, 90.79] · 90.30 · 90.19–91.11
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.02 ± 0.02 · [0.01, 0.03] · 0.01 · 0.01–0.07

## Otomatik ön yorum

- **Failover olmadı.** Primary standby'lardan ve operatörden koparıldı ama Kubernetes API'ye ulaşabildi. CNPG bir primary'yi ancak API'ye de, diğer sunuculara da ulaşamıyorsa 'izole' sayar; bu yüzden primary canlı sayıldı ve kirasını tuttu, başka sunucu primary olamadı. Yazıcı hiç kesinti görmedi. Bu sırada standby'lar primary'den kopuk olduğu için yeni yazmalar onlara ulaşmadı. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
