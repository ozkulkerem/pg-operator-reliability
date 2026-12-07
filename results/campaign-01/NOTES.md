## Bu kampanyanın durumu: ön test

`campaign-01` (2026-12-07, 06:05–10:13) **ön test** olarak kabul edildi (Kerem, 2026-12-07). Tezdeki sonuçlar
bunlardan değil, tüm senaryoların düzeltilmiş protokolle sıfırdan koşulacağı asıl kampanyadan alınacak.
Ön testin amacı aracı, süreleri ve yayılımı görmekti; sayılar yön göstericidir.

### Protokol sapması (düzeltildi)
- Koşular arasında 20 s dinlenme vardı ama **ilk koşudan önce yoktu**. Her senaryonun 1. koşusunda arıza, kümenin
  "sağlıklı" olmasından ~16 s sonra verildi; diğer koşularda ~36 s sonra.
- CNPG'de başka bir CNPG senaryosundan hemen sonra gelen 4 senaryonun hepsinde 1. koşu farklı davrandı:
  - node dondurma (iki senaryo): operatör 60 s'lik dondurma bitene kadar failover başlatmadı, primary değişmedi;
  - tam ağ ayrımı (iki senaryo): operatör failover'ı ~88 s'de başlattı (diğer koşularda ~60–63 s); arıza 90 s'de
    kalkınca yeni primary eski primary'nin smart shutdown'ını bekledi ve ~210 s'de devreye girdi.
- Operatörün neden geç karar verdiği doğrulanmadı (**açık soru**); farkın dinlenme süresiyle ilgisi de henüz yalnız
  zamanlama karşılaştırmasına dayanıyor, ayrı bir deneyle sınanmadı.
- Düzeltme: `run_experiment` artık 1. koşu dahil her koşudan önce dinleniyor.
- Bu yüzden aşağıdaki CNPG node dondurma ve ağ ayrımı tablolarında ortalama/sd bu koşulardan etkilenmiştir
  (örn. node dondurmada "RTO en az 0" ve ağ ayrımında "yeni primary" ortalaması); medyanlar daha temsilidir.

### Ön testte görülen yeni gözlemler (asıl kampanyada yeniden bakılacak)
- **Percona node dondurma (istemci zaman aşımı yok):** 10 koşunun 9'unda 2–3 onaylı yazma kayboldu. Örnek run-01:
  0,3 s'de gönderilen yazma (id 207) 60,4 s'de, node çözülünce onaylandı; ardından 2 yazma daha eski primary'ye gitti.
  Yeni primary 32 s'den beri vardı; bu yazmalar yeni zaman çizgisinde yok. 2 s istemci zaman aşımıyla kayıp 0.
- **Percona pod öldürme:** 10 koşunun 2'sinde (run-09, run-10) primary değişmedi; öldürülen pod yeniden başlayıp
  lider olarak kaldı, yazmalar ~6 s'de döndü. Patroni'nin bunu hangi koşulda yaptığı **açık soru**.
- **CNPG node dondurma:** tam toparlanma (T2) koşudan koşuya uzadı (68 s → 158 s; 2 s zaman aşımlı senaryoda
  358 s'ye kadar). Nedeni **açık soru**.
