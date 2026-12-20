# Toplu koşu raporu: rehearsal-01

> Otomatik üretildi (`python -m pgrel.report rehearsal-01`). Her hücre: ortalama ± standart sapma [%95 güven aralığı, Student t] · medyan · en az–en çok (n = koşu sayısı). Süreler saniye; T0 = arıza anı.
> Ham veri: `results/rehearsal-01/<deney>/run-NN/`. Ortam: lokal Kind kümesi; sayılar aynı koşullardaki karşılaştırma için anlamlıdır, mutlak değer değildir.

## Durum

| Senaryo | Durum | Koşu | Yinelenen hata | Deney klasörü |
|---|---|---|---|---|
| manual-pod-kill-chaos | done  | 1/1 | 0 | 20261220-025509 |
| percona-pod-kill-chaos | done  | 1/1 | 0 | 20261220-025608 |
| cnpg-pod-kill-chaos | done  | 1/1 | 0 | 20261220-025714 |
| cnpg-pod-delete | done  | 1/1 | 0 | 20261220-025852 |
| percona-pod-delete | done  | 1/1 | 0 | 20261220-030244 |
| manual-pod-delete | done  | 1/1 | 0 | 20261220-030355 |
| cnpg-node-freeze | done  | 1/1 | 0 | 20261220-030456 |
| cnpg-partition-peers | done  | 1/1 | 0 | 20261220-032209 |
| percona-partition-peers | done  | 1/1 | 0 | 20261220-032418 |
| manual-partition-peers | done  | 1/1 | 0 | 20261220-032654 |
| manual-partition-sync-fast | done  | 1/1 | 0 | 20261220-032923 |

## Pod öldürme (Chaos Mesh ile)

**Ne yapılıyor?** Aynı arıza, bu kez Chaos Mesh verir.

**Neden?** Arızayı verme yönteminin sonucu değiştirip değiştirmediğini gösterir.

| Ölçüt | Elle | Percona | CNPG |
|---|---|---|---|
| En uzun commit boşluğu (s) | 2,5 (n=1) | 3,2 (n=1) | 18,6 (n=1) |
| RTO, yazma (s) | 2,7 (n=1) | 3,8 (n=1) | 20,8 (n=1) |
| Yeni primary devrede (s) | — | 2,1 (n=1) | 19,9 (n=1) |
| Tam toparlanma, T2 (s) | 5,9 (n=1) | 7,8 (n=1) | 31,6 (n=1) |
| Geride kalan kopya (koşu) | 0/1 | 0/1 | 0/1 |
| Kaybolan onaylı yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Belirsiz yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Nöbetçi ne yaptı | alarm çalmadı (1) | — | — |

## Pod'u düzgün kapatma

**Ne yapılıyor?** Primary'nin pod'u normal komutla silinir; PostgreSQL'e kapanması için süre tanınır.

**Neden?** Bakım için bir makineyi boşaltmaya benzer. Planlı bir işin ne kadar kesinti yarattığını gösterir.

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| En uzun commit boşluğu (s) | 4,2 (n=1) | 3,3 (n=1) | 3,3 (n=1) |
| RTO, yazma (s) | 184,7 (n=1) | 3,6 (n=1) | 3,4 (n=1) |
| Yeni primary devrede (s) | 182,3 (n=1) | 1,5 (n=1) | — |
| Tam toparlanma, T2 (s) | 193,6 (n=1) | 13,9 (n=1) | 5,7 (n=1) |
| Geride kalan kopya (koşu) | 0/1 | 0/1 | 0/1 |
| Kaybolan onaylı yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Belirsiz yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Nöbetçi ne yaptı | — | — | alarm çalmadı (1) |

## Node dondurma, 10 dakika

**Ne yapılıyor?** Primary'nin çalıştığı makine 10 dakika boyunca dondurulur: hata da vermez, cevap da.

**Neden?** Arızayı fark etmenin zor olduğu durum. Kesintinin ne kadarının karar vermeye gittiğini gösterir.

| Ölçüt | CNPG |
|---|---|
| En uzun commit boşluğu (s) | 72,7 (n=1) |
| RTO, yazma (s) | 72,9 (n=1) |
| Yeni primary devrede (s) | 67,2 (n=1) |
| Geride kalan kopya (koşu) | 1/1 |
| Kaybolan onaylı yazma | 0 (n=1) |
| Belirsiz yazma | 0 (n=1) |

## Ağ ayrımı: yalnız komşular, 90 s, asenkron

**Ne yapılıyor?** Primary 90 saniye boyunca kopyalardan ve operatörden koparılır; Kubernetes API'ye ulaşmaya devam eder.

**Neden?** Kısmi bir ağ sorununda gereksiz yere failover yapılıp yapılmadığını gösterir.

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| En uzun commit boşluğu (s) | 0,1 (n=1) | 0,1 (n=1) | 0,1 (n=1) |
| RTO, yazma (s) | 0,0 (n=1) | 0,0 (n=1) | 0,0 (n=1) |
| Tam toparlanma, T2 (s) | 91,0 (n=1) | 101,0 (n=1) | 96,1 (n=1) |
| Geride kalan kopya (koşu) | 0/1 | 0/1 | 0/1 |
| Kaybolan onaylı yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Belirsiz yazma | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Çift primary yazması | 0 (n=1) | 0 (n=1) | 0 (n=1) |
| Nöbetçi ne yaptı | — | — | alarm çalmadı (1) |

## Tam ağ ayrımı, 90 s, senkron

**Ne yapılıyor?** Aynı ayrım, ama her yazma en az bir kopyanın onayını bekler.

**Neden?** Senkron replikasyonun kaybı önleyip önlemediğini ve bunun kesinti olarak bedelini gösterir.

| Ölçüt | Elle, hızlı ekip |
|---|---|
| En uzun commit boşluğu (s) | 67,9 (n=1) |
| RTO, yazma (s) | 68,6 (n=1) |
| Yeni primary devrede (s) | 66,8 (n=1) |
| Tam toparlanma, T2 (s) | 196,0 (n=1) |
| Geride kalan kopya (koşu) | 0/1 |
| Kaybolan onaylı yazma | 0 (n=1) |
| Belirsiz yazma | 0 (n=1) |
| Çift primary yazması | 0 (n=1) |
| Alarm anı (s) | 31,7 (n=1) |
| Nöbetçi ne yaptı | failover yaptı (1) |

## Ölçütler ne anlama geliyor?

| Ölçüt | Anlamı |
|---|---|
| En uzun commit boşluğu (s) | Uygulamanın art arda iki başarılı yazması arasındaki en uzun süre. Kesintinin ana ölçüsü. |
| RTO, yazma (s) | Arızadan, kesinti sonrası ilk başarılı yazmaya kadar geçen süre. Yazmalar hiç hata almadıysa 0. |
| Yeni primary devrede (s) | Başka bir sunucunun primary olduğu an. Çizgi: primary değişmedi. |
| Tam toparlanma, T2 (s) | Kümenin bütün sunucularıyla yeniden hazır olduğu ve bütün kopyaların primary'yi izlediği an. campaign-01'de kopyaların izleyip izlemediği denetlenmiyordu. |
| Geride kalan kopya (koşu) | Küme sağlıklı göründüğü hâlde bir kopyanın primary'yi izlemediği koşu sayısı. Bu koşularda T2 boştur. |
| Kaybolan onaylı yazma | Uygulamaya 'kaydedildi' denmiş ama sonunda tabloda olmayan yazma sayısı (RPO). |
| Belirsiz yazma | Uygulamanın hata aldığı ama aslında kaydedilmiş yazmalar. |
| Nöbetçi ne yaptı | Yalnız elle yönetim. Parantez içi: kaç koşuda. |
| Çift primary yazması | Yeni primary varken eski primary'nin onayladığı ve sonra kaybolan yazmalar. |
| Alarm anı (s) | Yalnız elle yönetim: gözcünün alarm verdiği an. Çizgi: alarm çalmadı. |
