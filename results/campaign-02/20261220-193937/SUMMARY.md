# Deney sonucu: percona × minor-upgrade

- Başlangıç: 2026-12-20T19:39:56+03:00 · Tekrar: 10 · Yazma aralığı: 0.05 s
- Sürümler: {'operator_image': 'docker.io/percona/percona-postgresql-operator:3.1.1', 'postgres_image': 'docker.io/percona/percona-distribution-postgresql:18.7.1-2', 'patroni_version': '4.1.5', 'chaos_mesh_image': 'cr.chaos-mesh.dev/chaos-mesh/chaos-mesh:v2.8.9'}
- Ayarlar: {'lease_duration_s': 30, 'lease_holder': 'pg-exp-instance1-n5fp-0', 'loop_wait_s': 10, 'smart_shutdown_timeout_s': None, 'synchronous': None, 'retry_timeout_s': None}
- Bu dosya otomatik üretildi. Süreler saniye; T0 = arıza komutunun verildiği an.

| Koşu | Eski → yeni primary | İlk hata | RTO (yazma) | Kesinti penceresi | En uzun commit boşluğu | Aday seçildi | Primary değişti | Tam toparlanma | Onaylı | Hatalı | RPO kayıp | Çift primary yazması | Belirsiz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | pg-exp-instance1-mhsc-0 → pg-exp-instance1-p7wn-0 | 20.699 | **21.887** | 1.236 | 1.236 | 22.046 | 22.046 | 32.025 | 934 | 23 | **0** | 0 | 0 |
| 2 | pg-exp-instance1-mp6h-0 → pg-exp-instance1-8sq8-0 | 19.95 | **21.268** | 1.366 | 1.366 | 21.692 | 21.057 | 30.956 | 910 | 26 | **0** | 0 | 0 |
| 3 | pg-exp-instance1-rzdp-0 → pg-exp-instance1-68jn-0 | 22.199 | **25.358** | 3.204 | 3.204 | 23.724 | 23.724 | 32.998 | 915 | 23 | **0** | 0 | 0 |
| 4 | pg-exp-instance1-q7s9-0 → pg-exp-instance1-j4s6-0 | 20.137 | **21.964** | 1.872 | 1.872 | 21.331 | 21.331 | 31.319 | 907 | 36 | **0** | 0 | 0 |
| 5 | pg-exp-instance1-4gvn-0 → pg-exp-instance1-d9vg-0 | 20.993 | **24.105** | 3.157 | 3.157 | 22.403 | 22.403 | 32.943 | 915 | 22 | **0** | 0 | 0 |
| 6 | pg-exp-instance1-fnxr-0 → pg-exp-instance1-jzv5-0 | 19.749 | **22.011** | 2.308 | 2.308 | 21.239 | 21.239 | 31.178 | 897 | 25 | **0** | 0 | 0 |
| 7 | pg-exp-instance1-jrzx-0 → pg-exp-instance1-84fm-0 | 22.333 | **23.459** | 1.17 | 1.17 | 24.042 | 23.394 | 33.304 | 961 | 22 | **0** | 0 | 0 |
| 8 | pg-exp-instance1-t2zv-0 → pg-exp-instance1-hgfc-0 | 19.765 | **20.991** | 1.27 | 1.27 | 21.234 | 21.234 | 31.679 | 927 | 24 | **0** | 0 | 0 |
| 9 | pg-exp-instance1-nv4j-0 → pg-exp-instance1-8pcz-0 | 20.768 | **22.136** | 1.416 | 1.416 | 22.339 | 22.339 | 31.956 | 929 | 27 | **0** | 0 | 0 |
| 10 | pg-exp-instance1-4cf8-0 → pg-exp-instance1-dtlt-0 | 20.273 | **21.54** | 1.312 | 1.312 | 21.837 | 21.837 | 31.733 | 926 | 25 | **0** | 0 | 0 |

**İstatistik** (n · ortalama ± standart sapma · %95 güven aralığı · medyan · en az–en çok):
- `rto_write_s`: n=10 · 22.47 ± 1.39 · [21.48, 23.47] · 21.99 · 20.99–25.36
- `outage_window_s`: n=10 · 1.83 ± 0.79 · [1.27, 2.40] · 1.39 · 1.17–3.20
- `max_commit_gap_s`: n=10 · 1.83 ± 0.79 · [1.27, 2.40] · 1.39 · 1.17–3.20
- `primary_switched_s`: n=10 · 22.06 ± 0.92 · [21.40, 22.72] · 21.94 · 21.06–23.72
- `full_recovery_s`: n=10 · 32.01 ± 0.82 · [31.43, 32.59] · 31.84 · 30.96–33.30
- `rpo_lost_count`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `split_brain_writes`: n=10 · 0.00 ± 0.00 · [0.00, 0.00] · 0.00 · 0.00–0.00
- `longest_attempt_s`: n=10 · 0.35 ± 0.47 · [0.01, 0.69] · 0.07 · 0.03–1.05

## Otomatik ön yorum

- **Veri kaybı yok.** 10 koşunun hiçbirinde onaylanmış bir yazma kaybolmadı (RPO = 0). Yük hafif olduğu için bu, ağır yükte de kayıp olmayacağı anlamına gelmez.
- **Ölçüm çözünürlüğü.** Yazıcı 50 ms'de bir yazıyor. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; bu yüzden kesintinin bitişi en fazla ~1 s geç yakalanabilir.
