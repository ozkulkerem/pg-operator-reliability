# Toplu koşu raporu: campaign-02

> Otomatik üretildi (`python -m pgrel.report campaign-02`). Her hücre: ortalama ± standart sapma [%95 güven aralığı, Student t] · medyan · en az–en çok (n = koşu sayısı). Süreler saniye; T0 = arıza anı.
> Ham veri: `results/campaign-02/<deney>/run-NN/`. Ortam: lokal Kind kümesi; sayılar aynı koşullardaki karşılaştırma için anlamlıdır, mutlak değer değildir.

## Durum

| Senaryo | Durum | Koşu | Yinelenen hata | Deney klasörü |
|---|---|---|---|---|
| percona-pod-kill | done  | 10/10 | 0 | 20261220-034038 |
| cnpg-pod-kill | done  | 10/10 | 0 | 20261220-034819 |
| manual-pod-kill | done  | 10/10 | 0 | 20261220-035958 |
| manual-pod-kill-chaos | done  | 10/10 | 0 | 20261220-040754 |
| percona-pod-kill-chaos | done  | 10/10 | 0 | 20261220-041544 |
| cnpg-pod-kill-chaos | done  | 10/10 | 0 | 20261220-042402 |
| cnpg-pod-delete | done  | 10/10 | 0 | 20261220-043546 |
| percona-pod-delete | done  | 10/10 | 0 | 20261220-051407 |
| manual-pod-delete | done  | 10/10 | 0 | 20261220-052226 |
| manual-node-freeze-fast | done  | 10/10 | 0 | 20261220-053024 |
| manual-node-freeze-slow | done  | 10/10 | 0 | 20261220-072025 |
| percona-node-freeze | done  | 10/10 | 0 | 20261220-091025 |
| cnpg-node-freeze | done  | 10/10 | 0 | 20261220-110045 |
| cnpg-partition-peers | done  | 10/10 | 0 | 20261220-135209 |
| percona-partition-peers | done  | 10/10 | 0 | 20261220-141322 |
| manual-partition-peers | done  | 10/10 | 0 | 20261220-143659 |
| manual-partition-async | done  | 10/10 | 0 | 20261220-145936 |
| percona-partition-async | done  | 10/10 | 0 | 20261220-152203 |
| cnpg-partition-async | done  | 10/10 | 0 | 20261220-154530 |
| cnpg-partition-sync | done  | 10/10 | 0 | 20261220-162929 |
| percona-partition-sync | done  | 10/10 | 0 | 20261220-171259 |
| manual-partition-sync-fast | done  | 10/10 | 0 | 20261220-173611 |
| manual-partition-sync-slow | done  | 10/10 | 0 | 20261220-181523 |
| manual-upgrade-restart | done  | 10/10 | 0 | 20261220-191251 |
| manual-upgrade-switchover | done  | 10/10 | 0 | 20261220-192620 |
| percona-upgrade-switchover | done  | 10/10 | 0 | 20261220-193937 |
| cnpg-upgrade-restart | done  | 10/10 | 0 | 20261220-201155 |
| cnpg-upgrade-switchover | done  | 10/10 | 0 | 20261220-210725 |
| cnpg-backup | done  | 10/10 | 0 | 20261220-213354 |
| percona-backup | done  | 10/10 | 0 | 20261220-224729 |
| manual-backup | done  | 10/10 | 0 | 20261221-001237 |
| manual-restore-delete | done  | 10/10 | 0 | 20261221-011031 |
| percona-restore-delete | done  | 10/10 | 0 | 20261221-032004 |
| cnpg-restore-delete | done  | 10/10 | 0 | 20261221-060225 |
| cnpg-restore-crash | done  | 10/10 | 0 | 20261221-084145 |
| percona-restore-crash | done  | 10/10 | 0 | 20261221-112044 |
| manual-restore-crash | done  | 10/10 | 0 | 20261221-140059 |
| manual-restore-pitr | done  | 10/10 | 0 | 20261221-161052 |
| percona-restore-pitr | done  | 10/10 | 0 | 20261221-171402 |
| cnpg-restore-pitr | done  | 10/10 | 0 | 20261221-185046 |

## Pod öldürme (sert)

**Ne yapılıyor?** Primary'nin pod'u bekleme süresi tanınmadan silinir.

**Neden?** Tek bir sunucu süreci aniden gider, makine sağlam kalır.

| Ölçüt | Percona | CNPG | Elle |
|---|---|---|---|
| En uzun commit boşluğu (s) | 4,2 ± 1,2 [3,3; 5,0] · medyan 3,3 · 3,2–5,8 (n=10) | 18,9 ± 0,7 [18,4; 19,3] · medyan 18,5 · 17,7–19,6 (n=10) | 2,4 ± 0,0 [2,4; 2,4] · medyan 2,4 · 2,4–2,5 (n=10) |
| RTO, yazma (s) | 4,5 ± 1,2 [3,6; 5,3] · medyan 3,7 · 3,3–6,1 (n=10) | 20,9 ± 0,7 [20,5; 21,4] · medyan 20,6 · 19,8–21,7 (n=10) | 2,5 ± 0,0 [2,5; 2,5] · medyan 2,5 · 2,4–2,5 (n=10) |
| Yeni primary devrede (s) | 1,7 ± 0,3 [1,4; 2,0] · medyan 1,6 · 1,5–2,1 (n=6) | 19,6 ± 0,1 [19,5; 19,7] · medyan 19,6 · 19,5–19,9 (n=10) | — |
| Tam toparlanma, T2 (s) | 8,1 ± 0,5 [7,7; 8,5] · medyan 8,1 · 7,5–9,1 (n=10) | 30,7 ± 0,0 [30,6; 30,7] · medyan 30,7 · 30,6–30,7 (n=10) | 5,7 ± 0,1 [5,6; 5,8] · medyan 5,7 · 5,4–5,8 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Nöbetçi ne yaptı | — | — | alarm çalmadı (10) |

## Pod öldürme (Chaos Mesh ile)

**Ne yapılıyor?** Aynı arıza, bu kez Chaos Mesh verir.

**Neden?** Arızayı verme yönteminin sonucu değiştirip değiştirmediğini gösterir.

| Ölçüt | Elle | Percona | CNPG |
|---|---|---|---|
| En uzun commit boşluğu (s) | 2,5 ± 0,3 [2,3; 2,8] · medyan 2,4 · 2,3–3,4 (n=10) | 3,7 ± 0,9 [3,0; 4,3] · medyan 3,3 · 3,2–5,4 (n=10) | 18,2 ± 0,7 [17,7; 18,7] · medyan 18,1 · 17,5–19,6 (n=10) |
| RTO, yazma (s) | 2,8 ± 0,3 [2,5; 3,0] · medyan 2,7 · 2,6–3,7 (n=10) | 4,2 ± 0,9 [3,5; 4,8] · medyan 3,8 · 3,6–5,9 (n=10) | 20,4 ± 0,7 [19,9; 20,9] · medyan 20,3 · 19,7–21,8 (n=10) |
| Yeni primary devrede (s) | — | 1,8 ± 0,3 [1,6; 2,0] · medyan 1,7 · 1,6–2,1 (n=8) | 19,7 ± 0,1 [19,7; 19,7] · medyan 19,7 · 19,6–19,8 (n=10) |
| Tam toparlanma, T2 (s) | 5,8 ± 0,0 [5,8; 5,8] · medyan 5,8 · 5,8–5,8 (n=10) | 8,8 ± 1,9 [7,4; 10,1] · medyan 8,2 · 7,7–14,2 (n=10) | 30,7 ± 0,4 [30,4; 31,0] · medyan 30,5 · 30,4–31,3 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Nöbetçi ne yaptı | alarm çalmadı (10) | — | — |

## Pod'u düzgün kapatma

**Ne yapılıyor?** Primary'nin pod'u normal komutla silinir; PostgreSQL'e kapanması için süre tanınır.

**Neden?** Bakım için bir makineyi boşaltmaya benzer. Planlı bir işin ne kadar kesinti yarattığını gösterir.

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| En uzun commit boşluğu (s) | 2,5 ± 0,7 [2,0; 3,0] · medyan 2,2 · 2,1–4,2 (n=10) | 3,1 ± 0,4 [2,8; 3,3] · medyan 3,2 · 2,3–3,4 (n=10) | 3,1 ± 0,5 [2,7; 3,4] · medyan 3,3 · 2,3–3,5 (n=10) |
| RTO, yazma (s) | 182,9 ± 0,7 [182,4; 183,4] · medyan 182,7 · 182,5–184,7 (n=10) | 3,4 ± 0,4 [3,1; 3,7] · medyan 3,5 · 2,6–3,8 (n=10) | 3,1 ± 0,5 [2,8; 3,5] · medyan 3,4 · 2,4–3,6 (n=10) |
| Yeni primary devrede (s) | 182,3 ± 0,3 [182,1; 182,5] · medyan 182,3 · 181,8–182,7 (n=10) | 1,7 ± 0,2 [1,6; 1,9] · medyan 1,6 · 1,6–2,2 (n=10) | — |
| Tam toparlanma, T2 (s) | 193,5 ± 0,5 [193,2; 193,8] · medyan 193,6 · 192,9–194,1 (n=10) | 10,2 ± 1,4 [9,3; 11,2] · medyan 9,6 · 9,5–13,8 (n=10) | 5,7 ± 0,0 [5,6; 5,7] · medyan 5,7 · 5,6–5,7 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Nöbetçi ne yaptı | — | — | alarm çalmadı (10) |

## Node dondurma, 10 dakika

**Ne yapılıyor?** Primary'nin çalıştığı makine 10 dakika boyunca dondurulur: hata da vermez, cevap da.

**Neden?** Arızayı fark etmenin zor olduğu durum. Kesintinin ne kadarının karar vermeye gittiğini gösterir.

| Ölçüt | Elle, hızlı ekip | Elle, yavaş ekip | Percona | CNPG |
|---|---|---|---|---|
| En uzun commit boşluğu (s) | 64,2 ± 1,0 [63,5; 65,0] · medyan 63,8 · 63,3–65,4 (n=10) | 305,5 ± 1,3 [304,5; 306,4] · medyan 305,9 · 303,5–306,9 (n=10) | 28,2 ± 3,5 [25,6; 30,7] · medyan 28,1 · 24,1–34,2 (n=10) | 71,0 ± 2,3 [69,3; 72,6] · medyan 71,8 · 65,7–72,9 (n=10) |
| RTO, yazma (s) | 64,4 ± 1,0 [63,7; 65,1] · medyan 64,0 · 63,4–65,6 (n=10) | 305,6 ± 1,3 [304,7; 306,6] · medyan 306,1 · 303,7–307,1 (n=10) | 28,3 ± 3,5 [25,8; 30,8] · medyan 28,3 · 24,3–34,3 (n=10) | 71,1 ± 2,3 [69,5; 72,8] · medyan 71,9 · 65,9–73,0 (n=10) |
| Yeni primary devrede (s) | 64,7 ± 1,0 [64,0; 65,4] · medyan 64,2 · 63,2–66,1 (n=10) | 305,7 ± 1,2 [304,9; 306,6] · medyan 306,1 · 303,9–307,5 (n=10) | 27,4 ± 3,2 [25,1; 29,7] · medyan 27,5 · 23,9–32,9 (n=10) | 65,4 ± 2,2 [63,8; 66,9] · medyan 66,2 · 60,4–67,7 (n=10) |
| Tam toparlanma, T2 (s) | 622,2 ± 0,5 [621,8; 622,5] · medyan 621,9 · 621,7–623,0 (n=10) | 621,9 ± 0,3 [621,6; 622,1] · medyan 621,7 · 621,6–622,7 (n=10) | 620,9 ± 3,2 [618,7; 623,2] · medyan 621,3 · 612,8–624,9 (n=10) | — |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 | 10/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Alarm anı (s) | 30,3 ± 0,0 [30,3; 30,3] · medyan 30,3 · 30,3–30,3 (n=10) | 60,8 ± 0,5 [60,4; 61,2] · medyan 60,4 · 60,3–61,5 (n=10) | — | — |
| Nöbetçi ne yaptı | failover yaptı (10) | failover yaptı (10) | — | — |

## Ağ ayrımı: yalnız komşular, 90 s, asenkron

**Ne yapılıyor?** Primary 90 saniye boyunca kopyalardan ve operatörden koparılır; Kubernetes API'ye ulaşmaya devam eder.

**Neden?** Kısmi bir ağ sorununda gereksiz yere failover yapılıp yapılmadığını gösterir.

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| En uzun commit boşluğu (s) | 0,1 ± 0,0 [0,1; 0,1] · medyan 0,1 · 0,1–0,1 (n=10) | 0,1 ± 0,0 [0,1; 0,1] · medyan 0,1 · 0,1–0,1 (n=10) | 0,1 ± 0,0 [0,1; 0,1] · medyan 0,1 · 0,1–0,1 (n=10) |
| RTO, yazma (s) | 0,0 ± 0,0 [0,0; 0,0] · medyan 0,0 · 0,0–0,0 (n=10) | 0,0 ± 0,0 [0,0; 0,0] · medyan 0,0 · 0,0–0,0 (n=10) | 0,0 ± 0,0 [0,0; 0,0] · medyan 0,0 · 0,0–0,0 (n=10) |
| Tam toparlanma, T2 (s) | 90,5 ± 0,4 [90,2; 90,8] · medyan 90,3 · 90,2–91,1 (n=10) | 102,0 ± 0,9 [101,3; 102,6] · medyan 102,1 · 99,5–102,5 (n=10) | 96,4 ± 0,1 [96,3; 96,5] · medyan 96,4 · 96,2–96,5 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Nöbetçi ne yaptı | — | — | alarm çalmadı (10) |

## Tam ağ ayrımı, 90 s, asenkron

**Ne yapılıyor?** Primary kopyalardan, operatörden ve Kubernetes API'den koparılır. Yazıcı ona ulaşmaya devam eder.

**Neden?** Split-brain testi: eski primary'nin onayladığı yazmalar kaybolabilir.

| Ölçüt | Elle | Percona | CNPG |
|---|---|---|---|
| En uzun commit boşluğu (s) | 0,1 ± 0,0 [0,1; 0,1] · medyan 0,1 · 0,1–0,1 (n=10) | 13,4 ± 0,3 [13,1; 13,6] · medyan 13,4 · 12,9–13,7 (n=10) | 0,3 ± 0,1 [0,2; 0,3] · medyan 0,3 · 0,1–0,5 (n=10) |
| RTO, yazma (s) | 0,0 ± 0,0 [0,0; 0,0] · medyan 0,0 · 0,0–0,0 (n=10) | 27,9 ± 2,2 [26,3; 29,4] · medyan 27,8 · 24,5–31,2 (n=10) | 205,6 ± 3,4 [203,1; 208,0] · medyan 204,6 · 203,1–215,0 (n=10) |
| Yeni primary devrede (s) | — | 28,0 ± 2,2 [26,4; 29,6] · medyan 27,8 · 24,6–31,1 (n=10) | 73,4 ± 3,5 [70,9; 76,0] · medyan 72,5 · 70,7–83,2 (n=10) |
| Tam toparlanma, T2 (s) | 96,4 ± 0,3 [96,2; 96,6] · medyan 96,4 · 96,0–96,8 (n=10) | 99,8 ± 3,1 [97,6; 102,0] · medyan 98,5 · 96,3–106,0 (n=10) | 224,1 ± 3,5 [221,6; 226,5] · medyan 223,2 · 221,6–233,7 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 282 ± 43 [251; 313] · medyan 281 · 210–341 (n=10) | 4089 ± 52 [4052; 4127] · medyan 4076 · 4052–4231 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 2640 ± 4 [2637; 2643] · medyan 2640 · 2633–2646 (n=10) |
| Nöbetçi ne yaptı | alarm çalmadı (10) | — | — |

## Tam ağ ayrımı, 90 s, senkron

**Ne yapılıyor?** Aynı ayrım, ama her yazma en az bir kopyanın onayını bekler.

**Neden?** Senkron replikasyonun kaybı önleyip önlemediğini ve bunun kesinti olarak bedelini gösterir.

| Ölçüt | CNPG | Percona | Elle, hızlı ekip | Elle, yavaş ekip |
|---|---|---|---|---|
| En uzun commit boşluğu (s) | 81,6 ± 3,8 [78,8; 84,3] · medyan 82,3 · 77,7–90,5 (n=10) | 29,2 ± 2,9 [27,1; 31,3] · medyan 29,3 · 24,7–33,4 (n=10) | 67,5 ± 0,8 [66,9; 68,1] · medyan 67,1 · 66,8–69,3 (n=10) | 95,6 ± 0,1 [95,6; 95,7] · medyan 95,6 · 95,5–95,8 (n=10) |
| RTO, yazma (s) | 82,0 ± 3,8 [79,3; 84,7] · medyan 82,7 · 78,4–90,9 (n=10) | 29,5 ± 2,9 [27,4; 31,6] · medyan 29,6 · 25,0–33,8 (n=10) | 68,0 ± 0,8 [67,4; 68,6] · medyan 67,6 · 67,2–69,7 (n=10) | 96,1 ± 0,1 [96,0; 96,2] · medyan 96,1 · 96,0–96,4 (n=10) |
| Yeni primary devrede (s) | 73,3 ± 2,4 [71,5; 75,0] · medyan 72,8 · 72,0–80,0 (n=10) | 29,6 ± 2,9 [27,5; 31,7] · medyan 29,5 · 25,1–33,8 (n=10) | 65,9 ± 0,5 [65,6; 66,3] · medyan 65,8 · 65,4–66,9 (n=10) | — |
| Tam toparlanma, T2 (s) | 224,0 ± 2,4 [222,3; 225,7] · medyan 223,4 · 222,7–230,8 (n=10) | 97,8 ± 1,1 [97,0; 98,6] · medyan 97,8 · 96,0–99,6 (n=10) | 195,5 ± 0,2 [195,4; 195,7] · medyan 195,5 · 195,2–195,8 (n=10) | 96,3 ± 0,2 [96,2; 96,5] · medyan 96,4 · 96,1–96,6 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 2 ± 1 [1; 3] · medyan 2 · 0–3 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [-0; 0] · medyan 0 · 0–1 (n=10) | 47 ± 0 [47; 47] · medyan 47 · 47–47 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Alarm anı (s) | — | — | 30,9 ± 0,4 [30,6; 31,2] · medyan 30,7 · 30,7–31,7 (n=10) | 60,9 ± 0,3 [60,7; 61,2] · medyan 60,8 · 60,8–61,9 (n=10) |
| Nöbetçi ne yaptı | — | — | failover yaptı (10) | kendiliğinden döndü (10) |

## Küçük sürüm yükseltme (18.6 → 18.7)

**Ne yapılıyor?** Üç sunucu teker teker yeni sürüme geçirilir: önce kopyalar, en son primary.

**Neden?** Arıza değil, düzenli bakım. Yükseltme sırasında uygulamanın ne kadar durduğunu gösterir.

| Ölçüt | Elle, yerinde | Elle, geçişle | Percona, geçişle | CNPG, yerinde | CNPG, geçişle |
|---|---|---|---|---|---|
| En uzun commit boşluğu (s) | 2,6 ± 0,4 [2,3; 2,8] · medyan 2,4 · 2,3–3,6 (n=10) | 1,2 ± 0,2 [1,1; 1,4] · medyan 1,2 · 0,8–1,5 (n=10) | 1,8 ± 0,8 [1,3; 2,4] · medyan 1,4 · 1,2–3,2 (n=10) | 13,4 ± 0,7 [12,9; 13,9] · medyan 13,4 · 12,4–14,4 (n=10) | 4,2 ± 0,4 [3,9; 4,5] · medyan 4,1 · 3,9–5,2 (n=10) |
| Hatalı yazma denemesi | 8 ± 2 [7; 9] · medyan 8 · 6–11 (n=10) | 23 ± 4 [20; 26] · medyan 22 · 14–29 (n=10) | 25 ± 4 [22; 28] · medyan 24 · 22–36 (n=10) | 13 ± 1 [13; 13] · medyan 13 · 12–14 (n=10) | 20 ± 2 [19; 22] · medyan 20 · 16–23 (n=10) |
| Tam toparlanma, T2 (s) | 10,5 ± 0,5 [10,1; 10,9] · medyan 10,2 · 10,1–11,5 (n=10) | 8,8 ± 1,5 [7,7; 9,9] · medyan 8,3 · 7,5–11,4 (n=10) | 32,0 ± 0,8 [31,4; 32,6] · medyan 31,8 · 31,0–33,3 (n=10) | 220,3 ± 0,6 [219,9; 220,8] · medyan 220,5 · 219,5–221,3 (n=10) | 50,2 ± 0,9 [49,6; 50,8] · medyan 50,3 · 48,5–51,2 (n=10) |
| Geride kalan kopya (koşu) | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Yük altında tam yedek

**Ne yapılıyor?** Yazıcı çalışırken tam yedek istenir. Yedekler varsayılan checkpoint ayarıyla alınır.

**Neden?** Yedeğin ne kadar sürdüğünü ve yazmaları yavaşlatıp yavaşlatmadığını gösterir.

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| Yedek süresi (s) | 273,1 ± 0,4 [272,8; 273,4] · medyan 273,1 · 272,3–273,6 (n=10) | 256,6 ± 7,7 [251,1; 262,1] · medyan 258,9 · 246,1–266,9 (n=10) | 217,2 ± 0,3 [217,0; 217,4] · medyan 217,2 · 216,7–217,5 (n=10) |
| Yazma gecikmesi p99, önce (ms) | 5,2 ± 1,5 [4,1; 6,3] · medyan 5,9 · 3,2–6,8 (n=10) | 5,3 ± 1,6 [4,1; 6,4] · medyan 6,0 · 3,4–6,9 (n=10) | 5,1 ± 1,6 [4,0; 6,2] · medyan 5,3 · 3,2–6,9 (n=10) |
| Yazma gecikmesi p99, yedek sırasında (ms) | 5,4 ± 1,4 [4,4; 6,4] · medyan 6,2 · 3,3–6,6 (n=10) | 6,4 ± 0,9 [5,8; 7,1] · medyan 6,6 · 4,2–7,3 (n=10) | 5,8 ± 0,9 [5,1; 6,4] · medyan 6,0 · 3,2–6,5 (n=10) |
| En uzun yazma, yedek sırasında (ms) | 73,9 ± 30,5 [52,1; 95,7] · medyan 82,3 · 26,6–123,7 (n=10) | 111,4 ± 46,8 [77,9; 144,9] · medyan 110,4 · 37,1–182,5 (n=10) | 127,6 ± 41,1 [98,2; 157,0] · medyan 132,5 · 34,6–197,4 (n=10) |
| Hatalı yazma denemesi | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Felaket: küme zorla silindi

**Ne yapılıyor?** Bütün küme diskleriyle birlikte zorla silinir, yedek ve WAL arşivinden yeniden kurulur.

**Neden?** Kazayla silinen bir küme gibi. Pod'lara tanınan kısa kapanma süresinde son WAL'ın arşive yetişip yetişmediğini gösterir.

| Ölçüt | Elle | Percona | CNPG |
|---|---|---|---|
| Kaybolan onaylı yazma | 182 ± 396 [-101; 466] · medyan 0 · 0–1116 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 3869 ± 1755 [2614; 5125] · medyan 4432 · 784–5956 (n=10) |
| Kaybın kapsadığı süre (s) | 9,1 ± 19,7 [-5,0; 23,2] · medyan 0,0 · 0,0–55,7 (n=10) | 0,0 ± 0,0 [0,0; 0,0] · medyan 0,0 · 0,0–0,0 (n=10) | 192,0 ± 87,7 [129,3; 254,7] · medyan 219,8 · 38,1–296,5 (n=10) |
| Silinmesi (s) | 0,7 ± 0,1 [0,7; 0,8] · medyan 0,7 · 0,6–0,8 (n=10) | 2,3 ± 1,2 [1,5; 3,2] · medyan 2,4 · 1,0–3,5 (n=10) | 0,6 ± 0,1 [0,6; 0,7] · medyan 0,6 · 0,6–0,7 (n=10) |
| Geri yükleme (s) | 30,3 ± 0,4 [30,0; 30,5] · medyan 30,2 · 29,7–30,8 (n=10) | 59,3 ± 3,1 [57,1; 61,5] · medyan 60,2 · 54,0–63,0 (n=10) | 87,1 ± 2,6 [85,3; 88,9] · medyan 86,6 · 84,1–91,5 (n=10) |
| Tam toparlanma, T2 (s) | 32,6 ± 0,4 [32,3; 32,8] · medyan 32,6 · 32,1–33,1 (n=10) | 62,0 ± 3,0 [59,8; 64,2] · medyan 62,8 · 56,6–65,7 (n=10) | 88,7 ± 2,5 [86,9; 90,5] · medyan 88,1 · 85,7–93,0 (n=10) |
| RTO, yazma (s) | 21,9 ± 1,1 [21,1; 22,7] · medyan 21,2 · 21,0–23,2 (n=10) | 41,4 ± 2,7 [39,5; 43,3] · medyan 42,3 · 36,9–44,5 (n=10) | 48,5 ± 0,9 [47,9; 49,1] · medyan 48,7 · 47,2–49,4 (n=10) |

## Felaket: ani çökme

**Ne yapılıyor?** Bütün sunucular aynı anda donar, sonra küme diskleriyle silinir ve arşivden yeniden kurulur.

**Neden?** Elektrik kesintisi gibi: kimse son WAL'ı arşivleyemez. Kaybı arşivleme aralığı belirler (CNPG 300 s, Percona 60 s, elle 60 s).

| Ölçüt | CNPG | Percona | Elle |
|---|---|---|---|
| Kaybolan onaylı yazma | 3851 ± 1741 [2606; 5096] · medyan 4404 · 814–5933 (n=10) | 468 ± 337 [227; 709] · medyan 396 · 41–1042 (n=10) | 649 ± 372 [383; 915] · medyan 668 · 30–1124 (n=10) |
| Kaybın kapsadığı süre (s) | 192,3 ± 87,0 [130,0; 254,5] · medyan 219,9 · 40,4–296,4 (n=10) | 23,1 ± 16,8 [11,0; 35,1] · medyan 19,5 · 1,7–51,8 (n=10) | 32,2 ± 18,6 [18,9; 45,5] · medyan 33,1 · 1,2–55,9 (n=10) |
| Silinmesi (s) | 0,8 ± 0,0 [0,8; 0,9] · medyan 0,8 · 0,8–0,9 (n=10) | 2,9 ± 1,1 [2,1; 3,6] · medyan 3,6 · 1,2–3,8 (n=10) | 0,9 ± 0,0 [0,8; 0,9] · medyan 0,8 · 0,8–1,0 (n=10) |
| Geri yükleme (s) | 87,7 ± 2,4 [86,0; 89,4] · medyan 87,8 · 83,8–91,0 (n=10) | 60,8 ± 3,6 [58,3; 63,4] · medyan 61,4 · 55,6–65,1 (n=10) | 30,9 ± 2,8 [28,9; 32,8] · medyan 30,2 · 28,8–38,5 (n=10) |
| Tam toparlanma, T2 (s) | 89,5 ± 2,4 [87,8; 91,2] · medyan 89,6 · 85,6–92,8 (n=10) | 64,1 ± 3,5 [61,6; 66,6] · medyan 65,3 · 57,5–68,4 (n=10) | 33,3 ± 2,7 [31,3; 35,3] · medyan 32,7 · 31,1–40,8 (n=10) |
| RTO, yazma (s) | 48,3 ± 1,9 [46,9; 49,7] · medyan 48,9 · 43,9–50,6 (n=10) | 42,7 ± 3,2 [40,4; 44,9] · medyan 44,1 · 37,3–45,9 (n=10) | 30,4 ± 0,0 [30,4; 30,5] · medyan 30,4 · 30,4–30,5 (n=10) |

## Belirli bir ana dönme (PITR)

**Ne yapılıyor?** Küme silinir ve seçilen bir ana kadar geri kurulur.

**Neden?** Yanlışlıkla silinen bir tablo gibi insan hatalarının öncesine dönmeyi sınar.

| Ölçüt | Elle | Percona | CNPG |
|---|---|---|---|
| Hedeften önce olup gelmeyen | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Hedeften sonra olup gelen | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Geri yükleme (s) | 30,0 ± 0,4 [29,7; 30,3] · medyan 30,1 · 29,0–30,5 (n=10) | 61,0 ± 4,2 [58,0; 64,1] · medyan 60,5 · 55,0–67,8 (n=10) | 87,6 ± 3,2 [85,3; 89,8] · medyan 88,3 · 82,0–92,3 (n=10) |
| Tam toparlanma, T2 (s) | 32,6 ± 0,5 [32,2; 32,9] · medyan 32,6 · 31,4–33,2 (n=10) | 64,1 ± 4,6 [60,9; 67,4] · medyan 63,7 · 57,7–70,8 (n=10) | 89,2 ± 3,2 [87,0; 91,5] · medyan 89,9 · 83,8–94,0 (n=10) |
| RTO, yazma (s) | 22,2 ± 0,7 [21,7; 22,7] · medyan 22,1 · 21,1–23,2 (n=10) | 42,5 ± 3,1 [40,3; 44,7] · medyan 43,0 · 36,8–46,2 (n=10) | 47,0 ± 2,6 [45,1; 48,9] · medyan 47,5 · 41,8–50,2 (n=10) |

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
| Alarm anı (s) | Yalnız elle yönetim: gözcünün alarm verdiği an. Çizgi: alarm çalmadı. |
| Çift primary yazması | Yeni primary varken eski primary'nin onayladığı ve sonra kaybolan yazmalar. |
| Hatalı yazma denemesi | Arıza ya da işlem başladıktan sonra hata alan denemeler. |
| Yedek süresi (s) | Yedeğin istenmesinden tamamlanmasına kadar. |
| Yazma gecikmesi p99, önce (ms) | Yazmaların %99'u bu süreden kısa sürdü; yedekten önce. |
| Yazma gecikmesi p99, yedek sırasında (ms) | Aynı ölçü, yedek alınırken. |
| En uzun yazma, yedek sırasında (ms) | Yedek alınırken en yavaş yazma. |
| Kaybın kapsadığı süre (s) | Kaybolan ilk yazma ile felaket arasındaki süre. 0: felaketten önceki yazmalarda kayıp yok. |
| Silinmesi (s) | Kümenin ve disklerinin silinmesi. |
| Geri yükleme (s) | Yeni kümenin oluşturulmasından tam toparlanmaya kadar. |
| Hedeften önce olup gelmeyen | 0 olmalı: hedef andan önce onaylanan her yazma geri gelmeli. |
| Hedeften sonra olup gelen | 0 olmalı: hedef andan sonraki hiçbir yazma gelmemeli. |
