# Deney sonucu: cnpg × chaos-partition-peers

- Başlangıç: 2026-12-07T11:29:14+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': None, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-2 | None | **0.0** | None | 0.134 | None | None | 60.187 | 1504 | 0 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `outage_window_s`: —
- `max_commit_gap_s`: n=1 · 0.13 · 0.13 · 0.13–0.13
- `primary_switched_s`: —
- `full_recovery_s`: n=1 · 60.19 · 60.19 · 60.19–60.19
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 0.09 · 0.09 · 0.09–0.09

## Otomatik ön yorum

- **Failover olmadı.** Primary standby'lardan ve operatörden koparıldı ama Kubernetes API'ye ulaşabildi. CNPG bir primary'yi ancak API'ye de, diğer sunuculara da ulaşamıyorsa 'izole' sayar; bu yüzden primary canlı sayıldı ve kirasını tuttu, başka sunucu primary olamadı. Yazıcı hiç kesinti görmedi. Bu sırada standby'lar primary'den kopuk olduğu için yeni yazmalar onlara ulaşmadı. ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
