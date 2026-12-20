# Percona pod öldürme: aynı sunucu lider kalabiliyor (2026-12-20)

5 koşunun 3'ünde öldürülen pod yeniden açılıp lider olarak kaldı. Motor eskiden koşuyu bitirmek için başka bir primary bekliyordu; bu yüzden böyle koşular 5 dakika sürüyor ve tam toparlanma süresi boş kalıyordu (campaign-01'de 10 koşunun 2'si). Artık aynı sunucunun yeni bir pod ile hazır olması da bitiş sayılıyor. Patroni'nin bunu hangi koşulda yaptığı açık soru.
