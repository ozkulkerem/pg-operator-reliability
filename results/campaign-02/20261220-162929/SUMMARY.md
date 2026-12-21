# Deney sonucu: cnpg × chaos-partition-full

- Başlangıç: 2026-12-20T16:29:30+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'ghcr.io/cloudnative-pg/cloudnative-pg:1.30.2', 'postgres_image': 'ghcr.io/cloudnative-pg/postgresql:18.7-system-trixie', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'smart_shutdown_timeout_s': 180, 'synchronous': {'dataDurability': 'required', 'failoverQuorum': False, 'method': 'any', 'number': 1}, 'lease_duration_s': 15, 'lease_holder': 'pg-exp-1'}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-1 → pg-exp-2 | 0.45 | **90.897** | 90.486 | 90.486 | 63.141 | 80.01 | 230.793 | 3105 | 602 | **0** | 0 | 2 |
| 2 | pg-exp-2 → pg-exp-1 | 0.4 | **78.479** | 78.125 | 78.125 | 55.92 | 72.771 | 223.747 | 3211 | 577 | **0** | 0 | 0 |
| 3 | pg-exp-1 → pg-exp-2 | 0.45 | **82.646** | 82.239 | 82.239 | 55.127 | 71.977 | 222.705 | 3120 | 600 | **0** | 0 | 2 |
| 4 | pg-exp-2 → pg-exp-1 | 0.4 | **78.523** | 78.169 | 78.169 | 56.27 | 72.744 | 223.518 | 3217 | 597 | **0** | 0 | 0 |
| 5 | pg-exp-1 → pg-exp-2 | 0.4 | **82.755** | 82.402 | 82.402 | 55.225 | 72.045 | 223.023 | 3123 | 627 | **0** | 0 | 3 |
| 6 | pg-exp-2 → pg-exp-1 | 0.75 | **78.426** | 77.723 | 77.723 | 55.947 | 72.802 | 223.463 | 3225 | 574 | **0** | 0 | 0 |
| 7 | pg-exp-1 → pg-exp-2 | 0.4 | **82.75** | 82.395 | 82.395 | 55.481 | 71.976 | 222.666 | 3116 | 627 | **0** | 0 | 3 |
| 8 | pg-exp-2 → pg-exp-1 | 0.45 | **79.008** | 78.6 | 78.6 | 56.292 | 73.103 | 223.881 | 3201 | 605 | **0** | 0 | 1 |
| 9 | pg-exp-1 → pg-exp-2 | 0.4 | **82.847** | 82.489 | 82.489 | 55.155 | 71.99 | 222.806 | 3101 | 602 | **0** | 0 | 3 |
| 10 | pg-exp-2 → pg-exp-1 | 0.8 | **83.754** | 82.997 | 82.997 | 55.912 | 73.122 | 223.428 | 3105 | 614 | **0** | 0 | 3 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 82.01 ± 3.81 · [79.28, 84.73] · 82.70 · 78.43–90.90
- `outage_window_s`: n=10 · 81.56 ± 3.82 · [78.83, 84.29] · 82.32 · 77.72–90.49
- `max_commit_gap_s`: n=10 · 81.56 ± 3.82 · [78.83, 84.29] · 82.32 · 77.72–90.49
- `primary_switched_s`: n=10 · 73.25 ± 2.42 · [71.52, 74.98] · 72.76 · 71.98–80.01
- `full_recovery_s`: n=10 · 224.00 ± 2.42 · [222.27, 225.74] · 223.45 · 222.67–230.79
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 2.02 ± 0.00 · [2.01, 2.02] · 2.02 · 2.01–2.02

## Otomatik ön yorum

- **Senkron replikasyon veriyi korudu.** Commit, en az bir standby'a ulaşmadan onaylanmadı (CNPG dataDurability: required). Standby'lara ulaşılamadığı için eski primary hiçbir yazmayı onaylamadı; 'kaydedildi' denip kaybolan yazma yok (RPO = 0). Bedeli: yazmalar bekledi ya da hata aldı (en uzun commit boşluğu koşu 1: 90,5 s, koşu 2: 78,1 s, koşu 3: 82,2 s, koşu 4: 78,2 s, koşu 5: 82,4 s, koşu 6: 77,7 s, koşu 7: 82,4 s, koşu 8: 78,6 s, koşu 9: 82,5 s, koşu 10: 83,0 s). ([kaynak](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md#required-data-durability))
- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Belirsiz yazma var.** Bazı yazmalar istemciye hata döndü ama tabloda bulundu (bağlantı commit sırasında koptu): koşu 1: 2, koşu 3: 2, koşu 5: 3, koşu 7: 3, koşu 8: 1, koşu 9: 3, koşu 10: 3. Bu kayıp değil; uygulamanın yeniden denemede çift kayıt yazma riskini gösterir.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
