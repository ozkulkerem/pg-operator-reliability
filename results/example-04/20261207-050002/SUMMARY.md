# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-07T05:00:03+03:00 · Tekrar: 1 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 0, 'synchronous': {'dataDurability': 'required', 'failoverQuorum': False, 'method': 'any', 'number': 1}, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-2'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-2 → pg-exp-1 | 0.449 | **111.209** | 110.802 | 110.802 | 88.416 | 105.599 | 118.564 | 413 | 640 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=1 · 111.21 · 111.21 · 111.21–111.21
- `outage_window_s`: n=1 · 110.80 · 110.80 · 110.80–110.80
- `max_commit_gap_s`: n=1 · 110.80 · 110.80 · 110.80–110.80
- `primary_switched_s`: n=1 · 105.60 · 105.60 · 105.60–105.60
- `full_recovery_s`: n=1 · 118.56 · 118.56 · 118.56–118.56
- `rpo_lost_count`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `split_brain_writes`: n=1 · 0.00 · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=1 · 29.21 · 29.21 · 29.21–29.21

## Otomatik ön yorum

- **Çift primary yazması olmadı (smartShutdownTimeout: 0).** İzole primary smart shutdown beklemeden fast shutdown ile kapatıldı: açık bağlantılar hemen kesildi, yeni primary devredeyken eski primary yazma kabul etmedi. Bedeli: yazıcı, yeni primary devreye girene kadar hata aldı (kesinti penceresi koşu 1: 110,8 s). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 29,2 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 110,8 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (CNPG dataDurability: required). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 110,8 s). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md#required-data-durability))
- **Veri kaybı yok.** 1 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
