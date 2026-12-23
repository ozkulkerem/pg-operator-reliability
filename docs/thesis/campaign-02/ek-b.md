<!-- Otomatik üretildi: python -m pgrel.thesis campaign-02. Elle değiştirmeyin. -->

# Ek B. Bütün Ölçütlerin İstatistikleri

Her senaryo 10 kez koşulmuştur. n, ölçütün hesaplanabildiği koşu sayısıdır: yeni birincil yalnız birincilin değiştiği koşularda, T2 yalnız kümenin bütünüyle toparlandığı koşularda, alarm anı yalnız alarmın çaldığı koşularda vardır. Hiçbir koşuda hesaplanamayan ölçüt satırı verilmemiştir. Güven aralığı, Student t dağılımıyla hesaplanan ortalamanın %95 güven aralığıdır (Bölüm 4.9.3). Ondalık ayırıcı virgüldür.

**Tablo B.1.** Pod öldürme.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 18,9 ± 0,7 | 18,4; 19,3 | 18,5 | 17,7–19,6 |
| En uzun yazma boşluğu (s) | Percona | 10 | 4,2 ± 1,2 | 3,3; 5,0 | 3,3 | 3,2–5,8 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 2,4 ± 0,0 | 2,4; 2,4 | 2,4 | 2,4–2,5 |
| En uzun bekleme (s) | CloudNativePG | 10 | 1,0 ± 0,0 | 1,0; 1,0 | 1,0 | 1,0–1,1 |
| En uzun bekleme (s) | Percona | 10 | 1,4 ± 0,5 | 1,1; 1,8 | 1,0 | 1,0–2,0 |
| En uzun bekleme (s) | Elle yönetim | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 20,9 ± 0,7 | 20,5; 21,4 | 20,6 | 19,8–21,7 |
| RTO, yazma (s) | Percona | 10 | 4,5 ± 1,2 | 3,6; 5,3 | 3,7 | 3,3–6,1 |
| RTO, yazma (s) | Elle yönetim | 10 | 2,5 ± 0,0 | 2,5; 2,5 | 2,5 | 2,4–2,5 |
| Yeni birincil (s) | CloudNativePG | 10 | 19,6 ± 0,1 | 19,5; 19,7 | 19,6 | 19,5–19,9 |
| Yeni birincil (s) | Percona | 6 | 1,7 ± 0,3 | 1,4; 2,0 | 1,6 | 1,5–2,1 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 30,7 ± 0,0 | 30,6; 30,7 | 30,7 | 30,6–30,7 |
| Tam toparlanma, T2 (s) | Percona | 10 | 8,1 ± 0,5 | 7,7; 8,5 | 8,1 | 7,5–9,1 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 5,7 ± 0,1 | 5,6; 5,8 | 5,7 | 5,4–5,8 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 19 ± 1 | 18; 19 | 18 | 18–21 |
| Hatalı yazma denemesi | Percona | 10 | 27 ± 5 | 23; 30 | 24 | 23–36 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 8 ± 1 | 7; 8 | 8 | 7–9 |

**Tablo B.2.** Pod öldürme (Chaos Mesh).

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 18,2 ± 0,7 | 17,7; 18,7 | 18,1 | 17,5–19,6 |
| En uzun yazma boşluğu (s) | Percona | 10 | 3,7 ± 0,9 | 3,0; 4,3 | 3,3 | 3,2–5,4 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 2,5 ± 0,3 | 2,3; 2,8 | 2,4 | 2,3–3,4 |
| En uzun bekleme (s) | CloudNativePG | 10 | 1,0 ± 0,0 | 1,0; 1,0 | 1,0 | 1,0–1,1 |
| En uzun bekleme (s) | Percona | 10 | 1,2 ± 0,4 | 0,9; 1,5 | 1,0 | 1,0–2,0 |
| En uzun bekleme (s) | Elle yönetim | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 20,4 ± 0,7 | 19,9; 20,9 | 20,3 | 19,7–21,8 |
| RTO, yazma (s) | Percona | 10 | 4,2 ± 0,9 | 3,5; 4,8 | 3,8 | 3,6–5,9 |
| RTO, yazma (s) | Elle yönetim | 10 | 2,8 ± 0,3 | 2,5; 3,0 | 2,7 | 2,6–3,7 |
| Yeni birincil (s) | CloudNativePG | 10 | 19,7 ± 0,1 | 19,7; 19,7 | 19,7 | 19,6–19,8 |
| Yeni birincil (s) | Percona | 8 | 1,8 ± 0,3 | 1,6; 2,0 | 1,7 | 1,6–2,1 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 30,7 ± 0,4 | 30,4; 31,0 | 30,5 | 30,4–31,3 |
| Tam toparlanma, T2 (s) | Percona | 10 | 8,8 ± 1,9 | 7,4; 10,1 | 8,2 | 7,7–14,2 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 5,8 ± 0,0 | 5,8; 5,8 | 5,8 | 5,8–5,8 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 19 ± 1 | 18; 20 | 18 | 17–21 |
| Hatalı yazma denemesi | Percona | 10 | 24 ± 2 | 23; 26 | 24 | 22–28 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 8 ± 1 | 7; 9 | 8 | 6–10 |

**Tablo B.3.** Pod'u düzgün kapatma.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 2,5 ± 0,7 | 2,0; 3,0 | 2,2 | 2,1–4,2 |
| En uzun yazma boşluğu (s) | Percona | 10 | 3,1 ± 0,4 | 2,8; 3,3 | 3,2 | 2,3–3,4 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 3,1 ± 0,5 | 2,7; 3,4 | 3,3 | 2,3–3,5 |
| En uzun bekleme (s) | CloudNativePG | 10 | 1,0 ± 0,0 | 1,0; 1,0 | 1,0 | 1,0–1,0 |
| En uzun bekleme (s) | Percona | 10 | 1,0 ± 0,0 | 1,0; 1,0 | 1,0 | 1,0–1,1 |
| En uzun bekleme (s) | Elle yönetim | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 182,9 ± 0,7 | 182,4; 183,4 | 182,7 | 182,5–184,7 |
| RTO, yazma (s) | Percona | 10 | 3,4 ± 0,4 | 3,1; 3,7 | 3,5 | 2,6–3,8 |
| RTO, yazma (s) | Elle yönetim | 10 | 3,1 ± 0,5 | 2,8; 3,5 | 3,4 | 2,4–3,6 |
| Yeni birincil (s) | CloudNativePG | 10 | 182,3 ± 0,3 | 182,1; 182,5 | 182,3 | 181,8–182,7 |
| Yeni birincil (s) | Percona | 10 | 1,7 ± 0,2 | 1,6; 1,9 | 1,6 | 1,6–2,2 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 193,5 ± 0,5 | 193,2; 193,8 | 193,6 | 192,9–194,1 |
| Tam toparlanma, T2 (s) | Percona | 10 | 10,2 ± 1,4 | 9,3; 11,2 | 9,6 | 9,5–13,8 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 5,7 ± 0,0 | 5,6; 5,7 | 5,7 | 5,6–5,7 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 2 ± 1 | 2; 3 | 2 | 2–4 |
| Hatalı yazma denemesi | Percona | 10 | 24 ± 1 | 23; 25 | 24 | 22–26 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 6 ± 2 | 5; 8 | 6 | 4–10 |

**Tablo B.4.** Düğüm dondurma, 600 s.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 71,0 ± 2,3 | 69,3; 72,6 | 71,8 | 65,7–72,9 |
| En uzun yazma boşluğu (s) | Percona | 10 | 28,2 ± 3,5 | 25,6; 30,7 | 28,1 | 24,1–34,2 |
| En uzun yazma boşluğu (s) | Elle yönetim, hızlı ekip | 10 | 64,2 ± 1,0 | 63,5; 65,0 | 63,8 | 63,3–65,4 |
| En uzun yazma boşluğu (s) | Elle yönetim, yavaş ekip | 10 | 305,5 ± 1,3 | 304,5; 306,4 | 305,9 | 303,5–306,9 |
| En uzun bekleme (s) | CloudNativePG | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Percona | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Elle yönetim, hızlı ekip | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Elle yönetim, yavaş ekip | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 71,1 ± 2,3 | 69,5; 72,8 | 71,9 | 65,9–73,0 |
| RTO, yazma (s) | Percona | 10 | 28,3 ± 3,5 | 25,8; 30,8 | 28,3 | 24,3–34,3 |
| RTO, yazma (s) | Elle yönetim, hızlı ekip | 10 | 64,4 ± 1,0 | 63,7; 65,1 | 64,0 | 63,4–65,6 |
| RTO, yazma (s) | Elle yönetim, yavaş ekip | 10 | 305,6 ± 1,3 | 304,7; 306,6 | 306,1 | 303,7–307,1 |
| Yeni birincil (s) | CloudNativePG | 10 | 65,4 ± 2,2 | 63,8; 66,9 | 66,2 | 60,4–67,7 |
| Yeni birincil (s) | Percona | 10 | 27,4 ± 3,2 | 25,1; 29,7 | 27,5 | 23,9–32,9 |
| Yeni birincil (s) | Elle yönetim, hızlı ekip | 10 | 64,7 ± 1,0 | 64,0; 65,4 | 64,2 | 63,2–66,1 |
| Yeni birincil (s) | Elle yönetim, yavaş ekip | 10 | 305,7 ± 1,2 | 304,9; 306,6 | 306,1 | 303,9–307,5 |
| Tam toparlanma, T2 (s) | Percona | 10 | 620,9 ± 3,2 | 618,7; 623,2 | 621,3 | 612,8–624,9 |
| Tam toparlanma, T2 (s) | Elle yönetim, hızlı ekip | 10 | 622,2 ± 0,5 | 621,8; 622,5 | 621,9 | 621,7–623,0 |
| Tam toparlanma, T2 (s) | Elle yönetim, yavaş ekip | 10 | 621,9 ± 0,3 | 621,6; 622,1 | 621,7 | 621,6–622,7 |
| Alarm anı (s) | Elle yönetim, hızlı ekip | 10 | 30,3 ± 0,0 | 30,3; 30,3 | 30,3 | 30,3–30,3 |
| Alarm anı (s) | Elle yönetim, yavaş ekip | 10 | 60,8 ± 0,5 | 60,4; 61,2 | 60,4 | 60,3–61,5 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, yavaş ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, yavaş ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim, yavaş ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 46 ± 2 | 45; 48 | 46 | 44–49 |
| Hatalı yazma denemesi | Percona | 10 | 14 ± 2 | 13; 15 | 14 | 12–17 |
| Hatalı yazma denemesi | Elle yönetim, hızlı ekip | 10 | 34 ± 1 | 33; 35 | 34 | 31–36 |
| Hatalı yazma denemesi | Elle yönetim, yavaş ekip | 10 | 175 ± 10 | 167; 182 | 173 | 163–196 |

**Tablo B.5.** Kısmi ağ ayrımı.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 0,1 ± 0,0 | 0,1; 0,1 | 0,1 | 0,1–0,1 |
| En uzun yazma boşluğu (s) | Percona | 10 | 0,1 ± 0,0 | 0,1; 0,1 | 0,1 | 0,1–0,1 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 0,1 ± 0,0 | 0,1; 0,1 | 0,1 | 0,1–0,1 |
| En uzun bekleme (s) | CloudNativePG | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0–0,1 |
| En uzun bekleme (s) | Percona | 10 | 0,1 ± 0,0 | 0,0; 0,1 | 0,0 | 0,0–0,1 |
| En uzun bekleme (s) | Elle yönetim | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0–0,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0 |
| RTO, yazma (s) | Percona | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0 |
| RTO, yazma (s) | Elle yönetim | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 90,5 ± 0,4 | 90,2; 90,8 | 90,3 | 90,2–91,1 |
| Tam toparlanma, T2 (s) | Percona | 10 | 102,0 ± 0,9 | 101,3; 102,6 | 102,1 | 99,5–102,5 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 96,4 ± 0,1 | 96,3; 96,5 | 96,4 | 96,2–96,5 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |

**Tablo B.6.** Tam ağ ayrımı, eşzamansız.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 0,3 ± 0,1 | 0,2; 0,3 | 0,3 | 0,1–0,5 |
| En uzun yazma boşluğu (s) | Percona | 10 | 13,4 ± 0,3 | 13,1; 13,6 | 13,4 | 12,9–13,7 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 0,1 ± 0,0 | 0,1; 0,1 | 0,1 | 0,1–0,1 |
| En uzun bekleme (s) | CloudNativePG | 10 | 0,2 ± 0,1 | 0,1; 0,3 | 0,2 | 0,0–0,5 |
| En uzun bekleme (s) | Percona | 10 | 0,1 ± 0,1 | 0,0; 0,2 | 0,1 | 0,0–0,5 |
| En uzun bekleme (s) | Elle yönetim | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0–0,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 205,6 ± 3,4 | 203,1; 208,0 | 204,6 | 203,1–215,0 |
| RTO, yazma (s) | Percona | 10 | 27,9 ± 2,2 | 26,3; 29,4 | 27,8 | 24,5–31,2 |
| RTO, yazma (s) | Elle yönetim | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0 |
| Yeni birincil (s) | CloudNativePG | 10 | 73,4 ± 3,5 | 70,9; 76,0 | 72,5 | 70,7–83,2 |
| Yeni birincil (s) | Percona | 10 | 28,0 ± 2,2 | 26,4; 29,6 | 27,8 | 24,6–31,1 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 224,1 ± 3,5 | 221,6; 226,5 | 223,2 | 221,6–233,7 |
| Tam toparlanma, T2 (s) | Percona | 10 | 99,8 ± 3,1 | 97,6; 102,0 | 98,5 | 96,3–106,0 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 96,4 ± 0,3 | 96,2; 96,6 | 96,4 | 96,0–96,8 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 4089 ± 52 | 4052; 4127 | 4076 | 4052–4231 |
| Kaybolan onaylı yazma | Percona | 10 | 282 ± 43 | 251; 313 | 281 | 210–341 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 2640 ± 4 | 2637; 2643 | 2640 | 2633–2646 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 1 ± 0 | 1; 1 | 1 | 1 |
| Hatalı yazma denemesi | Percona | 10 | 266 ± 6 | 261; 270 | 266 | 257–272 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |

**Tablo B.7.** Tam ağ ayrımı, eşzamanlı.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 81,6 ± 3,8 | 78,8; 84,3 | 82,3 | 77,7–90,5 |
| En uzun yazma boşluğu (s) | Percona | 10 | 29,2 ± 2,9 | 27,1; 31,3 | 29,3 | 24,7–33,4 |
| En uzun yazma boşluğu (s) | Elle yönetim, hızlı ekip | 10 | 67,5 ± 0,8 | 66,9; 68,1 | 67,1 | 66,8–69,3 |
| En uzun yazma boşluğu (s) | Elle yönetim, yavaş ekip | 10 | 95,6 ± 0,1 | 95,6; 95,7 | 95,6 | 95,5–95,8 |
| En uzun bekleme (s) | CloudNativePG | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Percona | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Elle yönetim, hızlı ekip | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Elle yönetim, yavaş ekip | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| RTO, yazma (s) | CloudNativePG | 10 | 82,0 ± 3,8 | 79,3; 84,7 | 82,7 | 78,4–90,9 |
| RTO, yazma (s) | Percona | 10 | 29,5 ± 2,9 | 27,4; 31,6 | 29,6 | 25,0–33,8 |
| RTO, yazma (s) | Elle yönetim, hızlı ekip | 10 | 68,0 ± 0,8 | 67,4; 68,6 | 67,6 | 67,2–69,7 |
| RTO, yazma (s) | Elle yönetim, yavaş ekip | 10 | 96,1 ± 0,1 | 96,0; 96,2 | 96,1 | 96,0–96,4 |
| Yeni birincil (s) | CloudNativePG | 10 | 73,3 ± 2,4 | 71,5; 75,0 | 72,8 | 72,0–80,0 |
| Yeni birincil (s) | Percona | 10 | 29,6 ± 2,9 | 27,5; 31,7 | 29,5 | 25,1–33,8 |
| Yeni birincil (s) | Elle yönetim, hızlı ekip | 10 | 65,9 ± 0,5 | 65,6; 66,3 | 65,8 | 65,4–66,9 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 224,0 ± 2,4 | 222,3; 225,7 | 223,4 | 222,7–230,8 |
| Tam toparlanma, T2 (s) | Percona | 10 | 97,8 ± 1,1 | 97,0; 98,6 | 97,8 | 96,0–99,6 |
| Tam toparlanma, T2 (s) | Elle yönetim, hızlı ekip | 10 | 195,5 ± 0,2 | 195,4; 195,7 | 195,5 | 195,2–195,8 |
| Tam toparlanma, T2 (s) | Elle yönetim, yavaş ekip | 10 | 96,3 ± 0,2 | 96,2; 96,5 | 96,4 | 96,1–96,6 |
| Alarm anı (s) | Elle yönetim, hızlı ekip | 10 | 30,9 ± 0,4 | 30,6; 31,2 | 30,7 | 30,7–31,7 |
| Alarm anı (s) | Elle yönetim, yavaş ekip | 10 | 60,9 ± 0,3 | 60,7; 61,2 | 60,8 | 60,8–61,9 |
| Kaybolan onaylı yazma | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, yavaş ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, yavaş ekip | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG | 10 | 2 ± 1 | 1; 3 | 2 | 0–3 |
| Belirsiz yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim, hızlı ekip | 10 | 0 ± 0 | -0; 0 | 0 | 0–1 |
| Belirsiz yazma | Elle yönetim, yavaş ekip | 10 | 47 ± 0 | 47; 47 | 47 | 47 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 602 ± 18 | 590; 615 | 602 | 574–627 |
| Hatalı yazma denemesi | Percona | 10 | 270 ± 6 | 266; 274 | 268 | 264–282 |
| Hatalı yazma denemesi | Elle yönetim, hızlı ekip | 10 | 33 ± 0 | 33; 33 | 33 | 33–34 |
| Hatalı yazma denemesi | Elle yönetim, yavaş ekip | 10 | 47 ± 0 | 47; 47 | 47 | 47 |

**Tablo B.8.** Küçük sürüm yükseltme.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| En uzun yazma boşluğu (s) | CloudNativePG, yeniden başlatma | 10 | 13,4 ± 0,7 | 12,9; 13,9 | 13,4 | 12,4–14,4 |
| En uzun yazma boşluğu (s) | CloudNativePG, önce planlı geçiş | 10 | 4,2 ± 0,4 | 3,9; 4,5 | 4,1 | 3,9–5,2 |
| En uzun yazma boşluğu (s) | Percona, önce planlı geçiş | 10 | 1,8 ± 0,8 | 1,3; 2,4 | 1,4 | 1,2–3,2 |
| En uzun yazma boşluğu (s) | Elle yönetim, yeniden başlatma | 10 | 2,6 ± 0,4 | 2,3; 2,8 | 2,4 | 2,3–3,6 |
| En uzun yazma boşluğu (s) | Elle yönetim, önce planlı geçiş | 10 | 1,2 ± 0,2 | 1,1; 1,4 | 1,2 | 0,8–1,5 |
| En uzun bekleme (s) | CloudNativePG, yeniden başlatma | 10 | 1,0 ± 0,0 | 1,0; 1,0 | 1,0 | 1,0–1,0 |
| En uzun bekleme (s) | CloudNativePG, önce planlı geçiş | 10 | 1,0 ± 0,0 | 1,0; 1,1 | 1,0 | 1,0–1,1 |
| En uzun bekleme (s) | Percona, önce planlı geçiş | 10 | 0,3 ± 0,5 | 0,0; 0,7 | 0,1 | 0,0–1,0 |
| En uzun bekleme (s) | Elle yönetim, yeniden başlatma | 10 | 2,0 ± 0,0 | 2,0; 2,0 | 2,0 | 2,0–2,0 |
| En uzun bekleme (s) | Elle yönetim, önce planlı geçiş | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0–0,0 |
| RTO, yazma (s) | CloudNativePG, yeniden başlatma | 10 | 218,1 ± 1,0 | 217,4; 218,8 | 218,0 | 216,6–219,8 |
| RTO, yazma (s) | CloudNativePG, önce planlı geçiş | 10 | 28,9 ± 0,5 | 28,5; 29,2 | 28,9 | 28,2–29,7 |
| RTO, yazma (s) | Percona, önce planlı geçiş | 10 | 22,5 ± 1,4 | 21,5; 23,5 | 22,0 | 21,0–25,4 |
| RTO, yazma (s) | Elle yönetim, yeniden başlatma | 10 | 7,1 ± 0,6 | 6,7; 7,5 | 6,9 | 6,5–8,3 |
| RTO, yazma (s) | Elle yönetim, önce planlı geçiş | 10 | 6,5 ± 0,7 | 6,0; 7,0 | 6,4 | 5,7–7,7 |
| Yeni birincil (s) | CloudNativePG, önce planlı geçiş | 10 | 27,5 ± 0,4 | 27,2; 27,8 | 27,4 | 27,0–28,3 |
| Yeni birincil (s) | Percona, önce planlı geçiş | 10 | 22,1 ± 0,9 | 21,4; 22,7 | 21,9 | 21,1–23,7 |
| Yeni birincil (s) | Elle yönetim, önce planlı geçiş | 10 | 6,7 ± 0,9 | 6,1; 7,4 | 6,8 | 5,0–8,1 |
| Tam toparlanma, T2 (s) | CloudNativePG, yeniden başlatma | 10 | 220,3 ± 0,6 | 219,9; 220,8 | 220,5 | 219,5–221,3 |
| Tam toparlanma, T2 (s) | CloudNativePG, önce planlı geçiş | 10 | 50,2 ± 0,9 | 49,6; 50,8 | 50,3 | 48,5–51,2 |
| Tam toparlanma, T2 (s) | Percona, önce planlı geçiş | 10 | 32,0 ± 0,8 | 31,4; 32,6 | 31,8 | 31,0–33,3 |
| Tam toparlanma, T2 (s) | Elle yönetim, yeniden başlatma | 10 | 10,5 ± 0,5 | 10,1; 10,9 | 10,2 | 10,1–11,5 |
| Tam toparlanma, T2 (s) | Elle yönetim, önce planlı geçiş | 10 | 8,8 ± 1,5 | 7,7; 9,9 | 8,3 | 7,5–11,4 |
| Kaybolan onaylı yazma | CloudNativePG, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | CloudNativePG, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Percona, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | CloudNativePG, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Percona, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Çift birincil yazması | Elle yönetim, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | CloudNativePG, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Percona, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim, yeniden başlatma | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Belirsiz yazma | Elle yönetim, önce planlı geçiş | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | CloudNativePG, yeniden başlatma | 10 | 13 ± 1 | 13; 13 | 13 | 12–14 |
| Hatalı yazma denemesi | CloudNativePG, önce planlı geçiş | 10 | 20 ± 2 | 19; 22 | 20 | 16–23 |
| Hatalı yazma denemesi | Percona, önce planlı geçiş | 10 | 25 ± 4 | 22; 28 | 24 | 22–36 |
| Hatalı yazma denemesi | Elle yönetim, yeniden başlatma | 10 | 8 ± 2 | 7; 9 | 8 | 6–11 |
| Hatalı yazma denemesi | Elle yönetim, önce planlı geçiş | 10 | 23 ± 4 | 20; 26 | 22 | 14–29 |

**Tablo B.9.** Yük altında yedek.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| Yedek süresi (s) | CloudNativePG | 10 | 273,1 ± 0,4 | 272,8; 273,4 | 273,1 | 272,3–273,6 |
| Yedek süresi (s) | Percona | 10 | 256,6 ± 7,7 | 251,1; 262,1 | 258,9 | 246,1–266,9 |
| Yedek süresi (s) | Elle yönetim | 10 | 217,2 ± 0,3 | 217,0; 217,4 | 217,2 | 216,7–217,5 |
| p99 gecikme, önce (ms) | CloudNativePG | 10 | 5,2 ± 1,5 | 4,1; 6,3 | 5,9 | 3,2–6,8 |
| p99 gecikme, önce (ms) | Percona | 10 | 5,3 ± 1,6 | 4,1; 6,4 | 6,0 | 3,4–6,9 |
| p99 gecikme, önce (ms) | Elle yönetim | 10 | 5,1 ± 1,6 | 4,0; 6,2 | 5,3 | 3,2–6,9 |
| p99 gecikme, yedek sırasında (ms) | CloudNativePG | 10 | 5,4 ± 1,4 | 4,4; 6,4 | 6,2 | 3,3–6,6 |
| p99 gecikme, yedek sırasında (ms) | Percona | 10 | 6,4 ± 0,9 | 5,8; 7,1 | 6,6 | 4,2–7,3 |
| p99 gecikme, yedek sırasında (ms) | Elle yönetim | 10 | 5,8 ± 0,9 | 5,1; 6,4 | 6,0 | 3,2–6,5 |
| En yavaş yazma, yedek sırasında (ms) | CloudNativePG | 10 | 74 ± 30 | 52; 96 | 82 | 27–124 |
| En yavaş yazma, yedek sırasında (ms) | Percona | 10 | 111 ± 47 | 78; 145 | 110 | 37–183 |
| En yavaş yazma, yedek sırasında (ms) | Elle yönetim | 10 | 128 ± 41 | 98; 157 | 132 | 35–197 |
| En uzun yazma boşluğu (s) | CloudNativePG | 10 | 0,1 ± 0,0 | 0,1; 0,1 | 0,1 | 0,1–0,2 |
| En uzun yazma boşluğu (s) | Percona | 10 | 0,2 ± 0,0 | 0,1; 0,2 | 0,2 | 0,1–0,2 |
| En uzun yazma boşluğu (s) | Elle yönetim | 10 | 0,2 ± 0,0 | 0,1; 0,2 | 0,2 | 0,1–0,2 |
| Hatalı yazma denemesi | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hatalı yazma denemesi | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |

**Tablo B.10.** Felaket: zorla silme.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| Kaybolan onaylı yazma | CloudNativePG | 10 | 3869 ± 1755 | 2614; 5125 | 4432 | 784–5956 |
| Kaybolan onaylı yazma | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 182 ± 396 | -101; 466 | 0 | 0–1116 |
| Kaybın süresi (s) | CloudNativePG | 10 | 192,0 ± 87,7 | 129,3; 254,7 | 219,8 | 38,1–296,5 |
| Kaybın süresi (s) | Percona | 10 | 0,0 ± 0,0 | 0,0; 0,0 | 0,0 | 0,0 |
| Kaybın süresi (s) | Elle yönetim | 10 | 9,1 ± 19,7 | -5,0; 23,2 | 0,0 | 0,0–55,7 |
| Geri yükleme (s) | CloudNativePG | 10 | 87,1 ± 2,6 | 85,3; 88,9 | 86,6 | 84,1–91,5 |
| Geri yükleme (s) | Percona | 10 | 59,3 ± 3,1 | 57,1; 61,5 | 60,2 | 54,0–63,0 |
| Geri yükleme (s) | Elle yönetim | 10 | 30,3 ± 0,4 | 30,0; 30,5 | 30,2 | 29,7–30,8 |
| RTO, yazma (s) | CloudNativePG | 10 | 48,5 ± 0,9 | 47,9; 49,1 | 48,7 | 47,2–49,4 |
| RTO, yazma (s) | Percona | 10 | 41,4 ± 2,7 | 39,5; 43,3 | 42,3 | 36,9–44,5 |
| RTO, yazma (s) | Elle yönetim | 10 | 21,9 ± 1,1 | 21,1; 22,7 | 21,2 | 21,0–23,2 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 88,7 ± 2,5 | 86,9; 90,5 | 88,1 | 85,7–93,0 |
| Tam toparlanma, T2 (s) | Percona | 10 | 62,0 ± 3,0 | 59,8; 64,2 | 62,8 | 56,6–65,7 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 32,6 ± 0,4 | 32,3; 32,8 | 32,6 | 32,1–33,1 |

**Tablo B.11.** Felaket: ani çökme.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| Kaybolan onaylı yazma | CloudNativePG | 10 | 3851 ± 1741 | 2606; 5096 | 4404 | 814–5933 |
| Kaybolan onaylı yazma | Percona | 10 | 468 ± 337 | 227; 709 | 396 | 41–1042 |
| Kaybolan onaylı yazma | Elle yönetim | 10 | 649 ± 372 | 383; 915 | 668 | 30–1124 |
| Kaybın süresi (s) | CloudNativePG | 10 | 192,3 ± 87,0 | 130,0; 254,5 | 219,9 | 40,4–296,4 |
| Kaybın süresi (s) | Percona | 10 | 23,1 ± 16,8 | 11,0; 35,1 | 19,5 | 1,7–51,8 |
| Kaybın süresi (s) | Elle yönetim | 10 | 32,2 ± 18,6 | 18,9; 45,5 | 33,1 | 1,2–55,9 |
| Geri yükleme (s) | CloudNativePG | 10 | 87,7 ± 2,4 | 86,0; 89,4 | 87,8 | 83,8–91,0 |
| Geri yükleme (s) | Percona | 10 | 60,8 ± 3,6 | 58,3; 63,4 | 61,4 | 55,6–65,1 |
| Geri yükleme (s) | Elle yönetim | 10 | 30,9 ± 2,8 | 28,9; 32,8 | 30,2 | 28,8–38,5 |
| RTO, yazma (s) | CloudNativePG | 10 | 48,3 ± 1,9 | 46,9; 49,7 | 48,9 | 43,9–50,6 |
| RTO, yazma (s) | Percona | 10 | 42,7 ± 3,2 | 40,4; 44,9 | 44,1 | 37,3–45,9 |
| RTO, yazma (s) | Elle yönetim | 10 | 30,4 ± 0,0 | 30,4; 30,5 | 30,4 | 30,4–30,5 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 89,5 ± 2,4 | 87,8; 91,2 | 89,6 | 85,6–92,8 |
| Tam toparlanma, T2 (s) | Percona | 10 | 64,1 ± 3,5 | 61,6; 66,6 | 65,3 | 57,5–68,4 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 33,3 ± 2,7 | 31,3; 35,3 | 32,7 | 31,1–40,8 |

**Tablo B.12.** Belirli bir ana geri yükleme.

| Ölçüt | Yaklaşım | n | Ortalama ± ss | %95 GA | Ortanca | En az–en çok |
|---|---|---|---|---|---|---|
| Hedeften önce olup gelmeyen | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hedeften önce olup gelmeyen | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hedeften önce olup gelmeyen | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hedeften sonra olup gelen | CloudNativePG | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hedeften sonra olup gelen | Percona | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Hedeften sonra olup gelen | Elle yönetim | 10 | 0 ± 0 | 0; 0 | 0 | 0 |
| Geri yükleme (s) | CloudNativePG | 10 | 87,6 ± 3,2 | 85,3; 89,8 | 88,3 | 82,0–92,3 |
| Geri yükleme (s) | Percona | 10 | 61,0 ± 4,2 | 58,0; 64,1 | 60,5 | 55,0–67,8 |
| Geri yükleme (s) | Elle yönetim | 10 | 30,0 ± 0,4 | 29,7; 30,3 | 30,1 | 29,0–30,5 |
| RTO, yazma (s) | CloudNativePG | 10 | 47,0 ± 2,6 | 45,1; 48,9 | 47,5 | 41,8–50,2 |
| RTO, yazma (s) | Percona | 10 | 42,5 ± 3,1 | 40,3; 44,7 | 43,0 | 36,8–46,2 |
| RTO, yazma (s) | Elle yönetim | 10 | 22,2 ± 0,7 | 21,7; 22,7 | 22,1 | 21,1–23,2 |
| Tam toparlanma, T2 (s) | CloudNativePG | 10 | 89,2 ± 3,2 | 87,0; 91,5 | 89,9 | 83,8–94,0 |
| Tam toparlanma, T2 (s) | Percona | 10 | 64,1 ± 4,6 | 60,9; 67,4 | 63,7 | 57,7–70,8 |
| Tam toparlanma, T2 (s) | Elle yönetim | 10 | 32,6 ± 0,5 | 32,2; 32,9 | 32,6 | 31,4–33,2 |
