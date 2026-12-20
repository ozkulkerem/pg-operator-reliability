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

## Sonradan görülen sorun: CNPG'de bir kopya yanlış zaman çizgisinde kaldı (2026-12-20)

- `20261219-181021` koşusu bitince CNPG 3/3 sağlıklı görünüyordu. Küme sonra uyutuldu; 2026-12-20'de uyandırılınca `pg-exp-3` açılamadı ve 15 dakika boyunca yeniden başlayıp durdu.
- PostgreSQL hatası: "requested timeline 3 is not a child of this server's history". `pg-exp-3` zaman çizgisi 2'de 0/9000028'e kadar ilerlemiş; yeni primary (`pg-exp-1`) ise 0/70C2B60'ta zaman çizgisi 3'e ayrılmış.
- `pg-exp-3` dondurulan sunucu değildi (dondurulan: `pg-exp-2`).
- Aynı belirti 2026-12-07'de 60 s'lik dondurmadan sonra da görülmüştü (`results/ui/20261207-113318/after/`).
- **Açık soru:** kopya neden yeni primary'ye geçmedi ve küme neden sağlıklı göründü?
- **Sonuç:** "3/3 sağlıklı", bütün kopyaların yeni primary'yi izlediği anlamına gelmiyor. Motorun sağlık denetimine zaman çizgisi ve akış denetimi eklenmeli. Bu koşudaki 621,8 s'lik tam toparlanma süresi de bu yüzden geçerli sayılmamalı.
- Kanıt: `20261219-181021/after/`.
