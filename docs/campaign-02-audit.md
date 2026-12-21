# campaign-02 veri denetimi

Denetim tarihi: 2026-12-22. Kampanya 2026-12-20 03:40'ta başladı, 2026-12-21 20:23:56'da bitti (`results/campaign-02/campaign.log`).

## 1. Tamlık
- `progress.json`: 40 senaryonun 40'ı `done`, hiçbirinde `errors` kaydı yok.
- Her deney klasöründe `run-01` … `run-10` var; her `summary.csv` 10 satır.
- `campaign.err.log` 0 bayt.
- Günlükte uyarı olarak yalnız `cnpg-node-freeze` koşularının 10'unda da `STUCK STANDBY` var (bilinen bulgu, aşağıda).

Eksik koşu yok, yeniden koşu gerekmiyor.

## 2. Aykırı değerler
Ölçüt: en uzun yazma boşluğu ortancadan 3,5 sağlam z-puanından (MAD ile) ve 2 s'den fazla uzaksa. İşaretlenenler:

| Senaryo | Koşular | Değer | Yorum |
|---|---|---|---|
| percona-pod-kill | 3, 4, 10 | 5,7 / 5,8 / 5,4 s (ortanca 3,3) | Dağılım iki tepeli görünüyor; ölçüm hatası işareti yok. Bulgular bölümünde dağılım olarak gösterilecek. |
| percona-pod-kill-chaos | 3, 4 | 5,3 / 5,4 s (ortanca 3,3) | Aynı desen. |
| cnpg-pod-delete | 4 | 4,2 s (ortanca 2,2) | Küçük fark. |
| cnpg-node-freeze | 9 | 65,7 s (ortanca 71,8) | Küçük fark. |
| manual-partition-sync-fast | 8 | 69,3 s (ortanca 67,1) | Küçük fark. |
| manual-restore-delete | 7, 9 | 23,1 s (ortanca 21,1) | Küçük fark. |
| percona-restore-crash | 2, 7 | 37,5 / 37,1 s (ortanca 43,9) | Küçük fark. |

Hiçbiri veri dışı bırakılmıyor: hepsinin olay kaydı (`events.csv`) olağan.

## 3. İncelenen iki tuhaflık

### 3.1 manual-restore-delete: 10 koşunun 2'sinde kayıp
Koşu 1: 706 yazma (35,3 s), koşu 8: 1116 yazma (55,8 s). Diğer 8 koşuda kayıp 0.

- Kurtarılan sunucunun günlüğünde (`run-08/operator.log`) son işlem 23:52:43; küme silinmeden önceki ~55 s arşive ulaşmamış. Kayıpsız koşu 2'de son işlem silmeye birkaç saniye kala.
- Neden: PostgreSQL kapanırken arşivleme açıksa son WAL dosyasını kapatıp arşivciyi bir kez daha uyandırır (`ShutdownXLOG`, "rotate the last XLOG file so that all the remaining records are archived", https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/backend/access/transam/xlog.c, okundu 2026-12-22). Zorla silmede pod'a yine kısa bir kapanma süresi tanınır (kubernetes.io pod-termination, `backup_ops.py` içinde 2026-12-09 kaydı). Son dosya bu kısa sürede arşive yüklenirse kayıp yok, yetişmezse son arşivden bu yana yazılanlar kayıp. 8/10 yetişti, 2/10 yetişmedi.
- Bu bir ölçüm hatası değil, yarış durumu (race). Tezde böyle yazılacak.
- Açık soru: iki koşuda neden yetişmediği (rclone yükleme süresi mi, SIGKILL zamanlaması mı) bu kayıtlardan anlaşılmıyor.

### 3.2 cnpg-pod-delete: yazma boşluğu 2 s, ama T1 182 s
Koşu 1 kaydı: T0'dan sonra 180,4 s boyunca bütün yazmalar başarılı; 180,44 s'de `AdminShutdown`, 182,1 s'de yeni birincil `pg-exp-2`, 193,6 s'de sağlıklı.

- Neden: CNPG pod silinince önce "smart" kapatma yapar: yeni bağlantı kabul etmez, açık bağlantılar `smartShutdownTimeout` (varsayılan 180 s) dolana kadar yazmaya devam eder; sonra "fast" kapatmaya geçer (https://cloudnative-pg.io/docs/1.30/instance_manager/, "Shutdown control" ve "Primary Isolation", okundu 2026-12-22). Aynı sayfa birincilin pod'unu silmek yerine önce switchover yapılmasını öğütler.
- Yazıcı tek ve açık bir bağlantı kullandığı için 180 s kesinti görmedi. 10 koşunun 10'unda aynı (T1 182,5–184,7 s).
- Tezde yazılacak: bu senaryoda T1 ve T2 kesinti süresi değil, kapanma bekleme süresidir. Ana ölçüt (en uzun yazma boşluğu) bu yüzden doğru sonucu verir.
- Açık soru: Bu 180 s içinde yeni bağlantı açmaya çalışan bir uygulama hata alır mı? Yazıcı yeni bağlantı açmadığı için ölçülmedi.

## 4. Bilinen bulgu: CNPG node dondurmada geride kalan kopya
`cnpg-node-freeze`: 10/10 koşuda bir kopya 180 s içinde akışa dönmedi (T2 boş, küme yeniden kuruldu). Percona ve elle yönetimde 0/10. İnceleme yol haritası B5'te.

## 5. Ham özet tablo
Sütunlar: yazma boşluğu ortanca / en az / en çok (s), T2 ortanca (s), T2'si boş koşu sayısı, kayıp ortanca / en çok, ayrık beyin yazmaları (10 koşu toplamı), belirsiz yazmalar (toplam), başarısız denemeler (toplam), aykırı koşular.

```
scenario                          gap med     min     max  T2 med T2none lost med lostmax  sb amb  fail outliers
percona-pod-kill                      3.3     3.2     5.8     8.1      0        0       0   0   0   269 [3, 4, 10] [5.7, 5.8, 5.4]
cnpg-pod-kill                        18.5    17.7    19.6    30.7      0        0       0   0   0   187 [] []
manual-pod-kill                       2.4     2.4     2.5     5.7      0        0       0   0   0    78 [] []
manual-pod-kill-chaos                 2.4     2.3     3.4     5.8      0        0       0   0   0    79 [] []
percona-pod-kill-chaos                3.3     3.2     5.4     8.2      0        0       0   0   0   245 [3, 4] [5.3, 5.4]
cnpg-pod-kill-chaos                  18.1    17.5    19.6    30.5      0        0       0   0   0   187 [] []
cnpg-pod-delete                       2.2     2.1     4.2   193.6      0        0       0   0   0    23 [4] [4.2]
percona-pod-delete                    3.2     2.3     3.4     9.6      0        0       0   0   0   239 [] []
manual-pod-delete                     3.3     2.3     3.5     5.7      0        0       0   0   0    65 [] []
manual-node-freeze-fast              63.8    63.3    65.4   621.9      0        0       0   0   0   337 [] []
manual-node-freeze-slow             305.9   303.5   306.9   621.7      0        0       0   0   0  1749 [] []
percona-node-freeze                  28.1    24.1    34.2   621.3      0        0       0   0   0   140 [] []
cnpg-node-freeze                     71.8    65.7    72.9     nan     10        0       0   0   0   465 [9] [65.7]
cnpg-partition-peers                  0.1     0.1     0.1    90.3      0        0       0   0   0     0 [] []
percona-partition-peers               0.1     0.1     0.1   102.1      0        0       0   0   0     0 [] []
manual-partition-peers                0.1     0.1     0.1    96.4      0        0       0   0   0     0 [] []
manual-partition-async                0.1     0.1     0.1    96.4      0        0       0   0   0     0 [] []
percona-partition-async              13.4    12.9    13.7    98.5      0      281     341   0   0  2656 [] []
cnpg-partition-async                  0.3     0.1     0.5   223.2      0     4076    4231 26400   0    10 [] []
cnpg-partition-sync                  82.3    77.7    90.5   223.4      0        0       0   0  17  6025 [] []
percona-partition-sync               29.3    24.7    33.4    97.8      0        0       0   0   0  2700 [] []
manual-partition-sync-fast           67.1    66.8    69.3   195.5      0        0       0   0   1   331 [8] [69.3]
manual-partition-sync-slow           95.6    95.5    95.8    96.4      0        0       0   0 470   470 [] []
manual-upgrade-restart                2.4     2.3     3.6    10.2      0        0       0   0   0    83 [] []
manual-upgrade-switchover             1.2     0.8     1.5     8.3      0        0       0   0   0   231 [] []
percona-upgrade-switchover            1.4     1.2     3.2    31.8      0        0       0   0   0   253 [] []
cnpg-upgrade-restart                 13.4    12.4    14.4   220.5      0        0       0   0   0   130 [] []
cnpg-upgrade-switchover               4.1     3.9     5.2    50.3      0        0       0   0   0   202 [] []
cnpg-backup                           0.1     0.1     0.2   273.0      0        0       0   0   0     0 [] []
percona-backup                        0.2     0.1     0.2   258.8      0        0       0   0   0     0 [] []
manual-backup                         0.2     0.1     0.2   217.2      0        0       0   0   0     0 [] []
manual-restore-delete                21.1    20.9    23.1    32.6      0        0    1116   0   0   477 [7, 9] [23.1, 23.1]
percona-restore-delete               41.4    36.3    43.9    62.8      0        0       0   0   0  5171 [] []
cnpg-restore-delete                  47.3    45.9    48.0    88.1      0     4432    5956   0   0   638 [] []
cnpg-restore-crash                   48.7    43.7    50.4    89.6      0     4404    5933   0   0   498 [] []
percona-restore-crash                43.9    37.1    45.7    65.3      0      396    1042   0   0  5139 [2, 7] [37.5, 37.1]
manual-restore-crash                 30.2    30.2    30.3    32.7      0      668    1124   0   0    10 [] []
manual-restore-pitr                  22.0    21.0    23.1    32.6      0      455     456   0   0   481 [] []
percona-restore-pitr                 42.4    36.3    45.4    63.7      0      460     468   0   0  5273 [] []
cnpg-restore-pitr                    45.8    40.5    48.6    89.9      0      466     484   0   0   609 [] []
```
