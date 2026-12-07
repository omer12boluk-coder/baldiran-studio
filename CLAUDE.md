# Baldıran — kanal stüdyosu (Claude Code devir notu)

Ömer Bölük'ün yüzsüz, Türkçe felsefe/tarih YouTube kanalı **Baldıran** için video üretim projesi.
Bu dosyayı her oturumun başında oku. Bu projede Superpowers kullanılıyor: yeni bir video = önce `brainstorming`, sonra plan, sonra onay.
Superpowers becerileri projenin içinde: `.claude/skills/` (sürüm notu `.claude/skills/SUPERPOWERS.md`). **Oturumun başında `.claude/skills/using-superpowers/SKILL.md` oku**; beceri listesinde görünmüyorsa ilgili `SKILL.md` dosyasını elle aç (yeni video → `brainstorming` → `writing-plans` → onay → `executing-plans`; hata → `systematic-debugging`; bitti demeden önce → `verification-before-completion`).

## Kanal
- Kanal: Baldıran · @baldirantv · id `UCH_5LQsrtOMoiqbdxC0PtYg` (hesap: omer.12boluk@gmail.com)
- Konsept: felsefe ve tarih, sorgulayarak. Ertel / telefon tamiri içerikleri bu kanala GİRMEZ.
- Hedef: para kazanmayı açmak (ilk kapı: 500 abone + 90 günde 3 yükleme + 12 ayda 3.000 saat uzun video VEYA 90 günde 3M Shorts izlenmesi). Para önemli değil, açılması önemli.
- Karargâh sayfası (claude.ai artifact): slug `2e1f8273-2f36-4064-8361-c153be142a50` — videolar tablosu, konu sırası, yapılacaklar.

## ALTIN KURAL: Önce onay
Ömer'in sohbette söylediği fikirler ("ileride…", "deneyelim", "karma olsun") **üretim izni değildir**.
Yeni bir video için kredi harcamadan / render başlatmadan önce **video künyesi** sun ve "yap" bekle:
konu · açı · kanala uyumu · başlık · ilk cümle (kanca) · stil (kod / tablo / karma) · süre · tahmini kredi.
Konsept dışı konularda (savaşlar, Osmanlı vb.) ayrıca "kanala uyar mı?" diye sor.
Bitmiş videoyu önce Ömer'e göster; "planla / yayınla" demeden yayına alma.
Kredi harcayan her işten önce maliyeti söyle (Ömer bunu istedi).

## Instagram (5 Aralık 2026)
- Hesap: **@baldirantv** (eski omerboluk.tech), Üretici hesap, Ertel hesaplarından AYRI Hesaplar Merkezi'nde (5 Ara taşındı). vidIQ'ya bağlı: platformAccountId `29138653849151023`, canPublish true.
- İletişim e-postası hâlâ doseersatis@ (Ertel); Ömer kendi Gmail'ine geçirecek — Meta değişikliği geçici kilitledi, 24-48 saat sonra accountscenter.instagram.com'dan denenecek.
- vidIQ bağlantı adresi iPhone'da Instagram uygulamasına atlıyor ("profil mevcut değil") → adresi Safari adres çubuğuna YAPIŞTIR ya da bilgisayarda aç.
- Reels sırası (her gün 19:30, günde 1): 5 Ara Sokrates (Ömer isteğiyle 12:55'te atıldı: https://www.instagram.com/reel/DgkACDiKhHS/) · 6 Marcus · 7 Diyojen · 8 Farabi · 9 Platon · 10 Theseus (YouTube'a çıktıysa). Hatırlatıcılar claude.ai zamanlanmış görevleri 'Baldıran Reels: …' (yeni sohbete bağlı).
- **Kapak sorunu (5 Ara):** vidIQ Reels aracı kapak resmi seçtirmiyor, Instagram videonun ilk karesini alıyor (Sokrates Reels'i kapaksız/silik göründü). Kural: Reels için YouTube linki yerine kendi mp4'ümüzü ver (`vidiq_video_upload` localFile) ve videonun İLK 1-2 karesi kapak gibi olsun (başlık + görsel, kararmadan başlamasın). Eski videolar için Ömer kapağı uygulamadan elle değiştirir.
- **Ömer'in kalıcı izni:** YouTube'a yayınlanmasına onay verilen her Shorts, YouTube'dan ~1 gün sonra aynı Reels olarak Instagram'a da gider; ayrıca onay sorulmaz (`vidiq_instagram_publish_reel`, videoUrl = YouTube linki). Açıklama Türkçe + 5-8 etiket + kaynak. Onaylanmamış hiçbir şey gitmez.
- Ertel / telefon tamiri içerikleri bu hesapta da yok; eski gönderiler arşivlenir.

## SENARYO KURALLARI (7 Ara, Ömer: "sonrakiler de böyle olsun") — her Shorts ve uzun videoda uy
Sorun: Ömer videoları izleyince ne anlatıldığını anlamıyor (Antoinette: "kim, Rousseau kim için söylemiş, kim söylemiş?"). En iyileri Sokrates ve Diyojen Shorts'larıydı: tek sahne, tek soru, herkesin anladığı dil.
1. **Her kişiyi ilk geçtiği yerde tek cümleyle tanıt** ("Fransa kraliçesi Marie Antoinette", "filozof Rousseau"). İzleyici hiçbir şey bilmiyor varsay.
2. **İzleyicinin aklına gelecek soruyu cevapsız bırakma.** "Kim söyledi? Neden ona yapıştı? Sonra ne oldu?" Videonun sonunda izleyici ortada kalmasın; bilinmiyorsa "bilinmiyor" de.
3. **Hikâyenin anlamını söyle** (bir cümle): neden önemli, bize ne anlatıyor (ör. "nefret edilen kişiye uyan söz ona yamanır").
4. En fazla 2 isim, en fazla 1 tarih. Herkesin bildiği bir şeye bağla.
5. Tek sahne / tek olay etrafında anlat; ansiklopedi gibi bilgi sıralama.
6. Konuşma dili: kısa cümle, bilinmeyen terimi aç.
7. Soru/merak ikilemden doğsun ("herkes şöyle biliyor ama…").
8. **Yazdıktan sonra "konuyu hiç bilmeyen biri" testi:** metni o gözle oku, "kim? ne? neden?" diye sor; cevapsız kalan varsa düzelt. Sonra Ömer okur, onaylar.

## Diğer kurallar (deneyimle öğrenildi)
- Senaryoda kısaltma yok: "MS 161" → "Milattan sonra 161" (ses motoru "em es" dedi).
- Ünlü sözlerde Türkçede yerleşmiş hali ("Gölge etme, başka ihsan istemem").
- Yayından önce sesi faster-whisper (`small`, `language="tr"`) ile yazıya dök, yanlış okumaları yakala.
- **Yayındaki bir videoyu düzeltmek için aynı videoyu tekrar yükleme.** Diyojen'in 2. yüklemesi akışa hiç girmedi; ilk sürümü gizliden açmak işe yaradı.
- Günde en fazla 1–2 video. (6 Ara: Ömer "aynı gün iki Shorts" kuralını kaldırdı; sabah + akşam olabilir.)
- Yorum içeren iddialar "birçok yoruma/anlatıma göre". Açıklamada kaynak.
- Üstte sarı ilerleme çubuğu YOK (6 Ara, Ömer istemedi; `Chrome`'dan kaldırıldı).
- Uzun video dersi (6 Ara): Sokrates uzun videosunun yayına giren sürümü animasyonsuz, düz görsellerdi. Yüklemeden önce son dosyayı izle/kare kontrolü yap.
- Ses efektleri: vidIQ `vidiq_sound_effect_search` (ücretsiz kütüphane: whoosh, boom, typewriter, foley, crowd…). Uzun videolarda anahtar anlara efekt koy (kılıç → whoosh, oylama → pop/tık).
- Doga "Corc Orvel"i "Korç" okuyor: yabancı isimleri İngilizce yazımla ver (George Orwell doğru çıktı).
- Doga fazla neşeli/duygusuz okuyor: ses metnine [sad] [whispers] [sighs] [serious] gibi etiketler; alternatif Türkçe erkek ses "Adam - Deep, Professional and Serious" (voiceId J17lijyP1BHYcM7ld0Rg) — önce kısa deneme.
- Remotion'da videoya CSS `filter: blur()` verme: render'da bazı kareler karo karo bozuluyor (titreme). Bulanık arka planı ffmpeg ile önceden hazırla; render sonrası kareleri tara (6 Ara, 1984 Shorts).
- vidIQ ses ücreti 1.000 karakterlik dilimlerle: 1.001 karakter = 2 dilim (28 kredi). Shorts metnini ≤ 1.000 karakterde tut (etiketler dahil), maliyeti söylerken karakteri say.
- Shorts açılışı: ilk cümle tek nefes (≤ 6–7 kelime), ilk karede hareket, hedef 30–40 sn.

## Yeni iş akışı: Ömer'in kendi sesi (5 Aralık 2026 kararı)
Doga (yapay zekâ sesi) beğenilmedi. Bundan sonraki videolarda (özellikle uzun video):
1. Claude konu + künye sunar → Ömer onaylar.
2. Claude senaryoyu yazar (nefes yerleri / vurgular işaretli, kısaltmasız) → Ömer metni okur, onaylar.
3. Ömer telefonla seslendirir (parça parça; hata olursa 2 sn susup cümleyi baştan okur) ve dosyayı gönderir.
4. Claude sesi temizler (ffmpeg: gürültü azaltma, highpass/lowpass, de-esser, kompresör, loudnorm -14 LUFS, hatalı tekrarları kesme) → faster-whisper ile satır zamanlarını çıkarır → Remotion'da görselleri sese oturtur.
5. Bitmiş videoyu Ömer'e gösterir; yayın yine onayla.
Senaryoda Ömer'e kişisel anı/duygu uydurtma ("ilk izlediğimde…" gibi) — gerçek bağı yoksa cümle anlatıcı ağzından yazılır. Bilinmeyen terimleri metnin içinde aç (ör. "Part İmparatorluğu, bugünkü İran-Irak"). Her senaryonun sonuna okunuş rehberi koy (yabancı isimler).
Ses kredisi harcanmaz; sadece görseller (~12 kredi/görsel). Oda yankısı temizlenemez — kayıt yumuşak eşyalı bir köşede yapılmalı.
- Konu Baldıran'a uymuyorsa (ör. futbol) ayrı kanal gerekir; önce "kanala uyar mı / ayrı kanal mı?" sor.
- **Telif:** Maç yayını, film, haber görüntüsü kullanılmaz (Content ID, 3 uyarıda kanal silinir). Spor konuları çizim/taktik animasyonla (Remotion) anlatılır; kulüp logosu ve oyuncu fotoğrafı yok.

## Ekipman ve yüz (7 Ara)
- Ömer kendini göstermek istiyor (1984 uzun videosu "soğuk" bulundu; film baştan sona dönmesi beklenen etkiyi vermedi → yeni uzun videoda görüntünün çoğu bizim olsun, film/oyun görüntüsü sadece kısa kanıt anlarında).
- Alınacak başlangıç seti: DJI Mic Mini (1TX+1RX, ~3.300–3.800 TL) + tek LED ışık/softbox + telefon tripodu; kamera = Ömer'in iPhone'u (Blackmagic Camera uygulaması). Toplam ~6–9 bin TL. Sony ZV-E10 II / Shure MV7+ sonraya.

## Bekleyen marka işleri (6 Ara)
- **Profil fotoğrafı değişecek (Ömer: "hafızanda tut").** Şu anki çizgi film Sokrates "AI slop". Denenip BEĞENİLMEYENLER: yağlı boya Sokrates büstü, baldıran kâsesi (vidIQ), ince vektör semboller, kalın yeşil logolar, soru işareti+damla, neon halka+baldıran çiçeği (`docs/profil*`). Ömer'in beğendiği örnekler: Portal (parlayan kırmızı halka), Shockvoice (parlayan geometrik çiçek), Multiplayer (kırmızı halka + piksel uzaylı), Evrim Ağacı (kırmızı halka + DNA) → halka + konuyu anlatan tek işaret + tek güçlü renk + ışık/derinlik. Sormadan üretme, kredi harcamadan önce onay al.
- Banner taslakları `docs/banner/` (kâse+kandil, sütunlar) — Ömer asıl derdin profil olduğunu söyledi, banner kararı yok.
- 1984 filmi Ömer'in bilgisayarında (`C:\Users\omerb\Downloads`). Bulut oturumu oraya erişemez: Drive linki ya da Remote Control klasörü gerekir.

## Stil
- **Shorts: kod çizimi** (Ömer bu tarzı daha tutarlı buluyor). Parçalar `src/kit.tsx`: Person, Column, Fire, Ud, Letter, Bubble, Label, Notes, Stage, Captions, Hook, BigQuote, Chrome, Scenes. Lacivert #0e1220, altın #deb25c, krem #efe6d4; fontlar Anton / Cardo / Fira Sans.
- **Uzun video (6 Ara, Ömer): Portal tarzı** — anlatım altında film kesitleri akar, kilit anda bizim ses+müzik susar, film sadece ilgili cümleleri söyler (Türkçe altyazı), sonra başka görüntü/AI görsel/gerçek kareye bindirilmiş kod grafiği (yüz kırpma + yazı, harita, sayaç) ile anlatım sürer. Tek başına çizgi film çizimi YOK. Ayrıntı: `docs/portal-format.md`.
- **Uzun video (eski): tablo tarzı görseller** (vidIQ image_generate, ~12 kredi/görsel, karakter tutarlılığı için referans görsel) + Remotion Ken Burns, bölüm kartları, alıntı kartı, kapanış kartı.
- **Kod çizimi v2** (6 Ara, Ömer'in örneği Yusuf Kayaalp tarzı): `src/kit2.tsx` — kalın siyah kontur, polaroid görsel kartı, konturlu kart etiket, ızgaralı zemin, büyük kafalı `Person2`. Yeni Shorts'larda bunu kullan.
- **Karma** (deneme, onaylanmadı): tablo görselleri + kod haritası/madalyon — bkz. `src/Mohac.tsx`.

## Araçlar
- **vidIQ MCP** (Boost planı, ayda 2.000 kredi, her ayın 4'ünde yenilenir):
  - Ses: `vidiq_voiceover_generate`, ses **Doga** `voiceId IuRRIAcbQK5AQk1XevPj`, `scriptLines` ile (her satırın startSeconds'ı gelir). ~14 kredi / Shorts, ~100 kredi / 8 dk.
  - Yükleme: `vidiq_video_upload` (herkese açık mp4 URL'si, ≤299 MB) → `vidiq_social_post_draft_create` (YOUTUBE, categoryId 27, privacyStatus public, publishAt) → Ömer onayı → `vidiq_social_post_publish`.
  - Gizlilik değişikliği: `vidiq_update_video` (5 kredi).
- **Remotion** (bu proje; bulut ortamında render için `--browser-executable=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`): `npm i` → `npx remotion studio` (önizleme) → `npx remotion render <Id> out/x.mp4`. Uzun videoyu parçalar halinde render edip ffmpeg concat ile birleştir. Remotion ücretsiz lisans (birey / ≤3 kişi).
- Remotion becerileri projede yüklü: `.claude/skills/remotion-*` (giriş `remotion-best-practices`; not `.claude/skills/REMOTION-SKILLS.md`). Video kodu yazmadan önce ilgili olanı oku.
- Beceri bulucu: `.claude/skills/find-skills` (`npx skills find <arama>`). Yeni beceri kurmadan önce oku + Ömer'e sun (`.claude/skills/FIND-SKILLS.md`).
- Ek beceriler (kapak, Vox anlatım dili, YouTube SEO, faster-whisper, ffmpeg): `.claude/skills/EK-BECERILER.md` — bu projede nasıl kullanılacakları orada.
- Higgsfield MCP: bulut sandbox (ffmpeg, faster-whisper, Chromium) — lokal makinede gerek kalmayabilir.

## Dosyalar
- `src/kit.tsx` — ortak çizim parçaları (Shorts). 7 Ara: Ömer İLK karakter çizimini beğendi, onu değiştirme; önden bakan kişi 2 göz + 2 kol (`arm2`). Yüzen el/yumruk yok, efekt sesleri kısık (SFXV≈0.5).
- `src/Marcus.tsx`, `src/Farabi.tsx` — kod çizimi Shorts örnekleri (yayında/planlı).
- `src/Diyojen.tsx` — tablo tarzı dikey Shorts (görseller `public/d1/` — bu pakette yok).
- `src/Sokrates3.tsx` + `src/scenes3.json` — ilk uzun video (7:58, 8 bölüm; görseller `public/s3/` bu pakette yok).
- `src/Theseus.tsx` — karma Shorts (görseller + ses `public/th1/`, künye `docs/kunye/2026-12-05-theseus.md`). Fontlar artık yerel: `public/fonts/` + `src/fonts.ts` (render'da Google Fonts'a gitmez).
- `src/Mohac.tsx` — karma stil denemesi (yayınlanmadı). Madalyonlar `public/mo/`.
- Ses dosyaları ve büyük görseller pakete konmadı; vidIQ'dan yeniden indirilebilir ya da yeniden üretilir.

## Durum (5 Aralık 2026)
| Video | ID | Durum |
|---|---|---|
| Sokrates'i Neden İdam Ettiler? (Shorts, kod) | yKJttpaUf6g | yayında, ~1.170 izlenme, %39 kalma |
| Platon'un Mağarası (Shorts, kod) | vYQaYEyUjLM | yayında, ~430 |
| Diyojen (Shorts, tablo) | lT4ecBBkztk | yayında (2. sürüm qpLpB3Czq_k gizli) |
| Marcus Aurelius (Shorts, kod) | 8fpo67AMzuw | yayında 5 Ara 10:35 |
| Sokrates uzun video | 3_-V-Yu1Ne4 | yayında 5 Ara 20:00 (ilk 6,5 saatte 3 izlenme; 48 saatte gösterim/TO bak) |
| Farabi (Shorts, kod) | ekV7C00p_1g | planlı 7 Ara 19:30 |
| Theseus'un Gemisi (Shorts, karma, 50 sn) | HW3hJnfkhik | yayında 6 Ara (vidIQ postId aa4f1624…); Reels 10 Ara |
| Epiktetos (Shorts, kod, Doga, 49 sn) | Ko0_SE5-l9Y | planlı 6 Ara 08:00 (vidIQ postId 0965a880…); kod `src/Epiktetos.tsx`, ses `public/ep1/` |
| Arşimet (Shorts, karma v2: kit2 konturlu çizim + 4 görsel, 48 sn) | yMOMYB3g9zw | yayında 6 Ara ~15:30 (Ömer "yayına al"); Reels 7 Ara |
| 1984 · 2 + 2 = 5: Orwell'in Kâbusunda mı Yaşıyoruz? (uzun, Portal tarzı, 11:27) | — | planlı 6 Ara 19:30 (vidIQ postId cfd53c9c…); `src/Orwell1984.tsx`, ses `public/s84/ses/all/`, kesitler `public/s84/filmc/` (git dışı). Kapak Ömer elle ekleyecek. Content ID muhtemel. |
| Mohaç (karma) | — | vidIQ taslağı, yayınlanmayacak (onaysız yapıldı) |
| Bu Sözü Kraliçe Hiç Söylemedi · Marie Antoinette (Shorts, kod/kit, Doga, 47 sn) | AhgWSRiE49s | yayında 7 Ara (YouTube + Instagram Reels aynı anda, vidIQ postId 8ccf88e2…); `src/Antoinette.tsx`, ses+efekt `public/ma1/` |
| Napolyon Aslında Kısa Değildi (Shorts+Reels, kod/kit, Doga 1.15x, 63 sn) | — | v2 `out/napolyon-v2.mp4`; Instagram Reels 7 Ara'da atıldı (vidIQ postId 330e9c1e…, taslakta v2 var); YouTube hedefi (publicationId 3e7a3dae…) aynı taslakta, Ömer'in onayını bekliyor; `src/Napolyon.tsx`, ses+efekt `public/na1/`, künye `docs/kunye/2026-12-07-napolyon.md` |
| 1984 tanıtım Shorts ("Ona 4 Parmak Gösterip '5' Dedirttiler", 42 sn) | — | hazır `out/1984-short-v2.mp4`, Ömer'in "planla"sını bekliyor; `src/Orwell1984Short.tsx` |

Zamanlanmış görevler (claude.ai): "Baldıran Shorts üretimi" (Salı/Cuma 13:36, taslak bırakır), "Baldıran haftalık rapor" (Pazartesi 10:36; kredi sınırı şu an 6 — Ömer onaylarsa 25).

## Ömer'in yapacakları (Studio)
Varsayılan yükleme ayarları (dil Türkçe, kategori Eğitim) · uzun videoya bitiş ekranı · oynatma listeleri · sabit yorum · 20:00 sonrası Sokrates Shorts'una "İlgili video" · iş e-postası.
