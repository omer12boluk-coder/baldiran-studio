# Kayıt 1 görsel kaynakları (açıklamaya girecek)

Deprem klipleri Wikimedia Commons'tan; üst etiketler ve logolar kırpıldı. Dosyalar `klip/` (git'e girmez), künye `klip/kaynak.tsv`.

| Klip | Commons dosyası | Lisans |
|---|---|---|
| A_uydu | Earthquakes Cause Power Outages in Türkiye (CIRA 2023-02-07 - nolabels).webm | Kamu malı (NOAA/NESDIS, CSU/CIRA) |
| D_genis, E_kepce, F_araba (v3'te kullanılanlar) | İskenderun'da Deprem Nedeniyle Yıkım.webm | Kamu malı (VOA Türkçe) |

- `G_insanlar` KULLANILMAZ: 1-7. saniyede enkaz altında bir ölünün eli görünüyor.
- Açılış: Alexandre Cabanel, Düşmüş Melek (L'Ange déchu), 1847, Musée Fabre. Commons: Alexandre_Cabanel_-_Fallen_Angel.jpg, kamu malı.
- Müzik: Erik Satie, Gnossienne 1 (Commons: Satie_-_Gnossienne_1.ogg), kamu malı. Yedek: Gymnopédie 1.
- Ortam sesi: Gaziantep VOA klibinin (kamu malı) sesi; görüntüsü dikey olduğu için v3'te kullanılmıyor.
- Kapaktaki iblis minyatürü: kaynağı henüz doğrulanmadı (README), videoda yok.
- Türkiye sınırı: johan/world.geo.json (Natural Earth türevi, kamu malı).
- Efektler kodla üretildi (`ses.py`); gerçek ortam sesi B, C ve E kliplerinden.

## Ses efektleri (Epidemic Sound, Higgsfield üzerinden, 19 Aralık 2026 — video başına yeniden indirilir, `sfx/` repoya konmaz)
- whoosh: Swooshes, Whoosh, Softs · hit: Swooshes, Whoosh, Soft Hit, Short · clock: Clocks, Tick, Old Alarm Clock Ticking
- quake: Natural Disaster, Earthquake, Tremor, Rumble · crack: Ice, Break, Ice Crack Medium · marker: Marker Pen, Scribble On Cardboard Sheet, Short
- pencil: Pencil, Draw, Rub On Paper 02 · riser: Designed, Riser, Transition, Reverse, Eerie, Fast, Short · heart: Human, Heartbeat, Cinematic, 58 BPM
- paper: Document, Thick, Many Pages, Slide On Table 02 · type: Typewriter, Old, Hermes, Typing 03 · hall: Ambience, Room Tone, Empty Hall, Deep 02

## Koyu tarz denemesi (18 Aralık 2026) — gerçek uydu görselleri
- "Dark Nights in Antakya" (4 ve 8 Şubat 2023 gece ışıkları), NASA Earth Observatory / NASA SVS 31224, Black Marble — kamu malı. Wikimedia Commons: File:Dark Nights in Antakya (SVS31224).tiff → `gorsel/antakya_gece.jpg`
- Türkiye gece ışıkları, NASA Black Marble (VIIRS, 2016), NASA GIBS üzerinden — kamu malı → `gorsel/bm_turkiye.jpg`, `gorsel/bm_zoom.jpg`

## Kayıt 2 · Sadizm görselleri (gorsel/k2/, hepsi Wikimedia Commons, kamu malı)
- vlad_ambras.jpg — "Vlad Tepes 002.jpg", Ambras Şatosu portresi, 16. yüzyıl (Kunsthistorisches Museum, Viyana)
- vlad_bamberg1491.jpg — "Vlad Tepes - Blatt 1.jpg", Bamberg baskısı broşür kapağı, 1491
- vlad_rosenwald.jpg — "Dracole Wajda c 1500 - Rosenwald Collection" (National Gallery of Art)
- vlad_1499_sayfa.jpg / vlad_1499_gravur.jpg — Markus Ayrer, Nürnberg 1499 Dracole broşürü ("Blatt 3", "Impaled.gif"); küçük kaynak, 3 kat büyütüldü
- fatih_bellini.jpg — Gentile Bellini, Fatih Sultan Mehmet portresi, 1480 (National Gallery, Londra)
- kurt.jpg — "Canis lupus lupus portrait 01.jpg"
- aman_elciler.jpg — Theodor Aman, "Kazıklı Voyvoda ve Türk elçileri" (19. yüzyıl)
- Deney: Buckels, Jones & Paulhus (2013), "Behavioral confirmation of everyday sadism", Psychological Science 24(11).
- kazik_ormani_papa1617.jpg — Georg Hufnagel'e göre gravür, Pápa kalesi, 1617 ("Karóbahúzás.jpg", kamu malı). 1462 sahnesinde TEMSİLÎ olarak kullanıldı (Vlad'ın değil, 1600 Pápa infazlarının resmi); ekranda "temsilî" diye yazıyor.
- bocek_levha.jpg — "The Coleoptera of the British islands (Plate A)", Biodiversity Heritage Library, kamu malı (deney sahnesi zemini)

## Kayıt 3 · Empati görselleri (gorsel/k3/, hepsi Wikimedia Commons, kamu malı)
- avukat.jpg — Honoré Daumier, "Üç Avukat" (Three Lawyers), Phillips Collection
- tulp.jpg — Rembrandt, "Dr. Nicolaes Tulp'un Anatomi Dersi", 1632, Mauritshuis
- staal.jpg — Rembrandt, "Kumaşçılar Loncası Yöneticileri" (De Staalmeesters), 1662, Rijksmuseum
- degas.jpg — Edgar Degas, "New Orleans'ta Pamuk Tüccarları", 1873
- cocuk.jpg — Pieter Bruegel, "Çocuk Oyunları", 1560, Kunsthistorisches Museum
- olum.jpg — Pieter Bruegel, "Ölümün Zaferi", yaklaşık 1562, Prado
- issus.jpg — Albrecht Altdorfer, "İssos Savaşı", 1529, Alte Pinakothek
- El feneri benzetmesi: Paul Bloom, "Against Empathy: The Case for Rational Compassion" (2016).
- Psikopati yaygınlığı (yaklaşık yüzde bir): genel nüfus tahminleri, ör. Coid ve ark. (2009), British Journal of Psychiatry.

## Kayıt 4 · İyilik adına görselleri (gorsel/k4/, Wikimedia Commons; künye ayrıntısı gorsel/k4/meta.json)
- robespierre.jpg — "Robespierre.jpg", anonim portre, yaklaşık 1790 (CC0)
- giyotin_emigre.jpg — "Execution à la guillotine de 9 émigrés, place de Grève", anonim gravür, 1792, Musée Carnavalet G.28621 (CC0)
- girondins.jpg — "La fournée des Girondins", Girondenlerin idamı, 31 Ekim 1793, anonim gravür (kamu malı)
- louis16.jpg — Swebach-Desfontaines, "Supplice de Louis XVI, place de la Révolution", 21 Ocak 1793, Musée Carnavalet G.28718 (CC0; arka plan dokusu)
- robespierre_idam.jpg — Giacomo Aliprandi (gravür), Giacomo Beys (çizim), "Robespierre'in idamı", yaklaşık 1799 (kamu malı)
- Death Note defteri ekranda kodla çizildi (dizinin görüntüsü değil).
- **TELİF**: Death Note, 1. bölüm (2006), Light'ın "Shin sekai no kami to naru" repliği. Klip: `klip/I_light.mp4` (7,6 sn, Ryuk'un sırıtışıyla kararır; Japonca ses, Türkçe altyazı). Ayrıntı: telif-listesi.md.
- Robespierre'in sözü: "Siyasi ahlakın ilkeleri üzerine" konuşması, Ulusal Konvansiyon, 5 Şubat 1794 (17 Pluviôse II).
- Terör döneminde resmi idam sayısı: yaklaşık 16.600-17.000 (Donald Greer, "The Incidence of the Terror during the French Revolution", 1935).
- Robespierre'in idamı: 28 Temmuz 1794 (10 Thermidor II).
- Giyotin sesi: Epidemic Sound ("Weapons, Misc, Guillotine, Impact, Blade Fall, Thud"), Higgsfield üzerinden → `sfx/giyotin.mp3`.

## Kayıt 5 · Sebepsiz zulüm görselleri (gorsel/k5/, Wikimedia Commons; künye ayrıntısı gorsel/k5/meta.json)
- caligula_getty.jpg — Caligula portre başı, J. Paul Getty Müzesi 72.AA.155 (CC0)
- suetonius1540.jpg — Suetonius, "On İki Sezar'ın Hayatı", Robert Estienne baskısı, 1540 (kamu malı)
- caligula_forum.png — Lodovico Pogliaghi, "Caligula forumda Castor ve Pollux heykelleri arasında tapınılırken", yaklaşık 1885 (kamu malı)
- caligula_bust.jpg — indirildi, kullanılmadı (CC BY-SA 3.0)
- Sözler: Suetonius, "Caligula" 30. bölüm: "Öyle vur ki öldüğünü hissetsin" ("ita feri ut se mori sentiat") ve "Keşke Roma halkının tek bir boynu olsaydı". Suetonius'un aktarımıdır; abartı olabileceği videoda söyleniyor.
- Caligula'nın saltanatı: Milattan sonra 37-41.
- **TELİF**: Far Cry 3 (Ubisoft, 2012), Vaas'ın "deliliğin tanımı" sahnesi. Klip: `klip/J_vaas.mp4` (19,6 sn, oyunun sesi, Türkçe altyazı). Ayrıntı: telif-listesi.md.

## Kayıt 6 · İblis, Augustinus, Nietzsche görselleri (gorsel/k6/, Wikimedia Commons, hepsi kamu malı; künye gorsel/k6/meta.json)
- iblis2.jpg — "Bütün melekler Âdem'e secde ediyor, İblis hariç", İran minyatürü, British Library, Or. 11837, yaprak 9v
- iblis3.jpg — "Âdem ve melekler, İblis izliyor", Topkapı Sarayı Müzesi Kütüphanesi, Bağdat 282, yaprak 16
- iblis1.jpg — Paris BnF, Supplément Persan 1559, yaprak 10v (indirildi, kullanılmadı)
- augustinus.jpg — Sandro Botticelli, "Aziz Augustinus çalışma odasında", yaklaşık 1480, Ognissanti, Floransa
- brookes.jpg — "Brookes köle gemisinin yük planı", 1788 (kölelik karşıtı afiş)
- fetih2.jpg — John Vanderlyn, "Kolomb'un karaya çıkışı", 1847, ABD Kongre Binası
- nietzsche.jpg — Friedrich Nietzsche, Gustav Adolf Schultze fotoğrafı, 1882
- fetih.jpg — indirildi, kullanılmadı
- İblis'in sözü: Kur'an, Araf Suresi 12. ayet ("Ben ondan hayırlıyım; beni ateşten yarattın, onu çamurdan yarattın"). Benzeri Sad Suresi 76.
- Augustinus: kötülük iyiliğin yokluğudur (privatio boni), İtiraflar 3. kitap 7. bölüm; Enchiridion 11.
- Nietzsche: "Ahlakın Soykütüğü Üzerine" (1887), birinci inceleme ("iyi ve kötü", "iyi ve aşağı"; köle ahlakı). Videoda "tartışılır" deniyor.

## Kayıt 7 · Eichmann, Arendt (gorsel/k7/, Wikimedia Commons; künye gorsel/k7/meta.json)
- eichmann_kabin.jpg — Eichmann davası salonu, cam kabin, Kudüs, 15 Aralık 1961, Israel Government Press Office (USHMM 65289, kamu malı)
- eichmann_dava.jpg — Adolf Eichmann duruşmada, 1961, Israel Government Press Office (kamu malı)
- tren.jpg — Auschwitz-Birkenau rampasında seçim, 1944, "Auschwitz Albümü" 1a (kamu malı)
- arendt_kudus.jpg — Hannah Arendt, Eichmann davasında, Kudüs, 1961 (kamu malı)
- arsiv.jpg — Eichmann davası arşiv kutuları, fotoğraf: Talmoryair, CC BY-SA 4.0 (videoda künye yazılı)
- eichmann_1942.jpg — Adolf Eichmann, SS üniformasıyla, 1940'lar (kamu malı)
- eichmann_not.jpg — indirildi, kullanılmadı (küçük)
- Dava: Kudüs Bölge Mahkemesi, Nisan–Aralık 1961; Eichmann 1962'de idam edildi. Eichmann 1906–1962, Arendt 1906–1975.
- Hannah Arendt, "Kudüs'te Eichmann: Kötülüğün Sıradanlığı Üzerine Bir Rapor" (1963).
- Eleştiri: Bettina Stangneth, "Kudüs'ten Önce Eichmann" (2011; Sassen kayıtları). Videoda "bazı tarihçilere göre" ve "rol yapmış olabilir" diye söyleniyor.

## Kayıt 8 · Milgram ve kapanış (gorsel/k8/, Wikimedia Commons; künye gorsel/k8/meta.json)
- yale.jpg — Yale Üniversitesi eski kampüs, fotoğraf: Politologista, CC BY-SA 4.0 (videoda künye yazılı)
- milgram1974.jpg — Stanley Milgram, 22 Mart 1974 (kamu malı)
- milgram1954.jpg — Stanley Milgram, 1954 (indirildi, kullanılmadı)
- ilan.png — deneyin gazete ilanı, New Haven, 18 Haziran 1961 (kamu malı)
- sema.png — deney şeması (E deneyci, T gönüllü, L oyuncu), Fred the Oyster, CC BY-SA 4.0 (videoda künye yazılı)
- Şok jeneratörü paneli kodla çizildi (30 anahtar, 15-450 volt, Milgram'ın panel etiketleri Türkçeleştirildi).
- Cabanel, Düşmüş Melek (1847), Vlad (Ambras), Caligula (Getty), Joker karesi (Kara Şövalye) önceki bölümlerden.
- **TELİF**: Milgram'ın "Obedience" filmi (1962) ve onu kullanan belgesel (Sundance filigranlı). Klip: `klip/K_milgram.mp4` (4 sn), kaynak YouTube eTX42lVDwA4 ("Milgram Obedience Study"), 64,3-68,3 sn civarı; ham kesit `klip/K_milgram_ham.webm`.
- Milgram, "Behavioral Study of Obedience" (1963): 40 gönüllüden 26'sı 450 volta kadar gitti.
- Milgram, "Obedience to Authority" (1974): deneyci odadan çıkıp telefonla talimat verince itaat yaklaşık beşte bire düştü (deney 7); devam etmeyi reddeden iki kişi yanına oturtulunca 40 kişiden 4'ü sonuna kadar gitti (deney 17). Videoda oranlar kesirle gösteriliyor.
