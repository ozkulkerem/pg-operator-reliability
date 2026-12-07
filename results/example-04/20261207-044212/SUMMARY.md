# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-07T04:42:13+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 0, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-1 | 29.949 | **107.959** | 78.055 | 78.055 | 89.114 | 105.846 | 118.819 | 1075 | 624 | **589** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 107.96 · 107.96 · 107.96–107.96
- `outage_window_s`: n=1 · 78.06 · 78.06 · 78.06–78.06
- `max_commit_gap_s`: n=1 · 78.06 · 78.06 · 78.06–78.06
- `primary_switched_s`: n=1 · 105.85 · 105.85 · 105.85–105.85
- `full_recovery_s`: n=1 · 118.82 · 118.82 · 118.82–118.82
- `rpo_lost_count`: n=1 · 589.00 · 589.00 · 589.00–589.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 1.05 · 1.05 · 1.05–1.05

## Otomatik ön yorum

- **Çift primary yazması olmadı (smartShutdownTimeout: 0).** İzole primary smart shutdown beklemeden fast shutdown ile kapatıldı: açık bağlantılar hemen kesildi, yeni primary devredeyken eski primary yazma kabul etmedi. Bedeli: yazıcı, yeni primary devreye girene kadar hata aldı (kesinti penceresi koşu 1: 78,1 s). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Ayrım başlar başlamaz yazılanlar da kayboldu.** Ayrımla birlikte standby'lar primary'den koptu; yeni primary devreye girene kadar eski primary'nin onayladığı yazmalar standby'lara hiç ulaşmadı ve kayboldu: koşu 1: 589. PostgreSQL dokümanına göre replikasyon varsayılan olarak asenkrondur; commit edilmiş işlemler standby'a ulaşmadan primary kaybedilirse veri kaybolur. ([kaynak](https://www.postgresql.org/docs/18/warm-standby.html#SYNCHRONOUS-REPLICATION))
- **Veri kaybı var.** Onaylanmış yazmalar kayboldu: koşu 1: 589 kayıt.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
