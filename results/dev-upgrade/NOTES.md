## Deneme koşuları: küçük sürüm yükseltme (2026-12-09)

Kodun çalıştığını görmek için **1'er koşu**. Tezde kullanılmaz, sayılar yön göstericidir. Asıl ölçüm asıl kampanyada 10'ar koşuyla yapılacak.

| Senaryo | Klasör | Primary | Yazamadığı süre (en uzun commit boşluğu) | RTO (T0'dan) | Tam yükseltme (T2) | Kayıp |
|---|---|---|---|---|---|---|
| CNPG, `restart` (varsayılan) | `20261209-005639` | değişmedi (pg-exp-1) | 12,4 s | 217,3 s | 217,4 s | 0 |
| CNPG, `switchover` | `20261209-010213` | pg-exp-1 → pg-exp-3 | 4,0 s | 28,7 s | 51,7 s | 0 |
| Percona (Patroni switchover) | `20261209-010745` | değişti | 2,2 s | 23,8 s | 33,8 s | 0 |

### Gözlemler
- **CNPG `restart`:**
  - Standby'lar ~24 s'de yenilendi. Primary switchover yapılmadan yeniden başlatıldı; operatör durumu "Primary instance is being restarted without a switchover".
  - Primary pod'unun kapanması ~180 s sürdü. Bu süre boyunca yazıcının açık bağlantısı hatasız yazdı. Bekleme süresinin smartShutdownTimeout (180 s) olduğu **henüz doğrulanmadı (açık soru)**; doğrulamak için `smartShutdownTimeout` değiştirilerek denenebilir.
  - RTO T0'dan ölçüldüğü için 217 s görünüyor, ama kullanıcı yalnız 12,4 s yazamadı. Uzun süren işlemlerde kullanıcı açısından ölçüt **en uzun commit boşluğu**dur.
- **Yenileme sırası:**
  - Üç senaryoda da önce standby'lar, en son primary yenilendi.
  - CNPG'de standby sırası iki koşuda farklıydı (`restart` koşusunda önce pg-exp-2, `switchover` koşusunda önce pg-exp-3). Dokümandaki "highest serial" ifadesinin ne anlama geldiği **açık soru**.
- **Percona:** Eski primary'nin pod'u ancak primary değiştikten sonra silindi (22,96 s'de primary değişti, 24,3 s'de pod kapanmaya başladı). Bu, v3.1.1 kaynak kodundaki sırayla uyumlu.
- **Hata düzeltildi:** İlk Percona denemesinde kurulum dosyası tek bir `List` olarak uygulanınca istemci tarafı doğrulama hata verdi. Nesneler artık tek tek uygulanıyor (`lifecycle._apply`).
