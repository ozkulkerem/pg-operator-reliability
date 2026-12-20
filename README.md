# pg-operator-reliability

Yüksek lisans tezi deney düzeneği. **PostgreSQL Kubernetes operatörlerinin** (CloudNativePG ve Percona) ve operatörsüz elle yönetimin yedekleme, yük devretme (failover) ve sürüm yükseltme sırasındaki güvenilirliğini **RTO** ve **RPO** üzerinden ölçer. Deneyler bir web panelinden başlatılır ve aşama aşama canlı izlenir. Grafana panelleri sayfaya gömülüdür.

- Büyük resim ve yol haritası: [docs/IMPLEMENTATION-PLAN.md](docs/IMPLEMENTATION-PLAN.md)
- Panel planı: [docs/UI-PLAN.md](docs/UI-PLAN.md)
- Örnek raporları: [docs/examples/](docs/examples/)

> Dosya, klasör ve değişken adları İngilizce; belgeler ve arayüz metinleri Türkçe.

## Durum
| Örnek | İçerik | Durum |
|---|---|---|
| 1 | CNPG + primary pod öldürme | ✅ [rapor](docs/examples/example-01.md) |
| Panel | Next.js arayüz + FastAPI + Prometheus/Grafana | ✅ |
| 4 | Chaos Mesh: pod öldürme, ağ ayrımı (komşu / tam) | 🟡 ilk koşular, [rapor](docs/examples/example-04.md) |
| 2 | Percona Operator for PostgreSQL v3.1.1 (Patroni) | 🟡 ilk koşular, [rapor](docs/examples/example-02.md) |
| 3, 5, 6 | Elle yönetim, yedek ve geri yükleme, küçük sürüm yükseltme (deneme koşuları: `results/dev-*`) | ✅ |
| 8, 9 | Asıl kampanya `campaign-02` (40 senaryo × 10 koşu) çalışıyor; sonra karşılaştırma sayfası | 🟡 |

## Mimari
```
Tarayıcı ─► frontend/ (Next.js, :3000) ── REST + SSE ──► backend/ (FastAPI, :8000) ──► pgrel deney motoru
                 │ iframe                                     │ /metrics                    │
                 ▼                                            ▼                             ▼
          Grafana (:13000) ◄── Prometheus (:19090) ◄── API + CNPG metrikleri      Kind kümesi "pgrel"
                                                                                   PostgreSQL :15432 (NodePort)
```
Arayüz ölçmez, deney motorunu çağırır. Tez sayıları her zaman `results/` altındaki dosyalardan gelir.

## Gerekenler (Windows)
Docker Desktop, `kind` v0.33.0, `kubectl`, Helm v3 (Chaos Mesh için), Python 3.11, Node.js ≥ 20.9.

## Kurulum ve çalıştırma
```powershell
powershell -ExecutionPolicy Bypass -File deploy\setup.ps1   # küme + CNPG + PostgreSQL + Prometheus + Grafana + Chaos Mesh + bağımlılıklar
powershell -File deploy\start.ps1                           # API ve arayüz (iki pencere)
```
| Adres | Ne |
|---|---|
| http://127.0.0.1:3000 | Deney paneli |
| http://127.0.0.1:8000/docs | API dokümanı |
| http://127.0.0.1:13000 | Grafana (anonim görüntüleme; düzenleme için admin/admin, yalnız lokal) |
| http://127.0.0.1:19090 | Prometheus |

Hedef değiştirme (aynı anda tek PostgreSQL kümesi çalışır; diğeri durdurulur, verisi korunur), `backend/` içinden ya da panelden:
```powershell
..\.venv\Scripts\python -m pgrel.switch percona   # ya da: cnpg | status
```

Komut satırından deney (panel olmadan), `backend/` içinden:
```powershell
..\.venv\Scripts\python -m pgrel.cli --target cnpg --fault primary-pod-kill --repetitions 3 --group example-01
```

Silme: `powershell -File deploy\teardown.ps1` (sonuç dosyalarına dokunmaz).

## Sonuç dosyaları
`results/<group>/<tarih-saat>/`:
- `config.json` (ayarlar, sürümler, operatör ayarları), `summary.csv`, `SUMMARY.md` (tablo + otomatik ön yorum)
- `events.jsonl` (panelden başlatılan deneylerin canlı olay kaydı), `status.json`, `comments.json` (kullanıcı notu)
- `run-NN/attempts.csv` (her yazma denemesi; zaman T0'a göre), `run-NN/events.csv` (küme durum çizelgesi), `run-NN/summary.json`, `run-NN/operator.log`

Ölçüm tanımı değişirse ham CSV'lerden yeniden hesaplama: `python -m pgrel.recompute ../results/<group>/<tarih-saat>`

## Depo yapısı
```
backend/   pgrel/ (writer, verifier, targets/cnpg, experiment, summary, interpretation, cli, recompute, api/)
frontend/  Next.js arayüz (Türkçe metinler: content/tr.ts)
deploy/    kind-config, setup/start/teardown betikleri, cnpg/, monitoring/ (Prometheus, Grafana, dashboard)
results/   ham veri ve özetler
docs/      plan ve örnek raporları
```
