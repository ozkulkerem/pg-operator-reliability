// All Turkish UI text lives here. Code identifiers stay English.
// Facts carry a source link and the date they were checked (thesis rule: no unverified facts).

export const SOURCES = {
  cnpgFailover: {
    label: "CNPG failover dokümanı (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/failover.md",
  },
  cnpgInstanceManager: {
    label: "CNPG instance manager dokümanı (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/instance_manager.md",
  },
  cnpgServices: {
    label: "CNPG servis yönetimi dokümanı (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/service_management.md",
  },
  cnpgReplication: {
    label: "CNPG replikasyon dokümanı (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/replication.md",
  },
  cnpgMonitoring: {
    label: "CNPG izleme dokümanı (release-1.30)",
    url: "https://github.com/cloudnative-pg/cloudnative-pg/blob/release-1.30/docs/src/monitoring.md",
  },
  chaosMeshPodChaos: {
    label: "Chaos Mesh PodChaos dokümanı",
    url: "https://github.com/chaos-mesh/website/blob/master/docs/simulate-pod-chaos-on-kubernetes.md",
  },
} as const;
export const CHECKED_ON = "2026-12-07";

export const NAV = {
  home: "Kontrol paneli",
  experiments: "Deneyler",
  method: "Amaç ve yöntem",
  grafana: "Grafana",
  brand: "pgrel · PostgreSQL operatör güvenilirliği",
};

export const FAULTS: Record<string, { label: string; short: string; description: string }> = {
  "primary-pod-kill": {
    label: "Primary pod'u sert öldür",
    short: "Sert öldürme",
    description:
      "Primary sunucunun pod'u bekleme süresi 0 ile zorla silinir (kubectl delete pod --grace-period=0 --force). Bir çökmeyi taklit eder: eski primary kendini düzgün kapatamaz.",
  },
  "primary-pod-delete-graceful": {
    label: "Primary pod'u nazikçe sil",
    short: "Nazik silme",
    description:
      "Primary sunucunun pod'u normal şekilde silinir (kubectl delete pod). Bakım sırasında bir pod'un taşınmasına benzer: eski primary kendini düzenli kapatmaya çalışır.",
  },
};

export const TARGETS: Record<string, { label: string; description: string }> = {
  cnpg: {
    label: "CloudNativePG (CNPG)",
    description: "PostgreSQL'i Kubernetes'te yöneten operatör. Failover'ı kendi instance manager'ı yapar.",
  },
};

export const STAGES: Record<string, { label: string; description: string }> = {
  preflight: { label: "Ön kontrol", description: "Küme sağlıklı mı? 3 sunucu hazır ve primary belli olana kadar beklenir." },
  prepare_table: { label: "Tablo hazırlığı", description: "Ölçüm tablosu (write_probe) sıfırdan oluşturulur." },
  warmup: { label: "Isınma", description: "Yazıcı arızadan önce bir süre normal yazar; bu, kesintiyi karşılaştıracağımız normal durumdur." },
  inject_fault: { label: "Arıza (T0)", description: "Seçilen arıza verilir. Bu an T0'dır; bütün süreler buna göre ölçülür." },
  failover_watch: { label: "Failover izleme", description: "Operatörün yeni primary seçmesi ve kümenin yeniden sağlıklı olması (T2) izlenir." },
  post_fault_writes: { label: "Toparlanma sonrası yazma", description: "Küme sağlıklı olduktan sonra yazıcı birkaç saniye daha yazar." },
  verify: { label: "Doğrulama", description: "Onaylanmış her yazmanın tabloda olup olmadığına bakılır (RPO)." },
  save: { label: "Kayıt", description: "Ham veri ve özetler results/ klasörüne yazılır." },
  rest: { label: "Dinlenme", description: "Bir sonraki tekrardan önce küme dinlendirilir." },
};
export const STAGE_ORDER = ["preflight", "prepare_table", "warmup", "inject_fault", "failover_watch", "post_fault_writes", "verify", "save"];

export const MILESTONES: Record<string, string> = {
  target_primary_selected: "Operatör yeni primary adayını seçti",
  primary_switched: "Yeni primary devrede",
  cluster_healthy: "Küme yeniden sağlıklı (T2)",
};

export const STATUS: Record<string, { label: string; icon: string }> = {
  running: { label: "Çalışıyor", icon: "●" },
  done: { label: "Tamamlandı", icon: "✓" },
  failed: { label: "Hata", icon: "✕" },
  cancelled: { label: "İptal edildi", icon: "■" },
  incomplete: { label: "Yarım kaldı", icon: "!" },
};

// Metric glossary: what we measure and why.
export const METRICS: { key: string; label: string; definition: string; why: string }[] = [
  {
    key: "rto_write_s",
    label: "RTO (yazma)",
    definition: "T1 − T0: arıza anından, kesintiden sonraki ilk başarılı yazmaya kadar geçen süre.",
    why: "Uygulamanın veritabanına yazamadığı süre işin durduğu süredir. Tezde 'ne kadar sürede toparlanıyor?' sorusunun ana cevabı.",
  },
  {
    key: "outage_window_s",
    label: "Kesinti penceresi",
    definition: "Kesintiden önceki son başarılı yazma ile kesintiden sonraki ilk başarılı yazma arasındaki süre.",
    why: "RTO arıza anından ölçülür. Ama nazik silmede eski primary bir süre daha yazma kabul edebilir. Kesinti penceresi, yazıcının gerçekten yazamadığı süreyi gösterir.",
  },
  {
    key: "first_error_s",
    label: "İlk hata",
    definition: "Arızadan sonra yazıcının ilk hata aldığı an (T0'a göre).",
    why: "Arızanın uygulamaya ne zaman yansıdığını gösterir.",
  },
  {
    key: "target_selected_s",
    label: "Aday seçildi",
    definition: "Operatörün yeni primary adayını belirlediği an (Cluster durumundaki targetPrimary alanı).",
    why: "Arızayı fark etme süresini, adayın göreve başlama süresinden ayırmaya yarar.",
  },
  {
    key: "primary_switched_s",
    label: "Primary değişti",
    definition: "Cluster durumunda currentPrimary alanının yeni sunucuyu gösterdiği an.",
    why: "Aday seçimi ile bu an arasındaki fark, operatörün güvenlik bekleyişlerini (ör. primary lease) ortaya çıkarır.",
  },
  {
    key: "full_recovery_s",
    label: "Tam toparlanma (T2)",
    definition: "Küme tekrar 'sağlıklı' ve 3 sunucunun 3'ü de hazır olduğunda geçen süre.",
    why: "Yazma geri gelse bile yedeklilik henüz dönmemiş olabilir; T2 kümenin bir sonraki arızaya hazır olduğu andır.",
  },
  {
    key: "rpo_lost_count",
    label: "RPO (kayıp yazma)",
    definition: "İstemciye 'başarılı' dönen (onaylanmış) ama deney sonunda tabloda bulunmayan kayıt sayısı.",
    why: "Onaylanmış verinin kaybolması geri getirilemeyen zarardır (ödeme, sipariş). Tezin ikinci ana ölçütü.",
  },
  {
    key: "ambiguous_writes",
    label: "Belirsiz yazma",
    definition: "İstemciye hata dönen ama tabloda bulunan kayıt (bağlantı commit sırasında koptu).",
    why: "Kayıp değildir, ama uygulama yeniden denerse aynı kaydı iki kez yazma riski doğurur.",
  },
  {
    key: "failed_writes",
    label: "Hatalı deneme",
    definition: "Arızadan sonra hata alan yazma denemesi sayısı.",
    why: "Kullanıcıların kaç isteğinin başarısız olacağına dair kaba bir gösterge.",
  },
];

export const METHOD = {
  title: "Amaç ve yöntem",
  purpose: {
    heading: "Deneyin amacı",
    paragraphs: [
      "PostgreSQL kendi başına yeni bir primary seçmez. Kubernetes'te bu işi operatör yapar. Bu deney, operatörün bir arıza anında ne kadar hızlı toparlandığını (RTO) ve onaylanmış veri kaybedip kaybetmediğini (RPO) ölçer.",
      "Benzetme: Bir test pisti kuruyoruz. Arabalar (CNPG, ileride Percona ve elle yönetim) ve engeller (pod öldürme, ileride node kapatma, ağ kesme) değişir; kronometre (ölçüm motoru) hep aynı kalır. Böylece karşılaştırma adil olur.",
    ],
  },
  setup: {
    heading: "Deney düzeneği",
    items: [
      "Lokal Kind kümesi: 1 kontrol + 3 işçi node (Kubernetes v1.37.0).",
      "CloudNativePG v1.30.2 ile PostgreSQL 18.7: 1 primary + 2 standby, her biri ayrı node'da. Replikasyon CNPG varsayılanı: senkron replikasyon kapalı.",
      "Yazıcı bilgisayarda çalışır, kümeye NodePort ile bağlanır. Servisin seçicisini CNPG yönetir, servis her zaman primary'yi gösterir.",
      "Prometheus ve Grafana kümenin içinde çalışır. Canlı izleme içindir; tezdeki sayılar her zaman sonuç dosyalarından gelir.",
    ],
  },
  steps: {
    heading: "Bir tekrarın adımları",
  },
  whyNodePort: {
    heading: "Neden port-forward değil?",
    text: "kubectl port-forward tek bir pod'a bağlanır ve primary değişince kopar; o zaman failover'ı değil port-forward'ı ölçmüş oluruz. Ayrıca yazıcı, arıza komutu ve durum izleyici aynı Python sürecinde çalıştığı için T0 ve T1 aynı saatten okunur.",
  },
  limits: {
    heading: "Sınırlamalar",
    items: [
      "Lokal Kind kümesi: sonuçlar gerçek bir veri merkezinin mutlak değerleri değil, aynı koşullardaki karşılaştırmalar için anlamlıdır.",
      "Yük hafif: saniyede yaklaşık 20 tek satırlık yazma. Ağır yükte replikasyon gecikmesi ve RPO farklı çıkabilir.",
      "Ölçüm çözünürlüğü: yazıcı 50 ms'de bir yazar. Örnek 1'de kesinti sırasında her bağlantı denemesinin ~1 s sürdüğü görüldü; kesintinin bitişi en fazla ~1 s geç yakalanabilir.",
      "Durum izleyici kümeyi kubectl ile ~0,3 s aralıkla sorgular; T2 bu kadar geç yakalanabilir.",
    ],
  },
  findings: {
    heading: "Şimdiye kadar doğrulanan davranışlar",
    items: [
      {
        title: "Primary lease (sert öldürme)",
        text: "CNPG aynı anda iki primary olmasın diye bir Kubernetes Lease nesnesi kullanır. Eski primary kirayı bırakamadan çökerse aday, kirayı leaseDurationSeconds (varsayılan 15 s) boyunca değişmeden görmeden primary olamaz.",
        source: "cnpgFailover" as const,
      },
      {
        title: "Smart shutdown (nazik silme)",
        text: "CNPG pod'u kapatırken önce smart shutdown yapar: yeni bağlantıları reddeder, açık bağlantıların çalışmasına izin verir. Bu, smartShutdownTimeout (varsayılan 180 s) kadar sürer; sonra fast shutdown ile açık bağlantılar kesilir.",
        source: "cnpgInstanceManager" as const,
      },
    ],
  },
};

export const UI = {
  clusterCard: {
    title: "Küme durumu",
    primary: "Primary",
    ready: "Hazır sunucu",
    phase: "Faz",
    healthy: "Sağlıklı",
    unhealthy: "Sağlıklı değil",
    lease: "Primary lease süresi",
    smartShutdown: "Smart shutdown süresi",
    unreachable: "Kümeye ya da API'ye ulaşılamadı.",
    versions: "Sürümler",
  },
  startForm: {
    title: "Yeni deney",
    target: "Hedef (yönetim şekli)",
    fault: "Arıza türü",
    repetitions: "Tekrar sayısı",
    repetitionsHelp: "Her tekrar temiz bir başlangıçla yapılır. Tez için en az 10; deneme için 1-3 yeterli.",
    interval: "Yazma aralığı (ms)",
    intervalHelp: "Yazıcının iki yazma arasındaki süre. Küçük aralık daha ince ölçüm demektir.",
    warmup: "Isınma (s)",
    warmupHelp: "Arızadan önce normal yazma süresi.",
    postFault: "Toparlanma sonrası yazma (s)",
    rest: "Tekrarlar arası dinlenme (s)",
    start: "Deneyi başlat",
    starting: "Başlatılıyor…",
    busy: "Şu anda çalışan bir deney var.",
    goToActive: "Çalışan deneye git",
    estimate: "Tahmini süre",
  },
  experiment: {
    stages: "Aşamalar",
    run: "Tekrar",
    liveChart: "Yazıcı: her 0,25 s'deki başarılı ve hatalı yazmalar",
    liveChartHelp: "Yatay eksen arızaya göre saniye (T0 = 0). Kırmızı bölge yazıcının veritabanına yazamadığı süredir.",
    success: "başarılı",
    failure: "hatalı",
    timeline: "Küme olay çizelgesi",
    results: "Sonuçlar",
    medians: "Medyan (en az – en çok)",
    interpretation: "Otomatik ön yorum",
    interpretationHelp: "Kurallara dayalı ve yalnız doğrulanmış operatör davranışlarına dayanır. Kural tutmazsa açıklama uydurulmaz.",
    noInterpretation: "Otomatik açıklama yok.",
    comment: "Yorumum",
    commentPlaceholder: "Bu deneyle ilgili gözlemlerin, soruların, tezde nasıl kullanacağın…",
    save: "Kaydet",
    saved: "Kaydedildi",
    grafana: "Grafana panelleri",
    grafanaHelp: "Prometheus'tan canlı metrikler. Grafana yalnız kümenin ayakta olduğu süredeki verileri gösterir; tez sayıları sonuç dosyalarındandır.",
    openGrafana: "Grafana'da aç",
    cancel: "Deneyi durdur",
    download: "İndir",
    config: "Deney ayarları",
    waiting: "Veri bekleniyor…",
    source: "kaynak",
    migrated: "Bu deney eski (Türkçe adlı) sonuçlardan taşındı; canlı olay kaydı yok.",
    noGrafanaData: "Bu deney için kayıtlı bir zaman aralığı yok (eski kümede, olay kaydı tutulmadan yapıldı). Grafana verisi gösterilemiyor; sonuçlar aşağıdaki tablodadır.",
  },
  list: {
    title: "Deneyler",
    empty: "Henüz deney yok.",
    started: "Başlangıç",
    target: "Hedef",
    fault: "Arıza",
    runs: "Tekrar",
    status: "Durum",
    rto: "Medyan RTO",
    outage: "Medyan kesinti",
    lost: "Kayıp yazma",
  },
};
