# Plan: Deney arayüzü (Next.js + FastAPI + Grafana) ve İngilizce adlandırma

## Context
Örnek 1 komut satırından çalışıyor (`olcum/deney.py`). Hocanın isteği (Toplantı 1): bir **kullanıcı paneli**. Panelden işlemler başlatılacak, Grafana üzerine kurulabilecek. Kerem'in istekleri:
- Düğmeyle deney başlatmak, aşamaları canlı takip etmek
- Açıklama, sonuç ve yorum bölümleri
- Sayfadaki metinler **Türkçe**: amaç, yöntem, neyi neden ölçtüğümüz
- Grafana entegre olacak
- **Dosya ve değişken adları tamamen İngilizce**

Kerem'in kararları (2026-12-07):
- **Next.js arayüz + FastAPI API**
- Mevcut Türkçe adlı kod ve sonuçlar **şimdi İngilizceye çevrilecek**
- Yorum: **otomatik ön yorum + kullanıcı notu**
- Grafana: **sayfaya gömülü + ayrıca açılabilir**

Altın kural (07 taslağı): Arayüz **ölçmez**, ölçüm motorunu çağırır. Sayılar yine dosyalardan gelir; arayüz bozulsa bile sonuçlar güvende kalır.

## Hedef mimari
```
Tarayıcı ─► Next.js (frontend/, :3000)  ── Türkçe sayfalar, canlı aşama, grafikler, yorum
               │ REST + SSE                 │ iframe (gömülü paneller)
               ▼                            ▼
          FastAPI (backend/, :8000) ──/metrics──► Prometheus (Kind içinde) ──► Grafana (Kind içinde)
               │  tek seferde tek deney (kilit)        ▲ CNPG pod metrikleri (9187)
               ▼
          deney motoru (pgrel paketi): writer · verifier · targets/cnpg · experiment (olay yayar)
               ▼
          Kind kümesi (CNPG) ── NodePort 15432 ── results/<deney>/<zaman>/... (CSV/JSON + comments.json)
```

## Yeni depo düzeni (adların hepsi İngilizce; docs içeriği Türkçe kalır)
```
backend/
  pgrel/                     # Python paketi (eski olcum/)
    kube.py                  # kubectl / kubectl_json (eski kube.py)
    writer.py                # Writer, Attempt (eski yazici.py: Yazici, Deneme)
    verifier.py              # table_ids, compute_metrics (eski dogrulayici.py)
    targets/cnpg.py          # CnpgTarget, ClusterStatus (eski hedef_cnpg.py)
    experiment.py            # run_once / run_experiment + olay geri çağrısı (eski deney.py'nin çekirdeği)
    summary.py               # write_summary (SUMMARY.md, summary.csv)
    interpretation.py        # kurala dayalı Türkçe ön yorum
    cli.py                   # python -m pgrel.cli ... (eski deney CLI)
    recompute.py             # eski yeniden.py
    api/main.py              # FastAPI uygulaması
    api/runner.py            # arka plan iş parçacığı, olay kuyruğu, SSE yayını, iptal
    api/metrics.py           # prometheus_client göstergeleri
  requirements.txt
  scripts/migrate_example01.py   # eski sonuçları yeni adlara çevirir
frontend/                    # Next.js (App Router, TypeScript)
deploy/
  kind-config.yaml           # + Grafana/Prometheus portları
  setup.ps1 / teardown.ps1   # eski kur.ps1 / sil.ps1
  cnpg/ operator-1.30.2.yaml, cluster.yaml
  monitoring/ prometheus.yaml, grafana.yaml, dashboards/experiment.json
results/                     # eski sonuclar/
docs/ IMPLEMENTATION-PLAN.md (eski UYGULAMA-PLANI.md), examples/example-01.md, UI-PLAN.md
```
**Adlandırma sözlüğü** (CSV/JSON alanları):

| Eski | Yeni |
|---|---|
| `no, bas_s, bit_s, basarili, tabloda, hata` | `id, start_s, end_s, success, in_table, error` |
| `t_s, olay, ayrinti` | `t_s, event, detail` |
| `rto_yazma_s` | `rto_write_s` |
| `kesinti_penceresi_s` | `outage_window_s` |
| `ilk_hata_s` | `first_error_s` |
| `yeni_primary_secildi_s` | `primary_switched_s` |
| `tam_toparlanma_s` | `full_recovery_s` |
| `onayli_yazma` / `hatali_yazma` | `confirmed_writes` / `failed_writes` |
| `rpo_kayip_adet`, `rpo_kayip_sure_s` | `rpo_lost_count`, `rpo_lost_span_s` |
| `belirsiz_yazma` | `ambiguous_writes` |
| `primary-pod-sil` / `primary-pod-sil-nazik` | `primary-pod-kill` / `primary-pod-delete-graceful` |

Tablo adı `yazma_testi` → `write_probe`; küme ve ad alanı adları da İngilizce: `pgdeney` → `pg-exp`, `cnpg-deney` → `cnpg-exp`, `pgtez` → `pgrel`. Bunun için küme yeniden kurulacak; zaten Grafana portları için de gerekli.

## Aşamalar

### A0. Doğrulama denemeleri (önce, küçük)
Bunlar tahmin; kaynağı açılarak ya da denenerek doğrulanacak:
- Next.js 16.5 hangi Node sürümünü istiyor? Node v20.19.5 yetmezse Node LTS kurulumu ayrıca sorulacak.
- Kind içindeki Prometheus, bilgisayardaki FastAPI `/metrics` adresine `host.docker.internal` ile ulaşabiliyor mu? Ulaşamazsa yedek yol: Pushgateway.
- Grafana 13'te gömme ayarları: `allow_embedding`, anonim görüntüleyici, `kiosk`/`d-solo` adresleri. Kaynak: resmî doküman.
- CNPG metrik portu ve adı (9187 `metrics`). Kaynak: CNPG 1.30 monitoring dokümanı.

### A1. İngilizceye çevirme ve motoru olay yayar hâle getirme
- `olcum/` → `backend/pgrel/` (yukarıdaki eşleme). Davranış aynı kalır.
- Tek fark: `run_once(..., on_event)` her aşamada olay yayar:
  - Aşamalar: `preflight`, `prepare_table`, `warmup`, `inject_fault`, `failover_watch`, `post_fault_writes`, `verify`, `save`, `done` / `failed` / `cancelled`
  - Ara olaylar: `target_primary_selected`, `primary_switched`, `cluster_healthy`
  - Ayrıca 100 ms'lik yazma özetleri (`write_tick`: başarılı/hatalı sayısı, gecikme)
- `Writer`'a anlık sayaçlar eklenir (kilitli okunur).
- `Attempt`, `ClusterStatus`, `compute_metrics` mantığı **değişmez**. Var olan fonksiyonlar yeniden kullanılır: `metrikler` → `compute_metrics`, `ozet_yaz` → `write_summary`, `kosuyu_hesapla` → `recompute_run`.
- `scripts/migrate_example01.py`: `sonuclar/ornek-01/*` → `results/example-01/*` (sütun ve anahtar adları sözlükle). Sonra `recompute` çalıştırılır; metrikler eski SONUC.md ile birebir aynı mı diye karşılaştırılır. Aynıysa eski klasörler silinir.

### A2. FastAPI (backend/pgrel/api)
| Uç | İş |
|---|---|
| `GET /api/cluster` | primary, hazır sunucu, faz, kira süresi, sürümler |
| `POST /api/experiments` | `{target, fault, repetitions, interval_s, warmup_s, post_fault_s}` → `id`; meşgulse 409 |
| `GET /api/experiments` | geçmiş (klasörlerden okunur) |
| `GET /api/experiments/{id}` | ayar, durum, koşu özetleri, otomatik yorum |
| `GET /api/experiments/{id}/stream` | SSE: aşama, ara olaylar, write_tick, koşu sonucu |
| `POST /api/experiments/{id}/cancel` | güvenli iptal (yazıcıyı durdur, kümeyi sağlıklı bekle) |
| `GET/PUT /api/experiments/{id}/comments` | kullanıcı notu → `comments.json` (git'e girer) |
| `GET /metrics` | Prometheus: `pgrel_write_success_total`, `pgrel_write_failure_total`, `pgrel_write_latency_seconds`, `pgrel_experiment_stage`, `pgrel_fault_injected_timestamp` |

Deney bir arka plan iş parçacığında çalışır. Olaylar kuyruktan SSE'ye akar; geç bağlanan sayfa geçmiş olayları da alır.

### A3. İzleme (deploy/monitoring, helm'siz)
- kind-config'e portlar eklenir: Grafana `127.0.0.1:13000`, Prometheus `127.0.0.1:19090`.
- **Prometheus** (Deployment + RBAC):
  - CNPG pod'larını Kubernetes servis keşfiyle 1 s aralıkla çeker
  - FastAPI `/metrics` adresini `host.docker.internal:8000`'den çeker (A0 sonucuna göre)
- **Grafana:** datasource ve dashboard provisioning ile kurulur. Anonim görüntüleyici açık, gömme açık.
- Dashboard `experiment.json` panelleri:
  1. Saniyedeki başarılı/hatalı yazma
  2. Yazma gecikmesi
  3. Primary kim (rol)
  4. Replikasyon gecikmesi
  5. Deney aşaması
- `setup.ps1` hepsini kurar.

### A4. Next.js arayüz (frontend/, UI metinleri Türkçe)
- `/` **Ana sayfa**
  - Küme durumu kartı
  - "Yeni deney" formu: hedef, arıza türü, tekrar, aralık
  - **Deneyi Başlat** düğmesi
  - Her alanın yanında "bu nedir?" açıklaması
- `/experiments/[id]` **Deney sayfası**
  - Aşama adımları (tekrar başına ilerleme)
  - Canlı yazma grafiği (SSE'den)
  - Küme olay zaman çizelgesi
  - Gömülü Grafana panelleri + "Grafana'da aç" linki
  - **Sonuç** tablosu ve medyanlar
  - **Otomatik yorum**
  - **Yorumum** kutusu (kaydet)
  - CSV indirme
- `/experiments` **Geçmiş**
- `/method` **Amaç ve Yöntem**
  - Deneyin amacı, düzenek şeması
  - Ölçülen değerler ve neden ölçüldükleri: T0, T1, RTO, kesinti penceresi, T2, RPO, belirsiz yazma
  - Arıza türleri, sınırlamalar, sürümler
- Türkçe metinler tek dosyada (`frontend/content/tr.ts`). Kod adları İngilizce.
- Grafikler için önce dataviz rehberine bakılacak.

### A5. Otomatik yorum kuralları (interpretation.py)
Yalnız **doğrulanmış** olgulara dayanır, kaynak linkiyle:
- Sert öldürmede `primary_switched_s` ≈ kümeden okunan `leaseDurationSeconds` + birkaç saniye ise: "Bekleyişin büyük kısmı primary lease" ([failover.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md))
- Nazik silmede `first_error_s` ≈ `smartShutdownTimeout` ise: "Smart shutdown boyunca açık bağlantılar yazdı" ([instance_manager.md](https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md))
- `rpo_lost_count` > 0 ise ya da belirsiz yazma varsa uyarı
- Tekrarlar arası yayılım büyükse "aykırı koşu" notu

Kuralı tutmayan durum için yorum uydurulmaz: "Otomatik açıklama yok" yazılır.

### A6. Belgeler ve notlar
- `README.md` ve `docs/` yeni adlarla güncellenir.
- `docs/UI-PLAN.md` = bu planın Türkçe kopyası.
- Tez notları (`DEVAM.md`, günlük, `09`) yeni yollara göre güncellenir.
- Commit/push yalnız Kerem onaylayınca yapılır.

## Doğrulama (uçtan uca)
1. `deploy/setup.ps1` → `kubectl get pods -A`: CNPG, Prometheus ve Grafana çalışıyor. `http://127.0.0.1:13000` açılıyor.
2. Taşıma betiği → `recompute` → Örnek 1 metrikleri eski SONUC.md ile aynı.
3. `python -m pgrel.cli --fault primary-pod-kill --repetitions 1` → CLI eskisi gibi çalışıyor; RTO ~20 s civarı, RPO 0.
4. `uvicorn pgrel.api.main:app` + `npm run dev` → tarayıcıda Deneyi Başlat. Şunlar görülmeli:
   - Aşamalar sırayla ilerliyor
   - Canlı grafikte ~20 s'lik hata bölgesi var
   - Grafana panelinde aynı düşüş görünüyor
   - Sonuç tablosu ve otomatik yorum ("lease") çıkıyor
   - Yorum kaydedilip sayfa yenilenince duruyor
5. İptal düğmesi: deney yarıda durur, küme sağlıklı hâle döner.
6. Tarayıcı otomasyonuyla (Claude in Chrome) ekran görüntüleri alınır; tezin Yöntem bölümünde kullanılabilir.

## Bilinçli olarak kapsam dışı (sonraki örnekler)
Percona/elle hedefleri, Chaos Mesh arızaları, yedek/upgrade işlemleri ve deney kuyruğu. Mimari bunlara hazır: `targets/`, `fault` seçenekleri ve aşama olayları genişletilebilir.
