# Prova: rehearsal-01 (2026-12-20)

Hiç denenmemiş 11 senaryo, 1'er koşu. Amaç kampanya aracını sınamaktı; tez sonucu değildir.

- 11 senaryonun hepsi hatasız bitti.
- CNPG 10 dk node dondurma: küme 621,9 s'de sağlıklı göründü, ama `pg-exp-3` 180 s sonra da primary'yi izlemiyordu. Dondurulan sunucu `pg-exp-1` idi. Araç günlükleri sakladı ve kümeyi yeniden kurdu (`20261220-030456/`). Aynı belirti 2026-12-07 ve 2026-12-19'da da görülmüştü; nedeni açık soru.
- CNPG pod'u düzgün kapatma: eski primary ~180 s daha yazma kabul etti (RTO 184,7 s), ama uygulamanın yazamadığı süre 4,2 s. Bu yüzden kesinti için "en uzun commit boşluğu" okunmalı.
