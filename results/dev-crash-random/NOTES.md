# Ani çökme, rastgele ısınma: doğrulama denemeleri

2026-12-20, 1'er koşu, 50 MB, ısınma 300–600 s arasından (tohum 1 → ikisinde de 514,9 s). Ön sonuç; kampanya değil.

| Hedef | Koşu | Arşivleme aralığı | Kayıp onaylı yazma | Kaybın kapsadığı süre | Tam toparlanma |
|---|---|---|---|---|---|
| Elle | `20261220-015602` | 60 s | 684 | çökmeden önceki 33,9 s | 31,3 s |
| CNPG | `20261220-022538` | 300 s | 4503 | çökmeden önceki 224,9 s | 87,0 s |

- Kayıp iki hedefte de arşivleme aralığının altında kaldı.
- 60 s'lik sabit ısınmada CNPG'nin kaybı en fazla 60 s görünebiliyordu (~1206 yazma); rastgele ısınma bunu düzeltti.
- Percona'da henüz denenmedi.
- Kayıp, çökmenin arşivleme döngüsünün neresine geldiğine bağlıdır; tek koşu ortalamayı göstermez.
