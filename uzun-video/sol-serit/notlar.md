# Sol şerit · notlar (16 Aralık 2026)

Konu: Merdivende solda duran adam, sol şeritte 90'la giden sürücü ve Sokrates'in "kimse bilerek yanlış yapmaz" fikri.
Kural ezberlemek başka, kuralın nedenini bilmek başka. Hayalet sıkışıklık bunun en somut örneği.

## Durum
- Ömer'in v4 kaydı (7:19) geldi. Bazı kelime sonları kesik, nefesler duyuluyor. Ömer "seslendirmesiz video hazırla, baştan seslendireyim" dedi.
- Video önce sessiz (yalnız müzik ve altyazı) hazırlandı. Çekimler v4 kaydının zamanlamasına göre dizildi. Altyazılar ekranda kaldı ki Ömer isterse okurken takip edebilsin.
- Yeni kayıt gelince: kelime zamanları çıkarılır, `voice_map.json` yeniden kurulur, video aynı plana göre o sesin sürelerine göre yeniden zamanlanır. Çekimlerin çapaları kelimelere bağlı.

## Yapı (bölümler)
- Açılış: merdiven hikâyesi (animasyon), cümle kartı, Daumier, sol şeritte 90 (animasyon), Sokrates'in fikri, Chardin.
- I · Sol şerit: kural (animasyon: yol, çıkış, sola geç, ortaya dön), yol | merdiven yan yana.
- II · Sokrates: Atina Okulu, Sokrates büstü, Caillebotte, ezberlemek | nedenini bilmek.
- III · Merdiven: animasyon (solda duran, yan yana, açık sol: kalabalık eriyor, kapalı sol: kalabalık büyüyor), Daumier, Bruegel.
- IV · Hayalet sıkışıklık: Turner, tek animasyon S22-S25 (sol şeritte 90, kuyruk, sağdan geçiş, fren dalgası, birkaç yüz metre geride duran araç), dikiz aynası, son anda çıkış, akan yol.
- V · Neden: duran yol, Chardin, Daumier | Turner, Atina Okulu, David, merdivenin tepesinde tek başına anlatıcı, soru.

## Dosyalar
- `kayit-bloklari.md` (S01-S33, görsel notlu), `prompter.txt` (Ömer'in okuyacağı).
- `montaj/plan.py` çekim planı, `montaj/anim.py` animasyonlar (cairo), `montaj/miks.py` müzik, `montaj/yap.sh` hepsini çizer.
- `montaj/getir.py` tabloları, `montaj/muzik_getir.py` müzikleri Commons'tan indirir (repoya girmez).
- Animasyon denemesi: `python3 anim_sheet.py out.jpg hayalet:65:4,20,40`.

## Animasyon dili
Kuşbakışı, kanal renkleri. İnsanlar yukarıdan omuz + baş; duranlar gri, yürüyenler altın, solda duran adam kırmızı. Araçlar yukarıdan; 90'la giden kırmızı, sabırsız olan turuncu, anlatıcının aracı altın. Fren lambaları gerçek: araç yavaşladıkça yanar.
Hayalet sıkışıklık basit bir takip modeliyle (her araç öndekine göre hız ayarlar) ve geriye doğru 18 km/sa ilerleyen bir yavaşlama dalgasıyla hesaplanır; dalga anlatıma bağlı olarak büyür.

## Kaynak notları (açıklama için)
- Sol şeridin geçiş için olması: Karayolları Trafik Yönetmeliği (çok şeritli yollarda sol şerit geçiş içindir; sağdan geçiş yasak).
- Hayalet sıkışıklık: Sugiyama ve arkadaşları, 2008, "Traffic jams without bottlenecks" (New Journal of Physics). Halka yolda 22 araçla, önde hiçbir engel yokken sıkışıklık oluştu.
- Merdivende istisna: Londra Holborn istasyonu deneyi (Transport for London, 2015-2016). Çok uzun yürüyen merdivenlerde iki tarafta da durmak daha çok kişi taşıdı, çünkü uzun merdivende yürüyen az.
- Sokrates: Platon'un diyalogları (Protagoras 352c-358d, Menon 77b-78b): kimse bilerek kötüyü seçmez.

## Görseller (kamu malı / CC0, Wikimedia Commons)
img/meta.json'da künyeleri var; ekranda sağ üstte çıkar.
