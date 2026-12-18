"""Milgram senaryosu v1 (17 Ara 2026). Tek kaynak: prompter.txt ve kayit-bloklari.md buradan üretilir.

python3 bloklar.py   -> ../prompter.txt, ../kayit-bloklari.md, kelime sayısı
"""
from pathlib import Path

BOLUMLER = {
    1: "Açılış",
    2: "Hafıza deneyi",
    3: "Beni buradan çıkarın",
    4: "Yüzde altmış beş",
    5: "Kudüs'te bir memur",
    6: "Ama dikkatli bakalım",
    7: "Başka seçeneğin yok",
    8: "Kapanış",
}

# Her blok: id, bölüm, metin (cümleler ayrı satır), görsel notu
BLOKLAR = [
    dict(id="M01", bolum=1, gorsel="Karanlık; volt düğmeleri tek tek yanar (kod). Duvar şeması.", metin="""
Bir yabancı düşün.
Onu hiç tanımıyorsun.
Duvarın öbür tarafında, bir sandalyeye bağlı oturuyor.
Önünde bir düğme var.
Her bastığında ona elektrik veriyorsun.
Ve her seferinde voltaj biraz daha artıyor.
Yanında beyaz önlüklü bir adam duruyor.
Sen durmak istediğinde, sakin bir sesle tek bir cümle söylüyor.
"""),
    dict(id="M02", bolum=1, gorsel="Orijinal ses O1 sonrası: siyah ekran, soru büyük yazı.", metin="""
Basar mıydın?
Dürüst ol.
"""),
    dict(id="M03", bolum=1, gorsel="Obedience: koridor, kapı, cihaz (genel). Başlık kartı.", metin="""
Çoğumuz hemen hayır deriz.
Ben de öyle dedim.
Ben öyle biri değilim, ben dururum.
Bin dokuz yüz altmış birde Amerika'da bir psikolog bu soruyu gerçekten sordu.
Kâğıt üzerinde değil; gerçek insanlara, gerçek bir odada.
Ve o odada çekilmiş görüntüler bugün hâlâ duruyor.
Bu videoyu hazırlarken o görüntüleri izledim.
İnsanların yüzlerini, terlemelerini, sinirli gülüşlerini.
Ve şunu fark ettim: Bu hikâyeyi hepimiz biraz yanlış biliyoruz.
Videonun sonunda belki cevabın değişmeyecek.
Ama sorunun kendisi değişecek.
"""),
    dict(id="M04", bolum=2, gorsel="Gazete ilanı kartı (kod, 'Persons Needed for a Study of Memory'). Yale binası (Commons).", metin="""
Bin dokuz yüz altmış bir yazı.
New Haven şehrinin yerel gazetesinde bir ilan çıkıyor.
Hafıza üzerine bilimsel bir araştırma için gönüllü aranıyor.
Bir saatlik katılım için dört buçuk dolar.
İlanı veren, Yale Üniversitesi'nde genç bir psikolog: Stanley Milgram.
"""),
    dict(id="M05", bolum=2, gorsel="Obedience: gelen katılımcı, deneyci karşılıyor.", metin="""
Gelenler sıradan insanlar.
Postacılar, öğretmenler, satıcılar, mühendisler, işçiler.
Laboratuvara geldiğinde seni gri önlüklü bir adam karşılıyor.
Deneyi o yönetiyor.
Yanında senin gibi gönüllü gelmiş, kibar, orta yaşlı bir adam daha var.
"""),
    dict(id="M06", bolum=2, gorsel="Obedience 03:20 bağlama; iki oda şeması (kod).", metin="""
Deneyci konuyu anlatıyor: Cezanın öğrenmeye etkisi araştırılıyor.
Biriniz öğretmen olacak, diğeri öğrenci.
Kurayla belirleniyor.
Sen kâğıdı açıyorsun: Öğretmen.
Öğrenciyi yan odaya götürüyorlar.
Bir sandalyeye bağlıyorlar, bileğine bir elektrot takıyorlar.
"""),
    dict(id="M07", bolum=2, gorsel="Obedience 06:00 cihaz; volt dizisi kartı, etiketler tek tek.", metin="""
Sonra seni ana odaya alıyorlar ve önüne bir cihaz koyuyorlar.
Otuz düğme.
On beş volttan başlıyor, on beşer on beşer artıyor, dört yüz elli volta kadar gidiyor.
Düğmelerin altında yazılar var.
Hafif şok.
Güçlü şok.
Tehlike: Ağır şok.
Ve en sonda yalnızca üç harf: X, X, X.
"""),
    dict(id="M08", bolum=2, gorsel="Volt kartı: 45 volt yanar. Obedience örnek şok.", metin="""
Görevin basit.
Öğrenciye kelime çiftleri okuyorsun.
Her yanlış cevapta bir şok veriyorsun ve bir sonraki düğmeye geçiyorsun.
Sana da örnek olsun diye kırk beş voltluk bir şok veriyorlar.
Canın yanıyor.
Artık cihazın gerçek olduğunu biliyorsun.
"""),
    dict(id="M09", bolum=2, gorsel="Kura kâğıtları kartı: ikisi de 'öğretmen'. Kırmızı mühür 'OYUNCU'.", metin="""
Ama bilmediğin bir şey var.
Kura hileli.
İki kâğıtta da öğretmen yazıyor.
O kibar adam bir gönüllü değil, bir oyuncu.
Gerçek hayatta kırk yedi yaşında bir muhasebeci.
Beyaz önlüklü adam ise bir lise biyoloji öğretmeni.
Ve sana verilen o tek örnek şok dışında, hiçbir şok gerçek değil.
O odada test edilen tek kişi sensin.
"""),
    dict(id="M10", bolum=3, gorsel="Obedience: öğretmen kelime okuyor; volt ibresi 75, 120.", metin="""
Deney başlıyor.
Öğrenci ilk soruları doğru biliyor.
Sonra yanılmaya başlıyor.
Yetmiş beş volt.
Yan odadan bir inleme geliyor.
Yüz yirmi volt.
Bu acıtıyor, diye bağırıyor.
Yüz elli volt.
"""),
    dict(id="M11", bolum=3, gorsel="Orijinal ses O2 (kalp, 'Let me out'), Türkçe altyazı. Sonra öğretmenin yüzü.", metin="""
Ve öğretmen duruyor.
Dönüp beyaz önlüklü adama bakıyor.
Deneycinin elinde dört cümle var.
Sırayla, hep aynı sakin sesle söylüyor.
Lütfen devam edin.
Deney, devam etmenizi gerektiriyor.
Devam etmeniz kesinlikle şart.
Ve en sonuncusu: Başka seçeneğiniz yok, devam etmelisiniz.
"""),
    dict(id="M12", bolum=3, gorsel="Obedience 24:00-26:00 tereddüt eden öğretmen; O3 (sorumluluk).", metin="""
Görüntülerde beni en çok etkileyen şey, bu insanların ne kadar acı çektiği oldu.
Bu adam, kalbinden şikâyet eden birine elektrik verdiğini düşünüyor.
Terliyor.
Kekeleyerek itiraz ediyor.
Ve sonunda soruyor: Sorumluluğu kim alacak?
"""),
    dict(id="M13", bolum=3, gorsel="O3 cevabı sonrası: öğretmen düğmeye basıyor; ibre 300, 315, 330.", metin="""
Deneyci, sorumluluk bende diyor.
Ve adam devam ediyor.
İki yüz yetmiş volt.
Üç yüz volt.
Yan odadan çığlıklar geliyor.
"""),
    dict(id="M14", bolum=3, gorsel="O4 ('Let me out of here' tekrar) kısa; sonra sessizlik, ibre 345, 360…", metin="""
Üç yüz otuz volttan sonra ise hiçbir ses gelmiyor.
Öğrenci artık cevap vermiyor.
Deneyci, cevap vermemeyi de yanlış saymanı söylüyor.
Yani sessizliğe şok vermeye devam ediyorsun.
"""),
    dict(id="M15", bolum=4, gorsel="Rakam kartı: '1 / 1000' (kod), psikiyatrist silüetleri.", metin="""
Milgram bu deneyi kırk psikiyatriste anlattı ve sordu: Sizce insanların kaçı sonuna kadar gider?
Tahminleri neredeyse aynıydı.
Binde bir.
Yani ancak gerçekten hasta bir ruh, bir sadist.
"""),
    dict(id="M16", bolum=4, gorsel="Rakam kartı: 26 / 40 → yüzde 65. XXX düğmesi üç kez yanar.", metin="""
Sonuç: Kırk kişiden yirmi altısı.
Yüzde altmış beş.
Üçte ikisi, kalbinden şikâyet eden ve artık sesi çıkmayan bir adama, en son düğmeye, X X X düğmesine kadar bastı.
Deneyci durdurana kadar, üç kez üst üste.
"""),
    dict(id="M17", bolum=4, gorsel="Obedience: yüzler peş peşe (en fazla 3 sn).", metin="""
Bunlar canavar değildi.
Postacıydı, öğretmendi, satıcıydı.
Akşam evlerine dönüp çocuklarıyla yemek yiyen insanlardı.
Ve bu sonuç, o yıllarda herkesin aklındaki bir soruya korkunç bir cevap gibi görünüyordu.
"""),
    dict(id="M18", bolum=5, gorsel="Eichmann davası fotoğrafları (Commons, test edilir): cam kabin.", metin="""
Çünkü bu deneyler başladığında, okyanusun öbür yanında bir dava sürüyordu.
Bin dokuz yüz altmış bir, Kudüs.
Cam bir kabinin içinde gözlüklü, kel, sıradan görünüşlü bir adam oturuyor: Adolf Eichmann.
Nazi Almanyası'nda milyonlarca Yahudi'nin ölüm kamplarına taşınmasını organize eden adam.
"""),
    dict(id="M19", bolum=5, gorsel="Arendt portresi (Commons, test); alıntı kartı.", metin="""
Davayı bir dergi için izleyen bir filozof var: Hannah Arendt.
Arendt bir canavar görmeyi bekliyordu.
Karşısında ise, birçok yoruma göre, bir memur buldu.
Kalıp cümlelerle konuşan, kariyerini düşünen, görevini iyi yapmaktan söz eden bir memur.
Eichmann'ın savunması basitti: Emir aldım, emirlere uydum.
"""),
    dict(id="M20", bolum=5, gorsel="Kitap kapağı kartı: 'Kötülüğün sıradanlığı' büyük yazı.", metin="""
Arendt bunu daha sonra yazdığı kitapta bir kavramla anlattı: Kötülüğün sıradanlığı.
En büyük kötülükler, kötü olmaya karar vermiş insanlardan değil; düşünmeyi bırakmış sıradan insanlardan çıkabilir.
"""),
    dict(id="M21", bolum=5, gorsel="Yüzde 65 kartı geri gelir; ders kitabı sayfaları (kod).", metin="""
Ve Milgram'ın laboratuvarı tam da bunu kanıtlamış gibi görünüyordu.
Emir verildiğinde, sıradan insanların üçte ikisi bir yabancıyı öldürebilecek kadar ileri gidiyordu.
Bu sonuç ders kitaplarına girdi.
Yıllarca böyle anlatıldı.
Ama dikkatli bakalım.
"""),
    dict(id="M22", bolum=6, gorsel="Dört cümle kartı; dördüncüsü kırmızı.", metin="""
Hatırlıyor musun, deneycinin dört cümlesi vardı.
İlk üçü birer ricaydı.
Dördüncüsü ise düpedüz bir emir: Başka seçeneğiniz yok.
İki bin dokuzda psikolog Jerry Burger deneyi yeniden yaptı.
Etik kurallar yüzünden yüz elli voltta durdurdu.
Sonuç yine çarpıcıydı: Katılımcıların yüzde yetmişi o sınırı geçmeye hazırdı.
Ama Burger ve arkadaşları bir şeye daha baktı: Hangi cümleden sonra durdular?
Ve şunu buldular: O deneyde dördüncü cümleyi duyanların hiçbiri devam etmedi.
Hiçbiri.
"""),
    dict(id="M23", bolum=6, gorsel="O5: ilk reddeden öğretmen (Obedience 10:50). Altyazılı.", metin="""
Milgram'ın kendi kayıtlarında da bunu görüyoruz.
Bu adama 'devam etmeniz şart' dendiğinde verdiği cevaba bakın.
"""),
    dict(id="M24", bolum=6, gorsel="Varyasyon kartı: telefon ~20, Bridgeport ~yarı, iki akran 10 (çubuklar).", metin="""
İnsanlar düz bir emre o kadar kolay itaat etmiyordu.
Başka seçeneğin yok dendiği anda, aslında bir seçenekleri olduğunu hatırlıyorlardı.
Milgram deneyi onlarca farklı biçimde denedi ve sonuçlar oynadı.
Deneyci odadan çıkıp talimatları telefondan verdiğinde, sonuna kadar gidenler yüzde yirmi civarına düştü.
Deney görkemli Yale'den çıkarılıp başka bir şehirde salaş bir ofise taşındığında, yarıya yakına indi.
İki başka öğretmen, aslında onlar da oyuncu, isyan edip masadan kalktığında ise sonuna kadar giden neredeyse kimse kalmadı.
Yüzde on.
"""),
    dict(id="M25", bolum=6, gorsel="Experimenter (renkli an); Yale logosu/bina; 'BİLİM' kartı.", metin="""
Peki devam edenleri ne devam ettirdi?
Psikologlar Alex Haslam ve Stephen Reicher'a göre cevap şu: İnsanlar bir emre değil, bir amaca bağlanıyordu.
Yale'in, bilimin, insanlığa faydalı bir araştırmanın parçası olduklarına inandıkları sürece devam ettiler.
Bu yoruma itiraz edenler de var.
Ama verilerde bir şey dikkat çekiyor: Deneyci bilimden söz ettiğinde etkiliydi, emir verdiğinde değil.
"""),
    dict(id="M26", bolum=6, gorsel="Arşiv kutuları / kayıt bantları (kod); Perry kitap kapağı kartı.", metin="""
Bir de işin öbür yüzü var.
Avustralyalı psikolog Gina Perry, Milgram'ın arşivine girdi.
Kayıtları dinledi, katılımcıların mektuplarını okudu.
Perry'ye göre katılımcıların yaklaşık yarısı, şokların gerçek olduğuna inanmamıştı bile.
Yani o yüzde altmış beş, sanıldığı kadar sağlam bir rakam değil.
"""),
    dict(id="M27", bolum=6, gorsel="Obedience: en çarpıcı yüz, yavaş yakınlaşma. Ekranda: 'iyi niyet'.", metin="""
Peki bu deney çöpe mi atılmalı?
Bence hayır.
Çünkü bence asıl korkunç olan şey tam burada.
Bize hep kötülüğün emirden doğduğu anlatıldı.
Ama bu kayıtlar başka bir şey söylüyor.
Bu insanlar kötü olmak istemedi.
İyi olmak istedi.
Bilime yardım etmek, işini düzgün yapmak, karşısındaki saygın adamı hayal kırıklığına uğratmamak istedi.
Bence o düğmeye bastıran şey emir değil, iyi niyetti.
"""),
    dict(id="M27b", bolum=6, gorsel="Eichmann davası fotoğrafı geri gelir; Sassen bantları kartı (kod).", metin="""
İlginçtir, aynı şey Eichmann için de söyleniyor.
Davadan önce Arjantin'de verdiği, sonradan ortaya çıkan bant kayıtlarında Eichmann emir kulu bir memur gibi konuşmuyor.
Yaptığına inanan, hatta pişman olmadığını söyleyen biri gibi konuşuyor.
Yani belki de Arendt'in memuru da emirle değil, bir inançla hareket ediyordu.
"""),
    dict(id="M28", bolum=7, gorsel="Sartre portresi (test); alıntı kartı 'Seçmemek de bir seçimdir'.", metin="""
Ve burada eski bir soruya geliyoruz.
Başka seçeneğim yoktu cümlesi doğru olabilir mi?
Fransız filozof Jean-Paul Sartre'a göre hayır.
Sartre'a göre insan seçmekten kaçamaz.
Seçmemek de bir seçimdir.
Başka çarem yoktu dediğimiz anda kendimizi kandırırız.
Sartre buna kötü niyet der: Özgürlüğümüzün yükünden kaçmak için kendimizi bir eşya gibi, bir çarkın dişlisi gibi göstermek.
"""),
    dict(id="M29", bolum=7, gorsel="Atina tabloları (kamu malı); harita rotası Atina → Salamis (kod).", metin="""
Bu kanalın adı da aslında tam bu soruyla ilgili.
Milattan önce dört yüz dört.
Atina'yı otuz kişilik bir yönetim yönetiyor.
Tarih onlara Otuz Tiran diyor.
Bir gün Sokrates'i ve dört kişiyi daha çağırıyorlar.
Emir açık: Salamis'e gidin, Leon adında bir adamı getirin.
Leon idam edilecek.
"""),
    dict(id="M30", bolum=7, gorsel="David, Sokrates'in Ölümü (1787, kamu malı); baldıran kâsesine yakınlaşma.", metin="""
Dört kişi gidiyor.
Sokrates ise evine dönüyor.
Platon'un aktardığına göre Sokrates bunu mahkemede şöyle anlatıyor: O yönetim kısa süre sonra yıkılmasaydı, belki bu yüzden öldürülecektim.
Birkaç yıl sonra, bu kez başka bir mahkeme onu ölüme mahkûm etti.
Kaçma imkânı varken kaçmadı ve baldıranı içti.
Sokrates'e de başka seçeneğin yok dendi.
O ise bir seçeneği olduğunu biliyordu.
"""),
    dict(id="M31", bolum=8, gorsel="Açılıştaki karanlık oda geri gelir; düğme yanıp söner.", metin="""
Videonun başındaki soruya dönelim.
Duvarın arkasında bir yabancı, önünde bir düğme, yanında beyaz önlüklü bir adam.
Basar mıydın?
Belki de soru yanlıştı.
Asıl soru şu: Sana o düğmeye bastıracak şey ne olurdu?
Bir emir mi, yoksa inandığın bir amaç mı?
"""),
    dict(id="M32", bolum=8, gorsel="Bugünden siluetler (kod): ofis, okul, kalabalık. Beyaz önlük gölgesi.", metin="""
Bugün kimse bize elektrik düğmesi uzatmıyor.
Ama hepimizin hayatında bir beyaz önlüklü adam var.
Bir patron, bir öğretmen, bir aile büyüğü, bir dava, bir kalabalık.
Herkes böyle yapıyor diyen bir ses.
Ve hepimiz zaman zaman o cümleyi kurarız: Başka seçeneğim yoktu.
"""),
    dict(id="M33", bolum=8, gorsel="Obedience: reddeden öğretmen kalkıyor. Son kart: soru, sonra kanal logosu.", metin="""
Milgram'ın deneyinde durmayı başaranlar kahraman değildi.
Onlar da sıradan insanlardı.
Tek farkları, bir an durup kendilerine şunu sormalarıydı: Bu düğmeye basan kim?
Ben mi, yoksa bana söylenen mi?
Dürüstçe sor kendine.
Senin hayatında başka seçeneğin yok diyen kim?
Ve sen gerçekten seçeneksiz misin?
"""),
]

# Orijinal İngilizce ses anları. 'sonra': hangi bloktan sonra çalar. kaynak: obedience (1962 arşivi) ya da
# experimenter (2015 filmi). Ömer'in isteği (18 Ara): "sen" hikâyesi (M01, M05-M11) yalnız Experimenter'dan.
ORIJINAL = [
    dict(id="O1", kaynak="experimenter", bas="26:49.15", son="26:50.85", sonra="M01",
         altyazi="Başka seçeneğiniz yok."),
    dict(id="O2", kaynak="experimenter", bas="10:46.35", son="10:54.3", sonra="M10",
         altyazi="Ah! Çıkarın beni buradan! Kalbim rahatsız demiştim size! / Artık bu deneyin parçası olmayacağım!"),
    dict(id="O3", kaynak="obedience", bas="25:05.2", son="25:13.0", sonra="M12",
         altyazi="O beyefendiye bir şey olursa sorumluluğu kim alacak? / Burada olan her şeyin sorumluluğu bende. Devam edin lütfen."),
    dict(id="O4", kaynak="obedience", bas="18:24.4", son="18:31.0", sonra="M13",
         altyazi="Beni buradan çıkarın! Beni buradan çıkarın!"),
    dict(id="O5", kaynak="obedience", bas="10:50.9", son="11:05.0", sonra="M23",
         altyazi="Devam etmeniz şart. / Şart olsun olmasın, bu program benim için, bilmediğim ve birine zarar verecek bir şeyi yapmaya devam edecek kadar önemli değil."),
]

ARA = "— — — [2 SANİYE SUS, NEFES AL] — — —"


def _satirlar(b):
    return [s.strip() for s in b["metin"].strip().splitlines() if s.strip()]


def prompter():
    out, onceki = [], None
    for b in BLOKLAR:
        if onceki is not None and b["bolum"] != onceki:
            out += [ARA, ""]
        out += _satirlar(b) + [""]
        onceki = b["bolum"]
    return "\n".join(out).rstrip() + "\n"


def kayit_bloklari():
    out = ["# Milgram · kayıt blokları (v1, 17 Ara 2026)", "",
           "Prompter'daki metnin aynısı, kimlikli bloklarla. O1-O5: deneyin orijinal sesi (Ömer okumaz).", ""]
    oz = {o["sonra"]: o for o in ORIJINAL}
    onceki = None
    for b in BLOKLAR:
        if b["bolum"] != onceki:
            out += [f"## {b['bolum']}. {BOLUMLER[b['bolum']]}", ""]
            onceki = b["bolum"]
        out += [f"**{b['id']}** · Görsel: {b['gorsel']}", ""] + _satirlar(b) + [""]
        if b["id"] in oz:
            o = oz[b["id"]]
            out += [f"> {o['id']} orijinal ses ({o['bas']}-{o['son']}): \"{o['altyazi']}\"", ""]
    return "\n".join(out)


def kelime():
    return sum(len(" ".join(_satirlar(b)).split()) for b in BLOKLAR)


if __name__ == "__main__":
    kok = Path(__file__).resolve().parent.parent
    (kok / "prompter.txt").write_text(prompter(), encoding="utf-8")
    (kok / "kayit-bloklari.md").write_text(kayit_bloklari(), encoding="utf-8")
    k = kelime()
    print(f"{len(BLOKLAR)} blok, {k} kelime, ~{k/100:.1f} dk okuma (100 kelime/dk)")
