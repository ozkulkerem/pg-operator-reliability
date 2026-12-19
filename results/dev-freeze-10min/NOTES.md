# 10 dakikalık node dondurma: üç hedef

2026-12-19, 1'er koşu, istemci zaman aşımı 2 s, asenkron replikasyon. Ön sonuç; kampanya değil.

| Hedef | Koşu | Yazma kesintisi | Yeni primary | Tam toparlanma | Kayıp |
|---|---|---|---|---|---|
| Percona | `20261219-182210` | 26,2 s | 24,6 s | 620,4 s | 0 |
| Elle, hızlı ekip (30 + 30 s) | `dev-manual/20261219-174646` | 63,5 s | 63,3 s | 621,8 s | 0 |
| CNPG | `20261219-181021` | 71,7 s | 66,8 s | 621,8 s | 0 |
| Elle, yavaş ekip (60 + 240 s) | `dev-manual/20261219-175735` | 304,3 s | 304,3 s | 621,9 s | 0 |

- CNPG failover'a 49,9 s'de başladı. Donan sunucu operatörde 48,0 s'ye kadar "hazır" görünüyordu.
- Donma bitince üç hedefte de küme ~20 s içinde 3/3 oldu; elle müdahale gerekmedi (elle hedefte runbook yeniden kopyaladı).

Ortak kod değişikliğinden sonra kontrol, primary pod öldürme (1'er koşu): CNPG yazma kesintisi 18,5 s (`20261219-180924`), Percona 2,3 s (`20261219-182130`); kayıp 0. Percona'nın diğer koşularıyla ve ön testle uyumlu.
