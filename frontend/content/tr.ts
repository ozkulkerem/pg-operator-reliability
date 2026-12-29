// All Turkish UI text lives here (en.ts has the same shape). Code identifiers stay English.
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
  patroniHa: {
    label: "Patroni kaynak kodu, ha.py (v4.1.5)",
    url: "https://github.com/patroni/patroni/blob/v4.1.5/patroni/ha.py",
  },
  chaosMeshPodChaos: {
    label: "Chaos Mesh PodChaos dokümanı",
    url: "https://github.com/chaos-mesh/website/blob/master/docs/simulate-pod-chaos-on-kubernetes.md",
  },
};
export const CHECKED_ON = "2026-12-07";

export const NAV = {
  home: "Kontrol paneli",
  overview: "Genel resim",
  experiments: "Deneyler",
  compare: "Karşılaştırma",
  method: "Amaç ve yöntem",
  guide: "Rehber ve durum",
  grafana: "Grafana",
  brand: "pgrel · PostgreSQL operatör güvenilirliği",
  language: "Dil",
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
  "chaos-pod-kill": {
    label: "Chaos Mesh: primary pod'u öldür",
    short: "Chaos Mesh pod öldürme",
    description:
      "Chaos Mesh PodChaos (pod-kill, gracePeriod 0) primary pod'u öldürür. Sert öldürmenin Chaos Mesh ile yapılan hâlidir; iki yöntemin aynı sonucu verdiğini göstermek için.",
  },
  "chaos-partition-peers": {
    label: "Chaos Mesh: primary'yi standby'lardan ayır",
    short: "Ağ ayrımı (komşular)",
    description:
      "Chaos Mesh NetworkChaos ile primary, belirtilen süre boyunca standby'lardan ve operatörden koparılır (elle yönetimde operatör yoktur). Kubernetes API'ye ulaşmaya devam eder. Uygulama trafiği kesilmez.",
  },
  "chaos-partition-full": {
    label: "Chaos Mesh: primary'yi tamamen ayır (API dahil)",
    short: "Ağ ayrımı (tam)",
    description:
      "Komşu ayrımına ek olarak primary Kubernetes API'den de koparılır; kirasını yenileyemez. Uygulama trafiği kesilmez: eski primary yazma kabul etmeye devam edebilir. Split-brain testi.",
  },
  "node-freeze": {
    label: "Primary'nin node'unu dondur (Docker)",
    short: "Node dondurma",
    description:
      "Primary'nin çalıştığı Kind node'u (bir Docker konteyneri) belirtilen süre boyunca dondurulur (docker pause). Node'daki her şey bir anda cevap vermez: donmuş ya da ağı kopmuş bir makine gibi. Chaos Mesh'in Kubernetes modunda node kapatma olmadığı için Docker ile yapılır.",
  },
  "minor-upgrade": {
    label: "İşlem: küçük sürüm yükseltme (18.6 → 18.7)",
    short: "Sürüm yükseltme",
    description:
      "Arıza değil, bakım işlemi. Her koşudan önce küme PostgreSQL 18.6 ile sıfırdan kurulur; T0'da imaj 18.7'ye çevrilir. Sunucular teker teker yenilenir: önce standby'lar, en son primary. Primary, hedefin varsayılan yöntemiyle güncellenir: CNPG'de yerinde yeniden başlatma, Percona'da her zaman switchover (Patroni), elle yönetimde yerinde yeniden başlatma. Bitiş (T2): üç sunucu da 18.7'de ve hazır.",
  },
  "minor-upgrade-switchover": {
    label: "İşlem: sürüm yükseltme, primary switchover ile (CNPG, elle)",
    short: "Sürüm yükseltme (switchover)",
    description:
      "Aynı yükseltme, ama önce geçiş yapılır (CNPG'de primaryUpdateMethod: switchover, elle yönetimde betik). Primary yeniden başlatılmaz; önce en güncel standby primary yapılır, sonra eski primary kapatılır. Percona zaten böyle çalıştığı için bu seçenek üç hedefi aynı yöntemle karşılaştırır.",
  },
  "backup-under-load": {
    label: "İşlem: yük altında tam yedek",
    short: "Yük altında yedek",
    description:
      "Arıza değil, bakım işlemi. Her koşudan önce küme sıfırdan kurulur, WAL arşivi RustFS'te boş bir klasöre yönlendirilir ve veri yüklenir. T0'da yazıcı çalışırken tam yedek istenir (CNPG: Barman Cloud Plugin, Percona: pgBackRest, elle: pg_basebackup). Bitiş: yedek tamamlandı. Ölçülen: yedek süresi ve yedeğin yazma gecikmesine etkisi.",
  },
  "restore-latest": {
    label: "Felaket: küme silinir, yedekten kurulur (zorla silme)",
    short: "Geri yükleme (zorla silme)",
    description:
      "Kümenin tamamı, pod'ları zorla (--grace-period=0 --force) ve diskleriyle birlikte silinir; sonra yedekten ve arşivlenmiş WAL'dan yeni bir küme kurulur. Kazayla silinen bir kümeye benzer. Zorla silmede bile pod'lara kısa bir kapanma süresi tanınır; operatör bu sürede son WAL'ı arşivleyebilir. Kayıp = arşive yetişmemiş yazmalar.",
  },
  "restore-latest-crash": {
    label: "Felaket: ani çökme, yedekten kurulur",
    short: "Geri yükleme (ani çökme)",
    description:
      "Aynı felaket, ama silmeden önce her sunucudaki PostgreSQL süreçleri aynı anda dondurulur (kill -STOP). Elektrik kesintisi gibi: kimse son WAL'ı arşivleyemez. Kayıp, son arşivlemeden sonraki yazmalardır; üst sınırı arşivleme aralığıdır (archive_timeout).",
  },
  "restore-pitr": {
    label: "İşlem: belirli bir ana geri dönme (PITR)",
    short: "PITR",
    description:
      "Sunucu saatinden bir hedef an alınır, yazıcı bir süre daha yazar, WAL arşive gönderilir; sonra küme silinip yedekten tam o ana kadar geri kurulur. Hatalı bir işlemin (yanlışlıkla silinen tablo gibi) öncesine dönmeye benzer. Kontrol: hedeften önce onaylanan her yazma geri gelmeli, hedeften sonra başlayan hiçbiri gelmemeli.",
  },
};
export const PARTITION_FAULTS = ["chaos-partition-peers", "chaos-partition-full", "node-freeze"];
export const UPGRADE_FAULTS = ["minor-upgrade", "minor-upgrade-switchover"];
export const BACKUP_FAULTS = ["backup-under-load", "restore-latest", "restore-latest-crash", "restore-pitr"];
// Percona always switches the primary over, so it has no separate scenario for it.
export const NOT_FOR_PERCONA_FAULTS = ["minor-upgrade-switchover"];

export const TARGETS: Record<string, { label: string; description: string }> = {
  cnpg: {
    label: "CloudNativePG (CNPG)",
    description: "PostgreSQL'i Kubernetes'te yöneten operatör. Failover'ı kendi instance manager'ı yapar; primary olmak için Kubernetes Lease (kira) kullanır.",
  },
  percona: {
    label: "Percona Operator for PostgreSQL",
    description: "Percona'nın PostgreSQL operatörü. Failover'ı Patroni yapar; lider anahtarını Kubernetes API'de (bir Endpoints nesnesinde) tutar.",
  },
  manual: {
    label: "Elle yönetim (operatörsüz)",
    description: "Resmî postgres imajıyla sade bir StatefulSet. Kubernetes yalnız pod'ları ayakta tutar. Primary cevap vermezse yeni primary'yi seçmek insanın işidir; burada bir gözcü arızayı fark eder, nöbetçinin adımlarını da bir runbook betiği yapar.",
  },
};

export const STAGES: Record<string, { label: string; description: string }> = {
  reset: { label: "Sıfırlama", description: "Yalnız işlemlerde: küme ve diskleri silinir, sıfırdan kurulur (sürüm yükseltmede eski sürümle; yedeklemede boş bir arşiv klasörü, veri yükleme ve gerekiyorsa temel yedekle). Her koşu aynı başlangıç durumundan başlar." },
  preflight: { label: "Ön kontrol", description: "Küme sağlıklı mı? 3 sunucu hazır, primary belli ve iki kopya da onu izliyor olana kadar beklenir. Bir kopya geride kalmışsa küme yeniden kurulur." },
  prepare_table: { label: "Tablo hazırlığı", description: "Ölçüm tablosu (write_probe) sıfırdan oluşturulur." },
  warmup: { label: "Isınma", description: "Yazıcı arızadan önce bir süre normal yazar; bu, kesintiyi karşılaştıracağımız normal durumdur." },
  inject_fault: { label: "Arıza (T0)", description: "Seçilen arıza verilir. Bu an T0'dır; bütün süreler buna göre ölçülür." },
  failover_watch: { label: "Failover izleme", description: "Yeni primary'nin seçilmesi, kümenin yeniden sağlıklı olması ve bütün kopyaların primary'yi izlemesi (T2) beklenir." },
  post_fault_writes: { label: "Toparlanma sonrası yazma", description: "Küme sağlıklı olduktan sonra yazıcı birkaç saniye daha yazar." },
  verify: { label: "Doğrulama", description: "Onaylanmış her yazmanın tabloda olup olmadığına bakılır (RPO)." },
  save: { label: "Kayıt", description: "Ham veri ve özetler results/ klasörüne yazılır." },
  rest: { label: "Dinlenme", description: "Her tekrardan önce (ilki dahil) küme dinlendirilir; böylece her arıza, aynı süredir sağlıklı olan bir kümeye verilir." },
};
export const STAGE_ORDER = ["preflight", "prepare_table", "warmup", "inject_fault", "failover_watch", "post_fault_writes", "verify", "save"];

// "Neyi nasıl ölçüyoruz?" diagram on the start form (components/MeasurementDiagram.tsx).
export const MEASUREMENT = {
  title: "Neyi nasıl ölçüyoruz?",
  intro:
    "Her koşuda dört parça birlikte çalışır. Yazıcı, gözlemci ve arıza anı (T0) aynı bilgisayarın saatini kullanır; bu yüzden süreler birbiriyle doğrudan karşılaştırılabilir.",
  actors: [
    { n: "1", name: "Yazıcı", does: "Her 50 ms'de numaralı bir satır yazar (1, 2, 3…). Bağlantı sabit adrese (NodePort 15432) gider; operatör bu adresi o anki primary'ye yönlendirir.", output: "attempts.csv: her denemenin başlangıcı, bitişi, başarılı/hatalı" },
    { n: "2", name: "Arıza", does: "Isınmadan sonra seçilen arızayı o anki primary'ye verir. Bu an T0'dır.", output: "events.csv: fault_injected, fault_healed" },
    { n: "3", name: "Gözlemci", does: "~0,3 s'de bir kümeye sorar: primary kim, aday kim, kaç sunucu hazır? Değişiklikleri zamanıyla yazar.", output: "events.csv + operator.log" },
    { n: "4", name: "Doğrulayıcı", does: "Koşu bitince tabloyu okur; yazıcının \"onaylandı\" dediği numaralarla karşılaştırır.", output: "summary.json: bütün ölçütler" },
  ],
  selectedFault: "Seçili arıza",
  timelineTitle: "Bir koşunun zaman çizelgesi (ölçeksiz şema)",
  lanes: { writer: "Yazıcı", observer: "Gözlemci" },
  marks: {
    warmup: "ısınma",
    t0: "T0 arıza",
    firstError: "ilk hata",
    selected: "aday seçildi",
    switched: "yeni primary",
    t1: "T1 yazma döndü",
    t2: "T2 hepsi hazır",
    allReady: "3/3 hazır",
  },
  spans: {
    gap: "En uzun commit boşluğu",
    rto: "RTO (yazma) = T1 − T0",
    recovery: "Tam toparlanma = T2 − T0",
  },
  legend: { ok: "başarılı yazma", fail: "hatalı ya da asılı yazma" },
  timelineNote:
    "Kırmızı bölge her arızada farklı görünür: pod öldürmede yazmalar hata verir; node dondurmada hata vermeden asılı kalır (RTO bunu göremez, en uzun commit boşluğu görür); tam ağ ayrımında eski primary bir süre yazmayı kabul etmeye devam edebilir (boşluk küçük kalır ama yazmalar sonra kaybolabilir).",
  verifyTitle: "Koşu bitince doğrulama",
  verify: [
    { name: "Kaybolan onaylı yazma (RPO)", how: "\"Onaylandı\" denen ama tabloda olmayan numaralar. Asıl veri kaybı." },
    { name: "Çift primary yazması", how: "Yeni primary devreye girdikten sonra eski primary'nin onayladığı yazmalar (split-brain kanıtı)." },
    { name: "Belirsiz yazma", how: "Hata aldığı hâlde tabloda olan yazma: bağlantı commit anında koptu, istemci sonucu bilemedi." },
  ],
  limits:
    "Çözünürlük: yazmalar 50 ms, küme durumu ~0,3 s; 1 s'den küçük farklar anlamlı değildir. Ortam tek bilgisayarda Kind: sayılar operatörleri aynı koşullarda karşılaştırmak içindir. Ayrıntı: Amaç ve yöntem sayfası.",
};

export const MILESTONES: Record<string, string> = {
  target_primary_selected: "Operatör yeni primary adayını seçti",
  primary_switched: "Yeni primary devrede",
  cluster_healthy: "Küme yeniden sağlıklı (T2)",
  fault_healed: "Arıza bitti",
  outage_detected: "Alarm: hata fark edildi",
  runbook_started: "Nöbetçi müdahaleye başladı",
  runbook_promoted: "Yeni primary promote edildi",
  standby_stuck: "Bir kopya primary'yi izlemiyor",
  pitr_target: "PITR hedef anı alındı",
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
    key: "max_commit_gap_s",
    label: "En uzun commit boşluğu",
    definition: "Arızadan önceki son başarılı yazmadan itibaren, art arda iki başarılı yazmanın tamamlanması arasındaki en uzun süre.",
    why: "Uygulamanın ilerleyemediği süreyi, hata alsın ya da isteği askıda kalsın, doğrudan gösterir. Donmuş bir node bağlantıyı koparmaz; istek hata vermeden bekler. Kesinti penceresi bunu göremez, bu ölçüt görür.",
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
    definition: "Küme tekrar sağlıklı, 3 sunucunun 3'ü de hazır ve iki kopya da primary'yi izliyor olana kadar geçen süre. 2026-12-20'den önceki deneylerde kopyaların izleyip izlemediği denetlenmiyordu.",
    why: "Yazma geri gelse bile yedeklilik henüz dönmemiş olabilir; T2 kümenin bir sonraki arızaya hazır olduğu andır.",
  },
  {
    key: "healthy_reported_s",
    label: "Sağlıklı göründü",
    definition: "Kümenin kendi durumuna göre 'sağlıklı' olduğu an.",
    why: "T2'den erkense, küme sağlam görünürken bir kopya henüz primary'yi izlemiyordu demektir.",
  },
  {
    key: "replica_stuck",
    label: "Geride kalan kopya",
    definition: "Küme sağlıklı göründükten 180 s sonra bile bir kopyanın primary'yi izlememesi. T2 bu koşuda boş kalır.",
    why: "Böyle bir küme bir sonraki arızaya hazır değildir, ama dışarıdan sağlam görünür. campaign-02'de CNPG node dondurmanın 10 koşusunun 10'unda görüldü.",
  },
  {
    key: "lost_before_crash_s",
    label: "Kaybın kapsadığı süre",
    definition: "Yalnız felaket senaryolarında: kaybolan ilk yazma ile felaket arasındaki süre.",
    why: "Arşivin ne kadar geride kaldığını gösterir; üst sınırı arşivleme aralığıdır.",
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
    key: "longest_attempt_s",
    label: "En uzun tek deneme",
    definition: "Tek bir yazma isteğinin (bağlanma dahil) sürdüğü en uzun süre.",
    why: "İsteklerin askıda kalıp kalmadığını gösterir. Donmuş bir sunucuya giden istek, istemci zaman aşımı yoksa arıza bitene kadar bekleyebilir.",
  },
  {
    key: "split_brain_writes",
    label: "Çift primary yazması (split-brain)",
    definition: "Yeni primary devreye girdikten sonra eski primary'nin kabul ettiği ('kaydedildi' dediği) ama sonunda kaybolan yazmalar.",
    why: "İki sunucunun aynı anda primary gibi davranması (split-brain) en tehlikeli arıza türüdür. Bu sayı, o pencerede kaç işlemin sessizce kaybolduğunu gösterir.",
  },
  {
    key: "lost_before_switch",
    label: "Devir öncesi kayıp",
    definition: "Yeni primary devreye girmeden önce eski primary'nin onayladığı ama standby'lara ulaşmadığı için kaybolan yazmalar.",
    why: "Asenkron replikasyonun bedelini gösterir: onay, standby'a ulaşmayı beklemez.",
  },
  {
    key: "metrics_max_primaries",
    label: "Metriklerde görülen en çok primary",
    definition: "Prometheus'a göre aynı anda primary olduğunu bildiren en çok sunucu sayısı (CNPG metriği).",
    why: "İzleme sisteminin split-brain'i görüp göremediğini sınamak için. Örnek 4'te göremedi: tehlikeli pencerede eski primary ölçülemiyordu.",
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
      "PostgreSQL kendi başına yeni bir primary seçmez. Kubernetes'te bu işi bir operatör (CNPG, Percona) ya da insan yapar. Bu deneyler, üç yönetim şeklinin arıza ve bakım sırasında ne kadar hızlı toparlandığını (RTO) ve onaylanmış veri kaybedip kaybetmediğini (RPO) ölçer.",
      "Benzetme: Bir test pisti kuruyoruz. Arabalar (CNPG, Percona, elle yönetim) ve engeller (pod öldürme, node dondurma, ağ ayrımı, sürüm yükseltme, yedekleme, felaket) değişir; kronometre (ölçüm motoru) hep aynı kalır. Böylece karşılaştırma adil olur.",
    ],
  },
  setup: {
    heading: "Deney düzeneği",
    items: [
      "Lokal Kind kümesi: 1 kontrol + 3 işçi node (Kubernetes v1.37.0).",
      "CloudNativePG v1.30.2 ve Percona Operator for PostgreSQL v3.1.1 (Patroni 4.1.5), ikisinde de PostgreSQL 18.7: 1 primary + 2 standby, her biri ayrı node'da, aynı kaynaklar. Replikasyon varsayılan olarak asenkron.",
      "Elle yönetim: resmî postgres:18.7 imajı, 3 sunuculu StatefulSet, gözcü ve runbook betiği. Kaynaklar ve sağlık kontrolleri operatörlerdekiyle aynı.",
      "Yedekler ve WAL arşivi kümenin içindeki RustFS deposuna gider (S3 uyumlu). CNPG Barman Cloud Plugin, Percona pgBackRest, elle yönetim pg_basebackup ve rclone kullanır.",
      "Aynı anda tek PostgreSQL kümesi çalışır (bellek). Hedef değiştirilince diğeri durdurulur (CNPG: hibernation, Percona: pause, elle: 0 sunucu), verisi korunur ve 30432 kapısı devredilir.",
      "Yazıcı bilgisayarda çalışır, kümeye NodePort ile bağlanır. Servisi operatör (elle yönetimde betik) her zaman primary'ye çevirir.",
      "Prometheus ve Grafana kümenin içinde çalışır. Canlı izleme içindir; tezdeki sayılar her zaman sonuç dosyalarından gelir.",
      "Yönetim bileşenleri (CNPG operatörü, Chaos Mesh kontrolcüsü, Prometheus, Grafana) kontrol düzlemi node'unda, PostgreSQL sunucuları işçi node'larında çalışır. Böylece bir node arızası operatörü de götürüp iki senaryoyu karıştırmaz (2026-12-07'den beri; öncesindeki pod ve ağ deneylerinde operatör node'u etkilenmedi).",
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
      "Durum izleyici kümeyi kubectl ile ~0,3 s aralıkla sorgular; T2'de ayrıca kopyalar denetlendiği için bu an ~1 s geç yakalanabilir.",
      "Elle yönetimdeki fark etme ve müdahale süreleri varsayımdır: hızlı ekip 30 + 30 s, yavaş ekip 60 + 240 s. Bir kaynaktan gelmez.",
      "Arşivleme aralığı hedeflerde farklıdır (CNPG 300 s, Percona 60 s, elle 60 s). Felaketteki kayıp farkı büyük ölçüde bu ayardan gelir.",
      "Operatörler kendi varsayılan ayarlarıyla ölçülür; ayar değiştirilirse sonuç da değişir.",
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
      {
        title: "Primary izolasyonu (ağ ayrımı)",
        text: "CNPG bir primary'yi ancak iki koşul birlikte sağlanırsa 'izole' sayar: Kubernetes API'ye ulaşamıyor ve hiçbir diğer sunucuya ulaşamıyor. O zaman liveness yoklaması başarısız olur ve konteyner smart shutdown ile yeniden başlatılır. Örnek 4'te komşu ayrımında API açık kaldığı için failover olmadı; tam ayrımda primary yeniden başlatıldı.",
        source: "cnpgInstanceManager" as const,
      },
      {
        title: "Patroni kapanırken lider anahtarını bırakır (Percona)",
        text: "Patroni kaynak koduna göre lider kapatılırken, standby'lar son kontrol noktasını aldıysa lider anahtarını siler ve standby'ların hemen yarışmasına izin verir. Örnek 2'de pod silinince yeni primary 2,3 s'de geldi; CNPG'de aynı silmede kira bırakılmadı ve 15 s beklendi. Bu yüzden pod silme Patroni için gerçek bir çökme değildir.",
        source: "patroniHa" as const,
      },
      {
        title: "Ayrım sırasındaki yazma penceresi",
        text: "Doküman, izole primary'nin smart shutdown sırasında açık oturumlardan smartShutdownTimeout (180 s) boyunca yazma kabul edebileceğini, bunun pencereyi daralttığını ama kapatmadığını söyler ve gerekirse smartShutdownTimeout: 0 önerir. Örnek 4'teki tam ayrımda tam bu görüldü: yeni primary devredeyken eski primary ~131 s yazma kabul etti, toplam 4061 onaylı yazma kayboldu.",
        source: "cnpgFailover" as const,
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
    failoverBy: "Failover",
    failoverByHuman: "İnsan (runbook)",
    patroniTtl: "Patroni lider anahtarı (ttl)",
    activeTarget: "Etkin hedef",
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
    warmupMax: "Isınma üst sınırı (s)",
    warmupMaxHelp: "Boş: ısınma sabittir. Dolu: her koşuda ısınma, iki değer arasından rastgele seçilir. Ani çökme için 300 ile 600 önerilir; böylece çökme, arşivleme döngüsünün farklı anlarına denk gelir.",
    postFault: "Toparlanma sonrası yazma (s)",
    postFaultHelp: "Küme toparlandıktan sonra yazıcı bu kadar saniye daha yazar; yeni primary'nin gerçekten yazma kabul ettiği görülür. Sonra doğrulama yapılır.",
    rest: "Her tekrardan önce dinlenme (s)",
    restHelp: "Her tekrardan önce (ilki dahil) küme bu kadar bekletilir; böylece her arıza, aynı süredir sağlıklı olan bir kümeye verilir. Ön testte ilk koşuda dinlenme yoktu ve CNPG farklı davrandı.",
    faultDuration: "Arıza süresi (s)",
    faultDurationHelp: "Ağ ayrımı ya da node dondurma bu süre sonunda kendiliğinden kaldırılır.",
    replication: "Replikasyon",
    replicationHelp: "Senkron: commit en az 1 standby onaylamadan tamamlanmaz (CNPG: dataDurability required; Percona/Patroni: quorum + synchronous_mode_strict). Deney bitince eski ayar geri yüklenir.",
    clientTimeout: "İstemci zaman aşımı (s, isteğe bağlı)",
    clientTimeoutHelp: "Boş = yazıcı sürücü ne kadar beklerse bekler (zaman aşımı olmayan uygulama). Sayı = yazıcı bir yazmayı bu kadar saniye sonra bırakıp yeni bağlantıyla dener.",
    replicationKeep: "Kümenin ayarı (şu an asenkron)",
    replicationAsync: "Asenkron",
    replicationSync1: "Senkron (1 standby)",
    smartShutdown: "Kapanışta açık bağlantıları bekleme süresi — smartShutdownTimeout (s, isteğe bağlı)",
    smartShutdownHelp: "CNPG bir PostgreSQL sunucusunu kapatırken önce \"smart shutdown\" yapar: yeni bağlantı almaz ama açık bağlantıların işini bitirmesini bu kadar saniye bekler; süre dolunca açık bağlantıları keserek kapatır (fast shutdown). Varsayılan 180 s. Neden önemli: ağdan kopan eski primary bu bekleme boyunca açık bağlantılardan yazma kabul etmeye devam edebilir; yeni primary varsa bu yazmalar kaybolur (ön testte ~4200). 0 = beklemeden kapanır. Boş = kümenin şu anki ayarı. Deney bitince eski değer geri yüklenir.",
    start: "Deneyi başlat",
    starting: "Başlatılıyor…",
    busy: "Şu anda çalışan bir deney var.",
    campaignRunning: "Kampanya çalışıyor; bitene kadar buradan deney başlatılamaz. İlerleme: Genel resim sayfası.",
    goToActive: "Çalışan deneye git",
    notActive: "Bu hedef şu an etkin değil. Aynı anda tek PostgreSQL kümesi çalışır (bellek); etkinleştirince diğeri durdurulur ve verisi korunur (~1 dk).",
    activate: "Bu hedefi etkinleştir",
    switching: "Hedef değiştiriliyor…",
    upgradeNoSettings: "Bu işlemde küme her koşudan önce kurulum dosyasıyla sıfırdan kurulduğu için bu ayar kullanılmaz.",
    detection: "Hata fark etme süresi (s)",
    detectionHelp: "Veritabanı bu kadar süre kesintisiz yazma kabul etmezse alarm çalar (gözcü saniyede bir dener). Daha önce kendiliğinden dönerse alarm çalmaz.",
    reaction: "Müdahaleye başlama süresi (s)",
    reactionHelp: "Alarmdan sonra nöbetçinin işe başlamasına kadar geçen süre. Başlamadan önce bir kez daha yazmayı dener; çalışıyorsa dokunmaz.",
    teamProfiles: "Hazır değerler",
    teamFast: "Hızlı ekip (30 + 30 s)",
    teamSlow: "Yavaş ekip (60 + 240 s)",
    plannedNoHuman: "Bu işlemi insan zaten kendisi başlatıyor: fark etme ve müdahale süresi uygulanmaz, betik T0'da başlar.",
    datasetMb: "Yüklenecek veri (MB)",
    datasetMbHelp: "Sıfırlamada yüklenen rastgele veri. Yedeğin ve geri yüklemenin büyüklüğünü belirler.",
    pitrAfter: "Hedeften sonra yazma (s)",
    pitrAfterHelp: "PITR hedef anından sonra yazıcının yazmaya devam ettiği süre. Bu yazmalar geri yüklemede gelmemeli.",
    notForPercona: "Percona bunu zaten varsayılan olarak yapar",
    cnpgOnly: "Bu, CNPG'ye özgü bir ayar (Cluster nesnesindeki smartShutdownTimeout). Percona'da PostgreSQL'i Patroni kapatır; bu panel Patroni'nin kapanış davranışını değiştirmiyor, o yüzden alan kapalı.",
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
    resetNow: "Şu an",
    operationValues: "Ek ölçümler (ısınma, kopyalar, yedek, geri yükleme, PITR, nöbetçi)",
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
    noGrafanaData: "Bu deney için kayıtlı bir zaman aralığı yok. Grafana verisi gösterilemiyor; sonuçlar aşağıdaki tablodadır.",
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

// ---------------------------------------------------------------- guide page
export type Progress = "done" | "partial" | "todo" | "next";

export const PROGRESS: Record<Progress, { label: string; icon: string; color: string }> = {
  done: { label: "Tamam", icon: "✓", color: "var(--good)" },
  partial: { label: "Kısmen", icon: "◐", color: "var(--warning)" },
  next: { label: "Sıradaki", icon: "→", color: "var(--accent)" },
  todo: { label: "Yapılmadı", icon: "○", color: "var(--ink-2)" },
};

export const GUIDE = {
  title: "Rehber ve durum",
  intro:
    "Sistem üst üste binen katmanlardan oluşur; her katman altındakine muhtaçtır. Docker binanın zemini, Kind binanın kendisi, PostgreSQL içerideki mutfak, operatör (ya da elle yönetimde nöbetçi) müdür, API deneyi yöneten hakem, arayüz hakemin kumandası, Grafana duvardaki ekrandır.",
  liveTitle: "Şu an ne çalışıyor?",
  liveHelp: "Her 5 saniyede bir API üzerinden kontrol edilir. API kapalıysa bu kutu da güncellenemez.",
  apiDown: "API'ye ulaşılamadı. deploy\\start.ps1 ile API ve arayüzü başlat.",
  apiOutdated: "API çalışıyor ama eski kodla (bu kontrolü tanımıyor). API penceresinde Ctrl+C yapıp yeniden başlat.",
  components: {
    api: { label: "API (FastAPI, :8000)", layer: 4 },
    kind: { label: "Kind kümesi (4 node)", layer: 1 },
    operator: { label: "Yöneten (etkin hedefin operatörü)", layer: 2 },
    postgres: { label: "PostgreSQL kümesi (1 primary + 2 standby)", layer: 2 },
    prometheus: { label: "Prometheus (:19090)", layer: 3 },
    prometheus_api_scrape: { label: "Prometheus → API metrikleri", layer: 3 },
    grafana: { label: "Grafana (:13000)", layer: 3 },
    chaos_mesh: { label: "Chaos Mesh (arıza aracı)", layer: 3 },
  } as Record<string, { label: string; layer: number }>,
  layers: [
    { n: 5, name: "Arayüz (Next.js)", role: "Gördüğün ekran", by: "start.ps1" },
    { n: 4, name: "API (FastAPI) + deney motoru", role: "Düğmeye basınca ölçümü yapar", by: "start.ps1" },
    { n: 3, name: "Prometheus + Grafana, Chaos Mesh", role: "Canlı grafikler ve arıza aracı (kümenin içinde)", by: "setup.ps1" },
    { n: 2, name: "PostgreSQL (3 sunucu) + yöneten", role: "Ölçtüğümüz şey", by: "setup.ps1" },
    { n: 1, name: "Kind kümesi (4 node)", role: "Bilgisayardaki küçük Kubernetes", by: "setup.ps1" },
    { n: 0, name: "Docker Desktop", role: "Hepsinin zemini", by: "Sen açarsın" },
  ],
  scripts: [
    {
      name: "deploy\\setup.ps1",
      when: "İlk kurulumda ya da küme silindiyse. Her gün çalıştırılmaz; tekrar çalıştırmak zarar vermez (var olanı atlar).",
      steps: [
        ["kind ile pgrel kümesi: 1 yönetici + 3 işçi node", "Her PostgreSQL sunucusu ayrı makinede olsun; biri çökünce diğerleri ayakta kalsın."],
        ["CNPG ve Percona operatörleri", "Failover'ı yapan 'müdürler'. Elle yönetimde bu işi runbook betiği yapar."],
        ["PostgreSQL kümesi: 1 primary + 2 standby", "Ölçtüğümüz şeyin kendisi. Bilgisayardan 127.0.0.1:15432 ile ulaşılır."],
        ["Prometheus + Grafana", "Canlı grafikler için."],
        ["cert-manager, RustFS ve Barman Cloud Plugin (deploy\\backup\\setup-backup.ps1)", "Yedeklerin ve WAL arşivinin durduğu depo ve sertifikaları."],
        ["Chaos Mesh v2.8.9 (Helm ile; deploy\\chaos-mesh\\values.yaml)", "Pod öldürme ve ağ ayrımı gibi arızaları verir. Kind containerd kullandığı için containerd ayarıyla kurulur; bellek için tek kontrolcü, dashboard kapalı."],
        ["Kümenin hazır olmasını bekler", "Hazır olmadan deney başlarsa sonuç anlamsız olur."],
        ["Python ortamı (.venv) ve paketleri", "Ölçüm motoru ve API bunlarla çalışır."],
        ["Arayüz paketleri (npm install)", "Next.js'in çalışması için."],
      ],
    },
    {
      name: "deploy\\start.ps1",
      when: "Paneli kullanmak istediğin her sefer. İki yeni pencere açar; kapatmak için pencerelerde Ctrl+C. Küme çalışmaya devam eder.",
      steps: [
        ["API: uvicorn pgrel.api.main:app --host 0.0.0.0 --port 8000", "Deneyi çalıştırır: yazıcı, arıza, ölçüm, results/ dosyaları ve canlı olay akışı. 0.0.0.0 dinler, çünkü kümedeki Prometheus metrikleri host.docker.internal:8000'den çeker."],
        ["Arayüz: npx next dev --hostname 127.0.0.1 --port 3000", "Düğmeler, canlı grafik, sonuç ve yorum ekranı: http://127.0.0.1:3000"],
      ],
    },
    {
      name: "deploy\\teardown.ps1",
      when: "Belleği tamamen boşaltmak ya da sıfırdan kurmak için.",
      steps: [["Kümeyi PostgreSQL verisiyle birlikte siler", "results/ klasörüne dokunmaz. Tekrar kurmak için setup.ps1."]],
    },
    {
      name: "deploy\\rebuild-replica.ps1",
      when: "Rehberde PostgreSQL 'Kapalı' görünüyor ve bir CNPG standby'ı sürekli yeniden başlıyorsa (ör. 'requested timeline N is not a child of this server's history'). Yalnız CNPG.",
      steps: [
        ["powershell -File deploy\\rebuild-replica.ps1", "Sunucuları ve primary'yi listeler; hiçbir şey silmez."],
        ["powershell -File deploy\\rebuild-replica.ps1 -Instance pg-exp-3", "Onay ister; o standby'ın diskini (PVC) ve pod'unu siler. Operatör onu primary'den sıfırdan kopyalar; betik 3/3 hazır olana kadar bekler. Primary'ye dokunmaz (reddeder)."],
      ],
    },
    {
      name: "python -m pgrel.cli (backend klasöründen)",
      when: "Panelsiz deney: arayüz kapalıyken ya da bellek azken.",
      steps: [["..\\.venv\\Scripts\\python -m pgrel.cli --fault primary-pod-kill --repetitions 3 --group deneme", "Aynı deney motorunu çalıştırır, sonuçları results/deneme/ altına yazar."]],
    },
    {
      name: "python -m pgrel.campaign campaign-02 (backend klasöründen)",
      when: "Asıl kampanya: bütün senaryolar × 10 koşu. Yarıda kesilirse aynı komut kaldığı koşudan devam eder.",
      steps: [
        ["--dry-run", "Hiçbir şey başlatmaz; kalan senaryoları ve tahmini süreyi yazar."],
        ["Kampanya çalışırken", "Panelden deney başlatılamaz ve hedef değiştirilemez; ilerleme Genel resim sayfasında görünür."],
        ["docs/campaign-02.md", "Her senaryodan sonra yenilenen rapor."],
      ],
    },
  ],
  impact: {
    title: "Hangisi kapalıysa ne olur?",
    rows: [
      ["Docker Desktop", "Hiçbir şey çalışmaz.", "no"],
      ["Kind kümesi / PostgreSQL", "Panelde 'Kümeye ulaşılamadı' yazar, düğme pasif olur.", "no"],
      ["API", "Arayüz veri alamaz, deney başlatamaz.", "cli"],
      ["Arayüz", "Ekran yok.", "cli"],
      ["Prometheus / Grafana", "Gömülü grafikler boş kalır.", "yes"],
      ["Chaos Mesh", "Chaos Mesh arızaları başlatılamaz; kubectl ile pod silme çalışır.", "yes"],
    ] as [string, string, "yes" | "no" | "cli"][],
    note: "Kritik zincir: Docker → Kind → yöneten → PostgreSQL → deney motoru. Grafana bu zincirde değil, yalnızca seyir ekranı. Tezdeki sayılar her zaman motorun yazdığı dosyalardan gelir.",
  },
  daily: {
    title: "Günlük kullanım",
    steps: [
      "Docker Desktop'ı aç ve tamamen açılmasını bekle.",
      "Kümeyi kontrol et: kubectl get nodes → 4 node 'Ready' olmalı. Değilse: deploy\\teardown.ps1, sonra deploy\\setup.ps1.",
      "powershell -File deploy\\start.ps1 → tarayıcıda http://127.0.0.1:3000",
      "Rehberde PostgreSQL 'Kapalı' ise: kubectl -n cnpg-exp get pods → sürekli yeniden başlayan bir standby varsa deploy\\rebuild-replica.ps1.",
      "İşin bitince iki pencereyi kapat (bellek). Uzun süre çalışmayacaksan deploy\\teardown.ps1.",
    ],
  },
  roadmapTitle: "Geliştirme aşamaları",
  roadmapHelp: "Her örnek bir öncekinin üstüne eklenir. Ayrıntı: docs/IMPLEMENTATION-PLAN.md",
  roadmap: [
    { n: "1", title: "CNPG + primary pod öldürme", detail: "Kind, CNPG, yazıcı, doğrulayıcı, deney motoru. 3 sert + 3 nazik koşu; lease ve smart shutdown bulguları.", status: "done" },
    { n: "Panel", title: "Deney paneli", detail: "Next.js + FastAPI + Prometheus/Grafana; canlı takip, sonuç, otomatik yorum, not. Adlar İngilizce.", status: "done" },
    { n: "4", title: "Chaos Mesh ile arıza + node arızası", detail: "Panelden pod öldürme ve ağ ayrımı (Chaos Mesh), node dondurma (Docker). Üç hedefte de çalışıyor.", status: "done" },
    { n: "2", title: "Percona Operator for PostgreSQL", detail: "v3.1.1 (Patroni). Failover, senkron replikasyon, yükseltme, yedek, felaket ve PITR.", status: "done" },
    { n: "3", title: "Elle yönetim", detail: "StatefulSet + gözcü + runbook. Fark etme ve müdahale süreleri panelden ayarlanıyor; bütün işlemler çalışıyor.", status: "done" },
    { n: "5", title: "Yedekleme ve geri yükleme", detail: "RustFS deposu; yük altında yedek, felaket (zorla silme ve ani çökme), PITR. Üç hedefte de denendi.", status: "done" },
    { n: "6", title: "Küçük sürüm yükseltme (rolling update)", detail: "18.6 → 18.7; yerinde ve önce geçişle. Üç hedefte de denendi.", status: "done" },
    { n: "7", title: "Toplu koşu ve istatistik", detail: "Kampanya aracı, kaldığı yerden devam, üç hedefli rapor, istatistik. campaign-01 ön test sayıldı (docs/campaign-01.md).", status: "done" },
    { n: "8", title: "Asıl kampanya (campaign-02)", detail: "40 senaryo × 10 koşu (2026-12-20 → 2026-12-21) → tezin bulgular tabloları. Veri denetimi: docs/campaign-02-audit.md.", status: "done" },
    { n: "9", title: "Karşılaştırma sayfası", detail: "Her senaryo için üç hedefin sonuçları yan yana, grafiklerle (Karşılaştırma sayfası).", status: "done" },
  ] as { n: string; title: string; detail: string; status: Progress }[],
  formsTitle: "Formlarla karşılaştırma (YÖK ve SABİS, 2026-12-07)",
  formsHelp: "Formlar tezin tamamını 'yapılacak' olarak anlatır; çelişen bir şey yok. Tablo, hangi kısmın şimdiden yapıldığını gösterir.",
  forms: [
    { item: "Tez dili Türkçe; CNPG; Kind; 1 primary + 2 standby", status: "done", note: "Birebir aynı" },
    { item: "Python istemci, her yazma benzersiz kimlikle; kaybolan onaylı işlem = RPO; arızadan ilk başarılı yazmaya = RTO", status: "done", note: "Bu tanımlarla ölçülüyor" },
    { item: "Grafana tabanlı panel", status: "done", note: "Grafana panelleri sayfaya gömülü" },
    { item: "Hata alan istek sayısı", status: "done", note: "Ölçülüyor" },
    { item: "İç mimari analizi, akış diyagramları", status: "partial", note: "Genel mimari şeması ve lease / lider kaydı bulguları var; ayrıntılı akış diyagramları yok" },
    { item: "Gecikme değerleri", status: "done", note: "Her yazmanın süresi kaydediliyor; yedek senaryosunda p50, p99 ve en uzun" },
    { item: "Arızalar Chaos Mesh ile: pod öldürme, düğüm kapatma, ağ ayrımı", status: "done", note: "Pod öldürme ve ağ ayrımı Chaos Mesh ile; düğüm arızası Docker ile (Chaos Mesh'in Kubernetes modunda yok). Ön testte (campaign-01) 10'ar koşu" },
    { item: "Percona Operator for PostgreSQL", status: "done", note: "Bütün senaryolar campaign-02'de 10'ar koşu" },
    { item: "Operatörsüz elle yönetimle kıyas", status: "done", note: "Bütün senaryolar campaign-02'de 10'ar koşu" },
    { item: "Yedekleme ve geri yükleme; küçük sürüm yükseltme", status: "done", note: "Üç hedefte de campaign-02'de 10'ar koşu" },
    { item: "Kullanıcı panelinden Chaos Mesh ile saldırı (hocanın isteği)", status: "done", note: "Panelde Chaos Mesh arızaları seçilebiliyor" },
    { item: "Her senaryo en az 10 tekrar", status: "done", note: "campaign-02: 40 senaryo × 10 koşu" },
    { item: "Ortalama, medyan, standart sapma, güven aralığı", status: "done", note: "Ortalama ± sd, %95 güven aralığı (Student t), medyan, en az–en çok" },
  ] as { item: string; status: Progress; note: string }[],
};

export const COMPARE = {
  title: "Karşılaştırma",
  intro: "Bir kampanyanın her senaryo grubunda yaklaşımlar yan yana: aynı arıza, aynı ölçüm, aynı sayıda koşu. Tablo ortalamayı, %95 güven aralığını, ortancayı ve en az–en çok değerleri verir; nokta grafiği her koşuyu ayrı gösterir; yazma grafiği seçilen koşuyu aynı zaman ekseninde üst üste koyar.",
  campaign: "Kampanya",
  group: "Senaryo grubu",
  pretest: "ön test: yalnız CNPG ve Percona, T2'de kopya denetimi yok",
  what: "Ne yapılıyor?",
  why: "Neden?",
  table: "Ölçütler",
  tableHelp: "Hücre: ortalama ± standart sapma, altında [%95 güven aralığı] · ortanca · en az–en çok. Fareyi ölçüt adının üstüne getirince anlamı görünür.",
  dots: "Koşu koşu",
  dotsHelp: "Her nokta bir koşu, dikey çizgi ortanca. Fareyi noktanın üstüne getirince koşu numarası ve değeri görünür; tıklayınca o koşunun yazma grafiği açılır.",
  metric: "Ölçüt",
  noValue: "değer yok",
  writes: "Yazma grafiği, üst üste",
  writesHelp: "Seçilen koşuda her yaklaşımın saniyedeki başarılı yazma sayısı. Çizginin sıfıra indiği yer, uygulamanın yazamadığı süredir. T0 = arıza ya da işlem anı.",
  run: "Koşu",
  perSecond: "başarılı yazma / s",
  loading: "Yükleniyor…",
  openExperiment: "deney sayfası",
  logScale: "log ölçek",
  linScale: "doğrusal ölçek",
  aim: "Amacı:",
  look: "Neye bakmalı?",
  tableAim: "Hangi yaklaşımın ortalamada daha iyi olduğunu ve farkın gerçek mi yoksa koşudan koşuya oynama mı olduğunu görmek.",
  tableLook: [
    "İki yaklaşımın güven aralıkları örtüşmüyorsa aradaki fark tesadüf değildir.",
    "Ortalama ile ortanca birbirinden çok uzaksa birkaç uç koşu ortalamayı çekiyordur; o zaman ortancaya güven.",
    "\"değer yok\" o ölçütün bu senaryoda hiç oluşmadığını söyler (örneğin birincil sunucu hiç değişmedi).",
  ],
  dotsAim: "Ortalamanın sakladığını göstermek: sonuç her koşuda aynı mı, yoksa sistem bazen farklı davranıyor mu?",
  dotsLook: [
    "Noktalar sıkı bir küme oluşturuyorsa davranış tutarlıdır.",
    "İki ayrı küme varsa sistem iki farklı yoldan toparlanıyordur (örneğin Percona pod öldürmede yaklaşık 3 s ve 5 s).",
    "Tek başına uzakta kalan bir noktayı tıkla; aşağıdaki yazma grafiğinde o koşuda ne olduğunu görürsün.",
  ],
  writesAim: "Sayıların arkasındaki olayı görmek: kesinti ne zaman başladı, ne kadar sürdü, uygulama nasıl toparlandı.",
  writesLook: [
    "Çizginin sıfırda kaldığı bölümün genişliği, uygulamanın yazamadığı süredir.",
    "Çizgi T0'dan sonra hiç düşmüyorsa kullanıcı kesinti görmemiştir.",
    "Toparlandıktan sonra çizgi eski seviyesinin altında kalıyorsa sistem henüz tam güçte değildir.",
  ],
};

// Smaller texts of pages and components.
export const TEXT = {
  loading: "Yükleniyor…",
  sources: "Kaynaklar",
  checked: "kontrol",
  home: {
    title: "Deney kontrol paneli",
    overviewLink: "Genel resim ve kavramlar →",
    methodLink: "Amaç, yöntem ve ölçülen değerler →",
  },
  method: {
    faultTypes: "Arıza türleri",
    chaosGrace: "Chaos Mesh'in pod-kill işleminde de bekleme süresi (gracePeriod) varsayılan olarak 0'dır;",
    metricsHeading: "Ölçülen değerler ve neden ölçtüğümüz",
  },
  guide: {
    layers: "Katmanlar",
    scriptsTitle: "Başlatma komutları: hangisi neyi başlatır, neden?",
    whatStarts: "Ne başlatır / kurar",
    whyMatters: "Neden önemli",
    down: "Kapalı olan",
    effect: "Ne olur",
    canMeasure: "Ölçüm yapılabilir mi?",
    impact: { yes: "✓ Evet, etkilenmez", cli: "✓ Komut satırıyla", no: "✕ Hayır" },
    example: "Örnek",
    content: "İçerik",
    status: "Durum",
    formItem: "Formda yazan",
    note: "Not",
  },
  components: {
    up: "✓ Çalışıyor",
    down: "✕ Kapalı",
    layer: "Katman",
    answering: "Cevap veriyor",
    othersUnknown: "Diğer katmanlar API üzerinden kontrol edildiği için şu an bilinmiyor.",
    lastCheck: "Son kontrol",
  },
  architecture: {
    cluster: "Kubernetes kümesi",
    writes: "yazar",
    archive: "yedek + WAL arşivi",
    watches: "izler, yeni primary'yi belirler",
    injects: "arıza verir",
    writer: "Yazıcı",
    writerSub: "kesintiyi ölçer",
    engine: "Deney motoru",
    serviceSub: "sabit adres",
    store: "RustFS deposu",
    storeSub: "yedekler",
    manager: "Yöneten: her deneyde biri",
    operator: "operatör",
    manual: "Elle",
    manualSub: "insan + betik",
  },
  catalogue: {
    fault: (s: number) => `arıza ${s} s`,
    sync: "senkron",
    async: "asenkron",
    team: (d: number, r: number | undefined) => `fark etme ${d} s + müdahale ${r} s`,
    warmupRange: (a: number | undefined, b: number) => `önceki yazma ${a}–${b} s, rastgele`,
    warmup: (a: number) => `önceki yazma ${a} s`,
    data: (mb: number) => `${mb} MB veri`,
    client: (s: number) => `istemci ${s} s bekler`,
    defaults: "varsayılan ayarlar",
    summary: (scenarios: number, runs: number) => `${scenarios} senaryo × ${runs} koşu`,
    hours: (h: number) => `~${h} saat`,
    runsDone: "koşu bitti",
    errors: (n: number) => `${n} hata`,
  },
  experiment: {
    notSelected: "Deney seçilmedi.",
    backToList: "Deneyler listesine dön",
    whatTitle: "Bu deney ne yapıyor?",
    writerEvery: (ms: number) => `Yazıcı her ${ms} ms'de bir numaralı tek bir satır yazar.`,
    warmupRandom: (a: number, b: number) => `${a}–${b} s arasında rastgele seçilen`,
    afterWarmup: (w: string) => `${w} ısınmadan sonra arıza verilir (T0).`,
    untilHealthy: (s: number) => `Küme yeniden sağlıklı olana kadar her değişiklik kaydedilir, sonra ${s} s daha yazılır ve onaylanmış her yazmanın tabloda olup olmadığı kontrol edilir.`,
    versions: "Sürümler",
    before: "önce",
    ready: "hazır",
    oldNew: "Eski → yeni primary",
    yes: "evet",
    no: "hayır",
    saveFailed: "kaydedilemedi",
    lastSaved: "son kayıt",
    why: "Neden ölçüyoruz?",
    outage: "kesinti",
    t0: "T0 arıza",
    longestAttempt: "en uzun deneme",
    minutes: "dk",
  },
  setup: {
    caption: "Her şey tek bilgisayarda çalışır: deney motoru bilgisayarda, PostgreSQL ve yönetim bileşenleri Docker içindeki Kind kümesinde. Yönetim bileşenleri kontrol düzleminde, PostgreSQL sunucuları ayrı işçi node'larında durur; böylece bir node arızası operatörü götürmez.",
    host: "Bilgisayar (Docker Desktop)",
    browser: "Tarayıcı",
    browserSub: "panel + gömülü Grafana",
    panel: "Panel",
    engine: "Deney motoru",
    engineSub1: "yazıcı · arıza · gözlemci",
    engineSub2: "doğrulayıcı (Python)",
    cluster: "Kind kümesi (Kubernetes 1.37.0)",
    controlPlane: "kontrol düzlemi node'u",
    operator: "Operatör",
    chaosSub: "arıza aracı",
    storeSub: "yedek deposu",
    workers: "işçi node'ları",
    node: (n: number) => `işçi node ${n}`,
    writes: "yazar",
    manages: "yönetir",
    archive: "yedek + WAL arşivi",
    fault1: "kırmızı ok: arıza verir",
    fault2: "(Chaos Mesh, docker pause)",
  },
  compare: {
    runs: "koşu",
    median: "ortanca",
  },
  // Column and tile labels of the experiment page (components/ExperimentParts.tsx).
  resultColumns: {
    first_error_s: "İlk hata",
    rto_write_s: "RTO (yazma)",
    outage_window_s: "Kesinti penceresi",
    max_commit_gap_s: "En uzun commit boşluğu",
    longest_attempt_s: "En uzun tek deneme",
    target_selected_s: "Aday seçildi",
    primary_switched_s: "Primary değişti",
    healthy_reported_s: "Sağlıklı göründü",
    full_recovery_s: "Tam toparlanma",
    confirmed_writes: "Onaylı",
    failed_writes: "Hatalı",
    rpo_lost_count: "RPO kayıp",
    split_brain_writes: "Çift primary yazması",
    ambiguous_writes: "Belirsiz",
  } as Record<string, string>,
  operationColumns: {
    warmup_s: "Arızadan önce yazma",
    replica_stuck: "Geride kalan kopya",
    detection_s: "Fark etme süresi (ayar)",
    reaction_s: "Müdahaleye başlama (ayar)",
    outage_detected_s: "Alarm anı (T0'dan)",
    runbook_action: "Nöbetçi ne yaptı",
    runbook_script_s: "Betik süresi (promote'a kadar)",
    backup_duration_s: "Yedek süresi",
    backup_size_bytes: "Yedek boyutu",
    backup_instance: "Yedeği alan sunucu",
    latency_before_p99_ms: "Gecikme p99 (önce)",
    latency_during_p99_ms: "Gecikme p99 (yedek sırasında)",
    latency_during_max_ms: "En uzun gecikme (yedek sırasında)",
    lost_before_crash_s: "Kaybın kapsadığı süre",
    delete_duration_s: "Silme süresi",
    restore_duration_s: "Geri yükleme süresi",
    probe_table_restored: "Ölçüm tablosu geri geldi",
    pitr_target_time: "PITR hedefi",
    pitr_missing_before_target: "Hedeften önce olup gelmeyen",
    pitr_present_after_target: "Hedeften sonra olup gelen",
  } as Record<string, string>,
  medianTiles: {
    rto_write_s: "RTO (yazma)",
    max_commit_gap_s: "En uzun commit boşluğu",
    full_recovery_s: "Tam toparlanma (T2)",
    rpo_lost_count: "RPO kayıp yazma",
  } as Record<string, string>,
  runbookActions: {
    "no-alarm": "alarm çalmadı",
    "recovered-before-action": "müdahale gerekmedi",
    failover: "failover",
  } as Record<string, string>,
  grafanaPanels: {
    1: "Yazıcı: başarılı / hatalı yazma",
    3: "PostgreSQL rolü",
    4: "Replikasyon gecikmesi",
    5: "Deney aşaması",
  } as Record<number, string>,
};
