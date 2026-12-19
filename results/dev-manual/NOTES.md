# Elle yönetim (Örnek 3): deneme koşuları

2026-12-19, 1'er koşu, istemci zaman aşımı 2 s, ısınma 10 s. Ön sonuç; kampanya değil.

**Düzenek:** Resmî `postgres:18.7-trixie` imajı, sade StatefulSet (3 sunucu), operatör yok (`deploy/manual/cluster.yaml`). Nöbetçinin adımları `backend/pgrel/runbook.py`. Motor insan tepki süresi kadar gerçekten bekler, sonra runbook başlar.

| Koşu | Arıza | Tepki süresi | Runbook kararı | RTO (yazma) | Tam toparlanma | Kayıp |
|---|---|---|---|---|---|---|
| `20261219-165016` | Primary pod öldürme | 0 s | failover (promote'a kadar 0,9 s) | 2,4 s | 14,8 s | 0 |
| `20261219-165058` | Primary pod öldürme | 30 s | **failover gerekmedi** | **2,4 s** | 5,2 s | 0 |
| `20261219-165155` | Node dondurma (60 s) | 30 s | failover (4,9 s) | 36,4 s | 81,6 s | 0 |
| `20261219-165343` | Tam ağ ayrımı (60 s) | 30 s | failover gerekmedi | 0,0 s | 60,1 s | 0 |

**Gözlemler:**
- **Pod öldürme:** StatefulSet aynı pod'u aynı diskle geri getirdi; 2,4 s sonra yazma döndü, insan gerekmedi.
  - Koşullar: node ayakta, imaj node'da hazır, veritabanı küçük.
  - İlk saniyede PostgreSQL "the database system is shutting down" cevabını verdi; yani zorla silmede düzgün kapanmaya başlamıştı.
- **Node dondurma:** Kubernetes yardım edemiyor. RTO ≈ tepki süresi + ~5 s betik + ~1,5 s istemcinin yeniden bağlanması. Betik süresinin 4 s'si iki bağlantı denemesinin zaman aşımı.
- **Tam ağ ayrımı:** Uygulama primary'ye ulaşmaya devam ettiği için nöbetçi failover yapmadı; ikinci primary oluşmadı, kayıp olmadı.

**Denemelerde bulunup düzeltilenler** (bundan önceki 4 koşu silindi):
- `pg_terminate_backend` standby'daki walreceiver'ı sonlandırmadı; standby 60 s'lik zaman aşımını bekledi. Runbook artık sürece SIGTERM gönderiyor.
- "Failover gerekmedi" durumunda toparlanma süresi tepki süresini de içeriyordu. Artık kümenin sağlıklı olduğu andan ölçülüyor.

**Sınırlar:**
- Runbook tek seferde ve hatasız çalışan ideal bir insanı temsil eder.
- Eski primary'nin ikinci primary olarak geri gelmesine karşı koruma yok; yalnız Service ona yönlendirmiyor.
- Elle yönetimde sürüm yükseltme, yedekleme ve senkron replikasyon henüz yok.
