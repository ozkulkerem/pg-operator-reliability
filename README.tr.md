# pg-operator-reliability

[English](README.md) · **Türkçe**

Yüksek lisans tezi deney düzeneği. **PostgreSQL Kubernetes operatörlerinin** (CloudNativePG ve Percona Operator for PostgreSQL) ve operatörsüz elle yönetimin (StatefulSet + çalışma kılavuzu) yük devretme, yedekleme ve geri yükleme, küçük sürüm yükseltme sırasındaki güvenilirliğini uygulamanın gözünden kesinti (**RTO**) ve veri kaybı (**RPO**) olarak ölçer. Deneyler bir web panelinden başlatılır ve aşama aşama izlenir; Grafana panelleri sayfaya gömülüdür.

![Karşılaştırılan düzen: yazıcı, Service, birincil/kopyalar ve yedek deposu aynı; yalnızca yöneten değişir](docs/images/architecture.svg)

> Tez: *PostgreSQL Kubernetes Operatörleri ile Otomatik Yedekleme, Yük Devretme ve Sürüm Yükseltme İşlemlerinin Güvenilirlik Analizi* (Sakarya Üniversitesi, Bilgisayar Mühendisliği yüksek lisans).

## Sınanan sürümler
| Bileşen | Sürüm |
|---|---|
| CloudNativePG | 1.30.2 (yedek: Barman Cloud eklentisi 0.16.0) |
| Percona Operator for PostgreSQL | 3.1.1 (Patroni 4.1.5, pgBackRest) |
| PostgreSQL | 18.7 |
| Kubernetes | kind 0.33.0 (Kubernetes 1.37.0), küme başına 3 sunucu, aksi belirtilmedikçe eşzamansız kopyalama |
| Arıza verme | Chaos Mesh, `kubectl delete pod`, kind düğümünde `docker pause` |

## Durum
- **Asıl kampanya `campaign-02` bitti:** 40 senaryo × 10 koşu (2026-12-20 → 2026-12-21). Ham veri: [`results/campaign-02/`](results/campaign-02/); veri denetimi: [`docs/campaign-02-audit.md`](docs/campaign-02-audit.md); ham veriden üretilen tez tabloları ve şekilleri: [`docs/thesis/campaign-02/`](docs/thesis/campaign-02/).
- **CloudNativePG bulgusu:** Birincilin düğümü dondurulunca terfi etmeyen kopya donmuş eski birincile bağlı kalıyor ve düğüm çözülünce eski zaman çizgisine sapıyor; operatör bu sırada kümeyi sağlıklı bildiriyor (10 koşunun 10'u). Doğrulama deneyiyle birlikte: [`docs/cnpg-stuck-standby.md`](docs/cnpg-stuck-standby.md), [`docs/b5-verification-plan.md`](docs/b5-verification-plan.md), İngilizce özet: [`docs/cnpg-stuck-standby.en.md`](docs/cnpg-stuck-standby.en.md). CNPG hata kaydı: [#12286](https://github.com/cloudnative-pg/cloudnative-pg/issues/12286).

## Mimari
![Deney düzeneği: deney motoru bilgisayarda, PostgreSQL ve yönetim bileşenleri kind kümesinde](docs/images/testbed.svg)

Her şey tek bilgisayarda çalışır. Yönetim bileşenleri (operatör, Chaos Mesh, Prometheus, Grafana, RustFS) kontrol düzlemi düğümünde, her PostgreSQL sunucusu ayrı bir işçi düğümünde durur; böylece bir düğüm arızası operatörü götürmez. Panel (Next.js) API ile (FastAPI) REST ve sunucu olaylarıyla (SSE) konuşur. Şekillerdeki metinler İngilizcedir; panelde aynı çizimler Türkçe de görülebilir.

Arayüz ölçmez, deney motorunu çağırır. Tez sayıları her zaman `results/` altındaki dosyalardan gelir.

**Bir koşu nasıl ölçülür:** Yazıcı, kümenin okuma-yazma Service'i üzerinden her 50 ms'de bir satır ekler ve her denemeyi (zaman, başarı, hata) kaydeder. Arızadan sonra motor kümeyi yeniden sağlıklı olana kadar izler. Sonda doğrulayıcı, onaylanmış her yazmanın yeni birincilde olup olmadığına bakar (RPO). Kesinti, başarılı yazmalar arasındaki en uzun boşluktur.

## Panel
Panel deneyleri başlatır, aşama aşama izler ve yaklaşımları koşu koşu karşılaştırır. Varsayılan dili İngilizcedir; üst çubuktaki **EN | TR** düğmesiyle Türkçeye geçilir.

![Deney sayfası: aşamalar ve arıza çevresinde yazıcının başarılı ve hatalı yazmaları](docs/images/panel-experiment.png)

![Karşılaştırma sayfası: her koşu bir nokta, seçilen koşunun yazmaları aynı zaman ekseninde](docs/images/panel-compare.png)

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
..\.venv\Scripts\python -m pgrel.switch percona   # ya da: cnpg | manual | status
```

Komut satırından deney (panel olmadan), `backend/` içinden:
```powershell
..\.venv\Scripts\python -m pgrel.cli --target cnpg --fault primary-pod-kill --repetitions 3 --group example-01
```

Silme: `powershell -File deploy\teardown.ps1` (sonuç dosyalarına dokunmaz).

`deploy/` içindeki bütün parolalar ve anahtarlar (Grafana admin/admin, nesne deposu anahtarları) yalnız lokal kind kümesi için test değerleridir.

## Sonuç dosyaları
`results/<group>/<tarih-saat>/`:
- `config.json` (ayarlar, sürümler, operatör ayarları), `summary.csv`, `SUMMARY.md` (tablo + otomatik ön yorum)
- `events.jsonl` (panelden başlatılan deneylerin canlı olay kaydı), `status.json`, `comments.json` (kullanıcı notu)
- `run-NN/attempts.csv` (her yazma denemesi; zaman arıza anına, T0'a göre), `run-NN/events.csv` (küme durum çizelgesi), `run-NN/summary.json`, `run-NN/operator.log`

Ölçüm tanımı değişirse ham CSV'lerden yeniden hesaplama: `python -m pgrel.recompute ../results/<group>/<tarih-saat>`

## Depo yapısı
```
backend/   pgrel/ (writer, verifier, targets/{cnpg,percona,manual}, faults, scenarios, experiment, campaign, summary, stats, cli, api/)
frontend/  Next.js panel
deploy/    kind ayarı, setup/start/teardown betikleri, cnpg/, percona/, manual/, backup/, chaos-mesh/, monitoring/
results/   ham veri ve özetler
docs/      planlar, kampanya notları, denetimler, örnek raporları
```

## Dil
Dosya, klasör ve değişken adları İngilizce. Panel varsayılan olarak İngilizcedir; üst çubuktaki EN | TR düğmesiyle Türkçeye geçilir (seçim tarayıcıda saklanır). Sonuç özetleri (`SUMMARY.md`) ve `docs/` ile `results/*/NOTES.md` altındaki çalışma notlarının çoğu Türkçedir.

## Lisans
[MIT](LICENSE)
