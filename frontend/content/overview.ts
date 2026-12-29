// Texts of the overview page ("Genel resim"); the English version is OVERVIEW in en.ts. Scenario texts come from the API
// (backend/pgrel/scenarios.py), so the page, the campaign and the report say the same thing.

export const OVERVIEW = {
  title: "Genel resim",
  question: "PostgreSQL'i Kubernetes'te operatöre bırakmak, elle yönetmeye göre ne kadar güvenilir?",
  intro:
    "Üç yönetim şekline aynı arızaları ve aynı bakım işlerini uyguluyoruz. Her seferinde iki şeye bakıyoruz: uygulama ne kadar süre yazamadı, 'kaydedildi' denen veri kayboldu mu?",

  architecture: {
    heading: "Sistemin parçaları",
    caption:
      "Üç hedefte de düzen aynı: bir primary, iki standby, bir sabit adres, bir yedek deposu. Değişen tek şey, bunları kimin yönettiği.",
    parts: [
      { name: "Yazıcı", text: "Bilgisayarda çalışan küçük program. Saniyede yaklaşık 20 numaralı satır yazar; hangisinin onaylandığını not eder." },
      { name: "Service", text: "Değişmeyen adres. Primary değişse de uygulama aynı adrese bağlanır." },
      { name: "Primary ve standby", text: "Yazmaları yalnız primary kabul eder. Standby'lar onun WAL'ını alıp aynı değişiklikleri uygular." },
      { name: "Yöneten", text: "Primary'yi izler, bozulunca yerine geçecek standby'ı belirler: CNPG, Percona ya da insan." },
      { name: "RustFS deposu", text: "Yedeklerin ve WAL arşivinin durduğu yer. Küme tamamen silinse de burası kalır." },
      { name: "Deney motoru", text: "Arızayı verir, olanları zamanıyla kaydeder, sonunda kayıp var mı diye tabloyu kontrol eder. Ağ ayrımını Chaos Mesh'e yaptırır." },
    ],
  },

  managers: {
    heading: "Kim, nasıl yönetiyor?",
    rows: [
      ["Ne?", "Kubernetes operatörü", "Kubernetes operatörü", "Operatör yok; StatefulSet ve betikler"],
      ["Arızayı fark eden", "Merkezdeki operatör", "Her sunucudaki Patroni", "Gözcü ve alarm"],
      ["Yeni primary'yi seçen", "Operatör", "Patroni'ler, kendi aralarında", "Nöbetçi insan, betikle"],
      ["Aynı anda iki primary olmasın diye", "Primary kirası (Lease)", "Süreli lider kaydı (ttl 30 s)", "Service önce yeni sunucuya çevrilir"],
      ["WAL arşivleme aralığı", "300 s (varsayılan)", "60 s (varsayılan)", "60 s (bizim seçimimiz)"],
      ["Benzetme", "Merkezden yöneten müdür", "Kendi şefini seçen ekip", "Telefonla uyandırılan nöbetçi"],
    ],
    note:
      "Operatör, Kubernetes'e eklenen uzman bir programdır. Kubernetes bina yöneticisiyse operatör, 7/24 nöbet tutan veritabanı uzmanıdır. Elle yönetimde de Kubernetes çöken pod'u kendisi geri getirir; insan ancak bu yetmediğinde gerekir.",
  },

  steps: {
    heading: "Bir deney nasıl ilerler?",
    items: [
      ["Hazırlık", "Kümenin sağlıklı olduğuna ve bütün kopyaların primary'yi izlediğine bakılır. İşlemlerde küme sıfırdan kurulur."],
      ["Isınma", "Yazıcı bir süre normal yazar."],
      ["T0", "Arıza verilir ya da işlem başlatılır. Bütün süreler bu andan ölçülür."],
      ["Toparlanma", "Yönetim şekli işini yapar. Yazmanın döndüğü an (T1) ve kümenin tamamen hazır olduğu an (T2) kaydedilir."],
      ["Doğrulama", "Onaylanan her numara tabloda aranır. Bulunmayan numara, kaybolan veridir."],
    ],
  },

  freeze: {
    heading: "Örnek: makine donunca zaman nereye gidiyor?",
    help: "10 dakikalık node dondurma, 2026-12-19, her biri 1 koşu. Ön sonuçtur; teze kampanyanın sayıları girecek.",
    decide: "fark etme ve karar",
    act: "geçiş",
    rows: [
      { label: "Percona", decide: 24.6, total: 26.2 },
      { label: "Elle, hızlı ekip", decide: 60.3, total: 63.5 },
      { label: "CNPG", decide: 49.9, total: 71.7 },
      { label: "Elle, yavaş ekip", decide: 301.4, total: 304.3 },
    ],
    note:
      "Donan makine hata vermez, yalnız susar. Bu yüzden sürenin çoğu geçişe değil, 'gerçekten bozuldu' kararına gider. Elle yönetimdeki bekleme süreleri (30 + 30 s ve 60 + 240 s) bizim varsayımımızdır.",
  },

  catalogue: {
    heading: "Kampanyadaki senaryolar",
    help: "Tezin sayıları buradan geliyor. Her satır aynı arızayı ya da işlemi bütün hedeflerde tekrarlar.",
    what: "Ne yapılıyor?",
    why: "Neden?",
    total: "Tahmini toplam",
    running: "Kampanya şu an çalışıyor",
    notStarted: "Kampanya henüz başlamadı.",
    failed: "Senaryolar okunamadı. API eski kodla çalışıyor ya da kapalı olabilir.",
    status: { waiting: "bekliyor", running: "çalışıyor", done: "tamam", failed: "hata" } as Record<string, string>,
  },

  concepts: {
    heading: "Kavram kitaplığı",
    groups: [
      {
        title: "Kubernetes",
        items: [
          ["Kubernetes", "Birçok bilgisayarı tek havuz gibi yöneten sistem. Ne istediğini yazarsın, o durumu sürekli buna uydurur."],
          ["Node", "Kümedeki bir bilgisayar. Bizde Docker içinde taklit edilir (Kind)."],
          ["Pod", "Çalışan program kutusu. Her PostgreSQL sunucusu bir pod'dur."],
          ["StatefulSet", "Pod'lara sabit ad ve sabit disk veren düzen. Elle yönetimde bunu kullanıyoruz."],
          ["Operatör", "Kubernetes'e belli bir uygulamayı yönetmeyi öğreten ek program."],
          ["Chaos Mesh", "Bilerek arıza çıkaran araç: yangın tatbikatı gibi. Yalnız arızayı verir; ölçümü biz yaparız."],
        ],
      },
      {
        title: "PostgreSQL",
        items: [
          ["Primary / standby", "Yazmaları kabul eden asıl sunucu / onu izleyen kopya."],
          ["WAL", "Her değişikliğin önce yazıldığı günlük. Kopyalar ve yedekler bununla güncel kalır."],
          ["Asenkron replikasyon", "Primary, kopyayı beklemeden 'kaydedildi' der. Hızlıdır; failover'da son yazmalar kaybolabilir."],
          ["Senkron replikasyon", "Primary, en az bir kopya 'bende' demeden 'kaydedildi' demez. Kopyalara ulaşılamazsa yazma bekler."],
          ["Zaman çizgisi", "Her failover yeni bir geçmiş başlatır. Eski geçmişte kalan bir sunucu yeni primary'yi izleyemez."],
          ["Checkpoint", "Bellekteki değişikliklerin diske yazılması. Yedek bununla başlar ve sürenin çoğu bunu beklemekle geçer."],
        ],
      },
      {
        title: "Arıza ve kurtarma",
        items: [
          ["Failover", "Primary bozulunca bir standby'ın yerine geçmesi."],
          ["Switchover", "Aynı geçişin planlı yapılanı; bakım ve sürüm yükseltmede kullanılır."],
          ["Split-brain", "Aynı anda iki primary'nin yazma kabul etmesi. Sonunda birinin yazdıkları silinir."],
          ["RTO", "Ne kadar süre yazamadık?"],
          ["RPO", "Onaylanmış ne kadar veri kayboldu?"],
          ["PITR", "Yedeği kurup WAL'ı seçilen ana kadar uygulayarak geçmişe dönmek."],
        ],
      },
    ],
  },

  confusions: {
    heading: "Sık karıştırılanlar",
    items: [
      ["En hızlı failover en iyisi midir?", "Hayır. Çok sabırsız bir sistem, kendiliğinden geçecek bir takılmada da failover yapar: boşuna kesinti ve veri kaybı riski. Arızayı erken fark etmek ile yanlış alarm arasında denge kurulur."],
      ["Veri WAL'a yazıldıysa güvende midir?", "Tek sunucuda evet. Failover'da ancak o WAL yeni primary olacak sunucuya da ulaştıysa. Ağ ayrımında eski primary'nin yazdıkları bu yüzden kaybolur."],
      ["Kopya varken yedeğe gerek var mı?", "Evet. Yanlış bir DELETE saniyeler içinde bütün kopyalara gider. Kopya sunucu arızasına, yedek ve WAL arşivi ise insan hatasına ve toplu felakete karşı korur."],
      ["3/3 hazır görünen küme sağlam mıdır?", "Her zaman değil. CNPG'de node dondurmadan sonra bir kopyanın yeni primary'yi izlemediğini gördük (7 ve 19 Aralık 2026). Bu yüzden artık her koşuda bütün kopyaları ayrıca denetliyoruz."],
      ["CNPG'nin çökmede daha çok kaybetmesi kötü olduğu anlamına mı gelir?", "Doğrudan değil; kaybı arşivleme aralığı belirler. CNPG'yi varsayılan 300 s ile, elle yönetimi bizim seçtiğimiz 60 s ile ölçüyoruz. Bu bir ayar farkıdır."],
    ],
  },
};
