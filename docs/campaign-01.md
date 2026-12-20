# Toplu koşu raporu: campaign-01

> Otomatik üretildi (`python -m pgrel.report campaign-01`). Her hücre: ortalama ± standart sapma [%95 güven aralığı, Student t] · medyan · en az–en çok (n = koşu sayısı). Süreler saniye; T0 = arıza anı.
> Ham veri: `results/campaign-01/<deney>/run-NN/`. Ortam: lokal Kind kümesi; sayılar aynı koşullardaki karşılaştırma için anlamlıdır, mutlak değer değildir.

## Bu kampanyanın durumu: ön test

`campaign-01` (2026-12-07, 06:05–10:13) **ön test** olarak kabul edildi (Kerem, 2026-12-07). Tezdeki sonuçlar
bunlardan değil, tüm senaryoların düzeltilmiş protokolle sıfırdan koşulacağı asıl kampanyadan alınacak.
Ön testin amacı aracı, süreleri ve yayılımı görmekti; sayılar yön göstericidir.

### Protokol sapması (düzeltildi)
- Koşular arasında 20 s dinlenme vardı ama **ilk koşudan önce yoktu**. Her senaryonun 1. koşusunda arıza, kümenin
  "sağlıklı" olmasından ~16 s sonra verildi; diğer koşularda ~36 s sonra.
- CNPG'de başka bir CNPG senaryosundan hemen sonra gelen 4 senaryonun hepsinde 1. koşu farklı davrandı:
  - node dondurma (iki senaryo): operatör 60 s'lik dondurma bitene kadar failover başlatmadı, primary değişmedi;
  - tam ağ ayrımı (iki senaryo): operatör failover'ı ~88 s'de başlattı (diğer koşularda ~60–63 s); arıza 90 s'de
    kalkınca yeni primary eski primary'nin smart shutdown'ını bekledi ve ~210 s'de devreye girdi.
- Operatörün neden geç karar verdiği doğrulanmadı (**açık soru**); farkın dinlenme süresiyle ilgisi de henüz yalnız
  zamanlama karşılaştırmasına dayanıyor, ayrı bir deneyle sınanmadı.
- Düzeltme: `run_experiment` artık 1. koşu dahil her koşudan önce dinleniyor.
- Bu yüzden aşağıdaki CNPG node dondurma ve ağ ayrımı tablolarında ortalama/sd bu koşulardan etkilenmiştir
  (örn. node dondurmada "RTO en az 0" ve ağ ayrımında "yeni primary" ortalaması); medyanlar daha temsilidir.

### Ön testte görülen yeni gözlemler (asıl kampanyada yeniden bakılacak)
- **Percona node dondurma (istemci zaman aşımı yok):** 10 koşunun 9'unda 2–3 onaylı yazma kayboldu. Örnek run-01:
  0,3 s'de gönderilen yazma (id 207) 60,4 s'de, node çözülünce onaylandı; ardından 2 yazma daha eski primary'ye gitti.
  Yeni primary 32 s'den beri vardı; bu yazmalar yeni zaman çizgisinde yok. 2 s istemci zaman aşımıyla kayıp 0.
- **Percona pod öldürme:** 10 koşunun 2'sinde (run-09, run-10) primary değişmedi; öldürülen pod yeniden başlayıp
  lider olarak kaldı, yazmalar ~6 s'de döndü. Patroni'nin bunu hangi koşulda yaptığı **açık soru**.
- **CNPG node dondurma:** tam toparlanma (T2) koşudan koşuya uzadı (68 s → 158 s; 2 s zaman aşımlı senaryoda
  358 s'ye kadar). Nedeni **açık soru**.

## Durum

| Senaryo | Durum | Koşu | Yinelenen hata | Deney klasörü |
|---|---|---|---|---|
| percona-pod-kill | done  | 10/10 | 0 | 20261207-060502 |
| percona-node-freeze | done  | 10/10 | 0 | 20261207-062117 |
| percona-node-freeze-to2 | done  | 10/10 | 0 | 20261207-063737 |
| percona-partition-async | done  | 10/10 | 0 | 20261207-065356 |
| percona-partition-sync | done  | 10/10 | 0 | 20261207-071630 |
| cnpg-pod-kill | done  | 10/10 | 0 | 20261207-074026 |
| cnpg-node-freeze | done  | 10/10 | 0 | 20261207-075111 |
| cnpg-node-freeze-to2 | done  | 10/10 | 0 | 20261207-081223 |
| cnpg-partition-async | done  | 10/10 | 0 | 20261207-084520 |
| cnpg-partition-sync | done  | 10/10 | 0 | 20261207-092910 |

## Sert pod öldürme

| Ölçüt | CNPG | Percona |
|---|---|---|
| En uzun commit boşluğu (s) | 18,8 ± 0,9 [18,2; 19,4] · medyan 19,0 · 17,6–19,6 (n=10) | 3,5 ± 1,4 [2,5; 4,5] · medyan 3,3 · 2,2–6,3 (n=10) |
| RTO, yazma (s) | 20,9 ± 0,9 [20,3; 21,5] · medyan 21,1 · 19,7–21,7 (n=10) | 3,8 ± 1,3 [2,9; 4,7] · medyan 3,6 · 2,6–6,4 (n=10) |
| Yeni primary devrede (s) | 19,8 ± 0,1 [19,7; 19,9] · medyan 19,7 · 19,6–20,1 (n=10) | 1,8 ± 0,2 [1,6; 2,0] · medyan 1,7 · 1,6–2,1 (n=8) |
| Tam toparlanma, T2 (s) | 30,9 ± 0,5 [30,5; 31,2] · medyan 30,7 · 30,3–31,6 (n=10) | 4,1 ± 3,3 [1,3; 6,9] · medyan 1,8 · 1,6–8,6 (n=8) |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Node dondurma, 60 s (istemci zaman aşımı yok)

| Ölçüt | CNPG | Percona |
|---|---|---|
| En uzun commit boşluğu (s) | 60,1 ± 0,0 [60,1; 60,2] · medyan 60,1 · 60,1–60,2 (n=10) | 60,2 ± 0,0 [60,2; 60,2] · medyan 60,2 · 60,1–60,3 (n=10) |
| RTO, yazma (s) | 62,1 ± 22,1 [46,3; 77,9] · medyan 68,4 · 0,0–73,0 (n=10) | 60,5 ± 0,0 [60,5; 60,6] · medyan 60,5 · 60,5–60,6 (n=10) |
| Yeni primary devrede (s) | 64,7 ± 2,8 [62,6; 66,8] · medyan 63,3 · 62,5–68,7 (n=9) | 29,3 ± 3,0 [27,1; 31,4] · medyan 28,7 · 24,2–33,0 (n=10) |
| Tam toparlanma, T2 (s) | 93,6 ± 27,3 [74,1; 113,1] · medyan 85,7 · 68,3–157,9 (n=10) | 63,8 ± 1,8 [62,5; 65,1] · medyan 63,7 · 61,6–66,3 (n=10) |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 2 ± 1 [2; 3] · medyan 3 · 0–3 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 2 ± 1 [2; 3] · medyan 3 · 0–3 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Node dondurma, 60 s (istemci zaman aşımı 2 s)

| Ölçüt | CNPG | Percona |
|---|---|---|
| En uzun commit boşluğu (s) | 69,1 ± 3,3 [66,7; 71,4] · medyan 67,6 · 65,6–75,0 (n=10) | 29,0 ± 2,5 [27,2; 30,8] · medyan 29,2 · 24,1–32,2 (n=10) |
| RTO, yazma (s) | 69,3 ± 3,3 [66,9; 71,6] · medyan 67,8 · 65,8–75,3 (n=10) | 29,2 ± 2,5 [27,4; 31,0] · medyan 29,4 · 24,3–32,4 (n=10) |
| Yeni primary devrede (s) | 65,1 ± 3,0 [62,8; 67,4] · medyan 63,3 · 62,1–69,8 (n=9) | 28,2 ± 2,6 [26,4; 30,1] · medyan 28,7 · 23,5–32,0 (n=10) |
| Tam toparlanma, T2 (s) | 164,0 ± 96,9 [94,7; 233,3] · medyan 128,7 · 65,6–358,4 (n=10) | 63,8 ± 1,9 [62,4; 65,2] · medyan 63,3 · 61,8–66,3 (n=10) |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 1 ± 0 [1; 1] · medyan 1 · 1–1 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Tam ağ ayrımı, 90 s, asenkron replikasyon

| Ölçüt | CNPG | Percona |
|---|---|---|
| En uzun commit boşluğu (s) | 0,9 ± 1,3 [0,0; 1,9] · medyan 0,3 · 0,1–4,2 (n=10) | 13,3 ± 0,3 [13,1; 13,5] · medyan 13,3 · 12,8–13,6 (n=10) |
| RTO, yazma (s) | 210,8 ± 1,5 [209,8; 211,9] · medyan 211,6 · 209,1–213,0 (n=10) | 29,2 ± 2,8 [27,2; 31,2] · medyan 28,7 · 26,2–32,8 (n=10) |
| Yeni primary devrede (s) | 91,7 ± 42,0 [61,7; 121,7] · medyan 79,5 · 76,9–211,1 (n=10) | 29,3 ± 2,8 [27,3; 31,3] · medyan 28,6 · 26,4–32,9 (n=10) |
| Tam toparlanma, T2 (s) | 228,9 ± 1,5 [227,9; 230,0] · medyan 228,9 · 227,3–230,4 (n=10) | 100,8 ± 6,2 [96,3; 105,2] · medyan 98,3 · 96,6–116,7 (n=10) |
| Kaybolan onaylı yazma | 4191 ± 25 [4173; 4209] · medyan 4188 · 4164–4226 (n=10) | 310 ± 58 [269; 351] · medyan 306 · 242–382 (n=10) |
| Çift primary yazması | 2377 ± 835 [1779; 2974] · medyan 2640 · 0–2645 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Tam ağ ayrımı, 90 s, senkron replikasyon

| Ölçüt | CNPG | Percona |
|---|---|---|
| En uzun commit boşluğu (s) | 210,4 ± 2,0 [209,0; 211,9] · medyan 210,8 · 208,4–215,0 (n=10) | 28,3 ± 2,8 [26,3; 30,3] · medyan 28,1 · 25,2–33,0 (n=10) |
| RTO, yazma (s) | 210,8 ± 2,1 [209,4; 212,3] · medyan 211,2 · 208,8–215,7 (n=10) | 28,7 ± 2,8 [26,7; 30,7] · medyan 28,5 · 25,6–33,4 (n=10) |
| Yeni primary devrede (s) | 91,3 ± 41,7 [61,5; 121,1] · medyan 78,9 · 76,5–209,9 (n=10) | 28,7 ± 2,7 [26,8; 30,7] · medyan 28,4 · 25,6–33,3 (n=10) |
| Tam toparlanma, T2 (s) | 231,8 ± 6,6 [227,1; 236,5] · medyan 229,9 · 226,8–247,5 (n=10) | 105,8 ± 19,2 [92,1; 119,5] · medyan 98,6 · 96,5–159,4 (n=10) |
| Kaybolan onaylı yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Çift primary yazması | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |
| Belirsiz yazma | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) | 0 ± 0 [0; 0] · medyan 0 · 0–0 (n=10) |

## Ölçütler ne anlama geliyor?

| Ölçüt | Anlamı |
|---|---|
| En uzun commit boşluğu (s) | Uygulamanın art arda iki başarılı yazması arasındaki en uzun süre. Kesintinin ana ölçüsü. |
| RTO, yazma (s) | Arızadan, kesinti sonrası ilk başarılı yazmaya kadar geçen süre. Yazmalar hiç hata almadıysa 0. |
| Yeni primary devrede (s) | Başka bir sunucunun primary olduğu an. Çizgi: primary değişmedi. |
| Tam toparlanma, T2 (s) | Kümenin bütün sunucularıyla yeniden hazır olduğu ve bütün kopyaların primary'yi izlediği an. campaign-01'de kopyaların izleyip izlemediği denetlenmiyordu. |
| Kaybolan onaylı yazma | Uygulamaya 'kaydedildi' denmiş ama sonunda tabloda olmayan yazma sayısı (RPO). |
| Çift primary yazması | Yeni primary varken eski primary'nin onayladığı ve sonra kaybolan yazmalar. |
| Belirsiz yazma | Uygulamanın hata aldığı ama aslında kaydedilmiş yazmalar. |
