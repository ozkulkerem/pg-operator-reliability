# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-07T09:29:10+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': {'dataDurability': 'required', 'failoverQuorum': False, 'method': 'any', 'number': 1}, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 0.748 | **215.718** | 215.011 | 215.011 | 87.113 | 209.945 | 226.834 | 539 | 4 | **0** | 0 | 0 |
| 2 | pg-exp-2 → pg-exp-1 | 0.399 | **211.314** | 210.961 | 210.961 | 62.516 | 79.304 | 229.86 | 680 | 1 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 0.399 | **209.243** | 208.89 | 208.89 | 60.14 | 76.855 | 228.295 | 690 | 1 | **0** | 0 | 0 |
| 4 | pg-exp-2 → pg-exp-1 | 0.449 | **211.027** | 210.624 | 210.624 | 61.973 | 78.721 | 239.845 | 871 | 1 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 0.449 | **208.931** | 208.524 | 208.524 | 60.238 | 76.948 | 247.477 | 1073 | 1 | **0** | 0 | 0 |
| 6 | pg-exp-2 → pg-exp-1 | 0.449 | **211.431** | 211.027 | 211.027 | 62.64 | 79.402 | 230.328 | 688 | 1 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 0.499 | **208.817** | 208.365 | 208.365 | 59.793 | 76.523 | 227.405 | 683 | 1 | **0** | 0 | 0 |
| 8 | pg-exp-2 → pg-exp-1 | 0.449 | **211.556** | 211.153 | 211.153 | 62.444 | 79.512 | 230.346 | 681 | 1 | **0** | 0 | 0 |
| 9 | pg-exp-1 → pg-exp-2 | 0.449 | **208.973** | 208.569 | 208.569 | 60.085 | 76.766 | 227.643 | 683 | 1 | **0** | 0 | 0 |
| 10 | pg-exp-2 → pg-exp-1 | 0.449 | **211.466** | 211.063 | 211.063 | 62.388 | 79.149 | 229.946 | 657 | 1 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 210.85 ± 2.08 · [209.36, 212.34] · 211.17 · 208.82–215.72
- `outage_window_s`: n=10 · 210.42 ± 2.01 · [208.98, 211.86] · 210.79 · 208.37–215.01
- `max_commit_gap_s`: n=10 · 210.42 ± 2.01 · [208.98, 211.86] · 210.79 · 208.37–215.01
- `primary_switched_s`: n=10 · 91.31 ± 41.70 · [61.48, 121.14] · 78.94 · 76.52–209.94
- `full_recovery_s`: n=10 · 231.80 ± 6.63 · [227.06, 236.54] · 229.90 · 226.83–247.48
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 209.58 ± 1.46 · [208.54, 210.62] · 209.68 · 207.22–211.09

## Otomatik ön yorum

- **Yazmalar askıda kaldı.** Bazı yazma istekleri ne hata ne başarı döndürerek uzun süre bekledi (en uzun: koşu 1: 207,2 s, koşu 2: 210,9 s, koşu 3: 208,8 s, koşu 4: 210,6 s, koşu 5: 208,5 s, koşu 6: 211,0 s, koşu 7: 208,3 s, koşu 8: 211,1 s, koşu 9: 208,5 s, koşu 10: 211,0 s). Uygulama bu sırada hata görmez, yalnızca bekler; bu yüzden asıl kesinti, hataya bakan kesinti penceresinden değil 'en uzun commit boşluğu'ndan okunmalı (koşu 1: 215,0 s, koşu 2: 211,0 s, koşu 3: 208,9 s, koşu 4: 210,6 s, koşu 5: 208,5 s, koşu 6: 211,0 s, koşu 7: 208,4 s, koşu 8: 211,2 s, koşu 9: 208,6 s, koşu 10: 211,1 s). Uygulamalarda sorgu zaman aşımı kullanmanın önemini gösterir.
- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (CNPG dataDurability: required). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 215,0 s, koşu 2: 211,0 s, koşu 3: 208,9 s, koşu 4: 210,6 s, koşu 5: 208,5 s, koşu 6: 211,0 s, koşu 7: 208,4 s, koşu 8: 211,2 s, koşu 9: 208,6 s, koşu 10: 211,1 s). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md#required-data-durability))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
