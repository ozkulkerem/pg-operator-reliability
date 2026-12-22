# Tez tabloları: campaign-02

> Otomatik üretildi (`python -m pgrel.thesis campaign-02`); elle değiştirmeyin. Hücre: ortanca (en az–en çok), 10 koşu. Süreler saniye, T0 = arıza ya da işlem anı. Ortalama, standart sapma ve %95 güven aralığı: `all-metrics.csv`.

## Kullanıcı açısından: arızalar ve yükseltme

Yazamadığı süre = en uzun yazma boşluğu. En uzun bekleme = tek bir yazma isteğinin cevap ya da hata almadan beklediği en uzun süre. Kayıp = "kaydedildi" denip sonunda tabloda olmayan yazma. Belirsiz = hata alınıp aslında kaydedilmiş yazma (10 koşu toplamı).

| Senaryo | Yaklaşım | Yazamadığı süre (s) | En uzun bekleme (s) | Kayıp (yazma) | Kaybın süresi (s) | Belirsiz (toplam) |
|---|---|---|---|---|---|---|
| Pod öldürme | CNPG | 18,5 (17,7–19,6) | 1,0 (1,0–1,1) | 0 | 0,0 | 0 |
| Pod öldürme | Percona | 3,3 (3,2–5,8) | 1,0 (1,0–2,0) | 0 | 0,0 | 0 |
| Pod öldürme | Elle | 2,4 (2,4–2,5) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Pod öldürme (Chaos Mesh) | CNPG | 18,1 (17,5–19,6) | 1,0 (1,0–1,1) | 0 | 0,0 | 0 |
| Pod öldürme (Chaos Mesh) | Percona | 3,3 (3,2–5,4) | 1,0 (1,0–2,0) | 0 | 0,0 | 0 |
| Pod öldürme (Chaos Mesh) | Elle | 2,4 (2,3–3,4) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Pod'u düzgün kapatma | CNPG | 2,2 (2,1–4,2) | 1,0 (1,0–1,0) | 0 | 0,0 | 0 |
| Pod'u düzgün kapatma | Percona | 3,2 (2,3–3,4) | 1,0 (1,0–1,1) | 0 | 0,0 | 0 |
| Pod'u düzgün kapatma | Elle | 3,3 (2,3–3,5) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Düğüm dondurma, 10 dk | CNPG | 71,8 (65,7–72,9) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Düğüm dondurma, 10 dk | Percona | 28,1 (24,1–34,2) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Düğüm dondurma, 10 dk | Elle (hızlı ekip) | 63,8 (63,3–65,4) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Düğüm dondurma, 10 dk | Elle (yavaş ekip) | 305,9 (303,5–306,9) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Ağ ayrımı, komşular | CNPG | 0,1 (0,1–0,1) | 0,0 (0,0–0,1) | 0 | 0,0 | 0 |
| Ağ ayrımı, komşular | Percona | 0,1 (0,1–0,1) | 0,0 (0,0–0,1) | 0 | 0,0 | 0 |
| Ağ ayrımı, komşular | Elle | 0,1 (0,1–0,1) | 0,0 (0,0–0,0) | 0 | 0,0 | 0 |
| Tam ağ ayrımı, asenkron | CNPG | 0,3 (0,1–0,5) | 0,2 (0,0–0,5) | 4076 (4052–4231) | 203,8 (202,6–211,6) | 0 |
| Tam ağ ayrımı, asenkron | Percona | 13,4 (12,9–13,7) | 0,1 (0,0–0,5) | 281 (210–341) | 14,0 (10,5–17,0) | 0 |
| Tam ağ ayrımı, asenkron | Elle | 0,1 (0,1–0,1) | 0,0 (0,0–0,0) | 0 | 0,0 | 0 |
| Tam ağ ayrımı, senkron | CNPG | 82,3 (77,7–90,5) | 2,0 (2,0–2,0) | 0 | 0,0 | 17 |
| Tam ağ ayrımı, senkron | Percona | 29,3 (24,7–33,4) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Tam ağ ayrımı, senkron | Elle (hızlı ekip) | 67,1 (66,8–69,3) | 2,0 (2,0–2,0) | 0 | 0,0 | 1 |
| Tam ağ ayrımı, senkron | Elle (yavaş ekip) | 95,6 (95,5–95,8) | 2,0 (2,0–2,0) | 0 | 0,0 | 470 |
| Küçük sürüm yükseltme | CNPG (yeniden başlatma) | 13,4 (12,4–14,4) | 1,0 (1,0–1,0) | 0 | 0,0 | 0 |
| Küçük sürüm yükseltme | CNPG (önce switchover) | 4,1 (3,9–5,2) | 1,0 (1,0–1,1) | 0 | 0,0 | 0 |
| Küçük sürüm yükseltme | Percona (önce switchover) | 1,4 (1,2–3,2) | 0,1 (0,0–1,0) | 0 | 0,0 | 0 |
| Küçük sürüm yükseltme | Elle (yeniden başlatma) | 2,4 (2,3–3,6) | 2,0 (2,0–2,0) | 0 | 0,0 | 0 |
| Küçük sürüm yükseltme | Elle (önce switchover) | 1,2 (0,8–1,5) | 0,0 (0,0–0,0) | 0 | 0,0 | 0 |

## Sistem açısından: arızalar ve yükseltme

T1 = ilk hatadan sonraki ilk başarılı yazma (yazmalar hiç hata almadıysa 0). Yeni birincil = başka bir sunucunun birincil olduğu an (boş: birincil değişmedi). T2 = küme sağlıklı ve iki kopya da birincili izliyor. Geride kalan kopya: T2'nin 180 s içinde gelmediği koşu sayısı.

| Senaryo | Yaklaşım | T1 (s) | Yeni birincil (s) | T2 (s) | Geride kalan kopya | Çift birincil yazması (toplam) |
|---|---|---|---|---|---|---|
| Pod öldürme | CNPG | 20,6 (19,8–21,7) | 19,6 (19,5–19,9) | 30,7 (30,6–30,7) | 0/10 | 0 |
| Pod öldürme | Percona | 3,7 (3,3–6,1) | 1,6 (1,5–2,1) | 8,1 (7,5–9,1) | 0/10 | 0 |
| Pod öldürme | Elle | 2,5 (2,4–2,5) | — | 5,7 (5,4–5,8) | 0/10 | 0 |
| Pod öldürme (Chaos Mesh) | CNPG | 20,3 (19,7–21,8) | 19,7 (19,6–19,8) | 30,5 (30,4–31,3) | 0/10 | 0 |
| Pod öldürme (Chaos Mesh) | Percona | 3,8 (3,6–5,9) | 1,7 (1,6–2,1) | 8,2 (7,7–14,2) | 0/10 | 0 |
| Pod öldürme (Chaos Mesh) | Elle | 2,7 (2,6–3,7) | — | 5,8 (5,8–5,8) | 0/10 | 0 |
| Pod'u düzgün kapatma | CNPG | 182,7 (182,5–184,7) | 182,3 (181,8–182,7) | 193,6 (192,9–194,1) | 0/10 | 0 |
| Pod'u düzgün kapatma | Percona | 3,5 (2,6–3,8) | 1,6 (1,6–2,2) | 9,6 (9,5–13,8) | 0/10 | 0 |
| Pod'u düzgün kapatma | Elle | 3,4 (2,4–3,6) | — | 5,7 (5,6–5,7) | 0/10 | 0 |
| Düğüm dondurma, 10 dk | CNPG | 71,9 (65,9–73,0) | 66,2 (60,4–67,7) | — | 10/10 | 0 |
| Düğüm dondurma, 10 dk | Percona | 28,3 (24,3–34,3) | 27,5 (23,9–32,9) | 621,3 (612,8–624,9) | 0/10 | 0 |
| Düğüm dondurma, 10 dk | Elle (hızlı ekip) | 64,0 (63,4–65,6) | 64,2 (63,2–66,1) | 621,9 (621,7–623,0) | 0/10 | 0 |
| Düğüm dondurma, 10 dk | Elle (yavaş ekip) | 306,1 (303,7–307,1) | 306,1 (303,9–307,5) | 621,7 (621,6–622,7) | 0/10 | 0 |
| Ağ ayrımı, komşular | CNPG | 0,0 | — | 90,3 (90,2–91,1) | 0/10 | 0 |
| Ağ ayrımı, komşular | Percona | 0,0 | — | 102,1 (99,5–102,5) | 0/10 | 0 |
| Ağ ayrımı, komşular | Elle | 0,0 | — | 96,4 (96,2–96,5) | 0/10 | 0 |
| Tam ağ ayrımı, asenkron | CNPG | 204,6 (203,1–215,0) | 72,5 (70,7–83,2) | 223,2 (221,6–233,7) | 0/10 | 26400 |
| Tam ağ ayrımı, asenkron | Percona | 27,8 (24,5–31,2) | 27,8 (24,6–31,1) | 98,5 (96,3–106,0) | 0/10 | 0 |
| Tam ağ ayrımı, asenkron | Elle | 0,0 | — | 96,4 (96,0–96,8) | 0/10 | 0 |
| Tam ağ ayrımı, senkron | CNPG | 82,7 (78,4–90,9) | 72,8 (72,0–80,0) | 223,4 (222,7–230,8) | 0/10 | 0 |
| Tam ağ ayrımı, senkron | Percona | 29,6 (25,0–33,8) | 29,5 (25,1–33,8) | 97,8 (96,0–99,6) | 0/10 | 0 |
| Tam ağ ayrımı, senkron | Elle (hızlı ekip) | 67,6 (67,2–69,7) | 65,8 (65,4–66,9) | 195,5 (195,2–195,8) | 0/10 | 0 |
| Tam ağ ayrımı, senkron | Elle (yavaş ekip) | 96,1 (96,0–96,4) | — | 96,4 (96,1–96,6) | 0/10 | 0 |
| Küçük sürüm yükseltme | CNPG (yeniden başlatma) | 218,0 (216,6–219,8) | — | 220,5 (219,5–221,3) | 0/10 | 0 |
| Küçük sürüm yükseltme | CNPG (önce switchover) | 28,9 (28,2–29,7) | 27,4 (27,0–28,3) | 50,3 (48,5–51,2) | 0/10 | 0 |
| Küçük sürüm yükseltme | Percona (önce switchover) | 22,0 (21,0–25,4) | 21,9 (21,1–23,7) | 31,8 (31,0–33,3) | 0/10 | 0 |
| Küçük sürüm yükseltme | Elle (yeniden başlatma) | 6,9 (6,5–8,3) | — | 10,2 (10,1–11,5) | 0/10 | 0 |
| Küçük sürüm yükseltme | Elle (önce switchover) | 6,4 (5,7–7,7) | 6,8 (5,0–8,1) | 8,3 (7,5–11,4) | 0/10 | 0 |

## Elle yönetim: alarm anı

| Senaryo | Yaklaşım | Alarm (s) | Nöbetçi ne yaptı (koşu) |
|---|---|---|---|
| Pod öldürme | Elle | çalmadı | alarm çalmadı (10) |
| Pod öldürme (Chaos Mesh) | Elle | çalmadı | alarm çalmadı (10) |
| Pod'u düzgün kapatma | Elle | çalmadı | alarm çalmadı (10) |
| Düğüm dondurma, 10 dk | Elle (hızlı ekip) | 30,3 (30,3–30,3) | failover yaptı (10) |
| Düğüm dondurma, 10 dk | Elle (yavaş ekip) | 60,4 (60,3–61,5) | failover yaptı (10) |
| Ağ ayrımı, komşular | Elle | çalmadı | alarm çalmadı (10) |
| Tam ağ ayrımı, asenkron | Elle | çalmadı | alarm çalmadı (10) |
| Tam ağ ayrımı, senkron | Elle (hızlı ekip) | 30,7 (30,7–31,7) | failover yaptı (10) |
| Tam ağ ayrımı, senkron | Elle (yavaş ekip) | 60,8 (60,8–61,9) | kendiliğinden döndü (10) |

## Yük altında yedek

| Yaklaşım | Yedek süresi (s) | p99 gecikme önce (ms) | p99 gecikme yedek sırasında (ms) | En yavaş yazma, yedek sırasında (ms) | Hatalı deneme (toplam) |
|---|---|---|---|---|---|
| CNPG | 273,1 (272,3–273,6) | 5,9 (3,2–6,8) | 6,2 (3,3–6,6) | 82 (27–124) | 0 |
| Percona | 258,9 (246,1–266,9) | 6,0 (3,4–6,9) | 6,6 (4,2–7,3) | 110 (37–183) | 0 |
| Elle | 217,2 (216,7–217,5) | 5,3 (3,2–6,9) | 6,0 (3,2–6,5) | 132 (35–197) | 0 |

## Felaket ve geri yükleme

Kayıp süresi = kaybolan ilk yazmadan felakete kadar geçen süre (0: kayıp yok). Geri yükleme = yeni kümenin oluşturulmasından tam toparlanmaya kadar. T1 = felaketten sonraki ilk başarılı yazma.

| Senaryo | Yaklaşım | Kayıp (yazma) | Kayıplı koşu | Kaybın süresi (s) | Geri yükleme (s) | T1 (s) |
|---|---|---|---|---|---|---|
| Felaket: zorla silme | CNPG | 4432 (784–5956) | 10/10 | 219,8 (38,1–296,5) | 86,6 (84,1–91,5) | 48,7 (47,2–49,4) |
| Felaket: zorla silme | Percona | 0 | 0/10 | 0,0 | 60,2 (54,0–63,0) | 42,3 (36,9–44,5) |
| Felaket: zorla silme | Elle | 0 (0–1116) | 2/10 | 0,0 (0,0–55,7) | 30,2 (29,7–30,8) | 21,2 (21,0–23,2) |
| Felaket: ani çökme | CNPG | 4404 (814–5933) | 10/10 | 219,9 (40,4–296,4) | 87,8 (83,8–91,0) | 48,9 (43,9–50,6) |
| Felaket: ani çökme | Percona | 396 (41–1042) | 10/10 | 19,5 (1,7–51,8) | 61,4 (55,6–65,1) | 44,1 (37,3–45,9) |
| Felaket: ani çökme | Elle | 668 (30–1124) | 10/10 | 33,1 (1,2–55,9) | 30,2 (28,8–38,5) | 30,4 (30,4–30,5) |

## Belirli bir ana dönme (PITR)

Her ikisi de 0 olmalı: hedeften önce onaylanan her yazma geri gelmeli, hedeften sonraki hiçbiri gelmemeli (10 koşu toplamı).

| Yaklaşım | Hedeften önce olup gelmeyen | Hedeften sonra olup gelen | Geri yükleme (s) | T1 (s) |
|---|---|---|---|---|
| CNPG | 0 | 0 | 88,3 (82,0–92,3) | 47,5 (41,8–50,2) |
| Percona | 0 | 0 | 60,5 (55,0–67,8) | 43,0 (36,8–46,2) |
| Elle | 0 | 0 | 30,1 (29,0–30,5) | 22,1 (21,1–23,2) |
