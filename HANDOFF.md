# HANDOFF — işi başka bir Claude hesabında sürdürmek için (13 Aralık 2026 gecesi)

Bu dosya, Baldıran işinin bugünkü durumunu ve Ömer'in kurallarını tek yerde toplar.
Önce bunu, sonra `CLAUDE.md`'yi, sonra `.claude/skills/baldiran-uzun-video/SKILL.md`'yi oku.

## 1. Ömer'in kuralları (kendi sözleri, kalıcı)

**Ses**
- Uzun videolarda ve yeni Shorts'larda Ömer'in **kendi sesi** kullanılır (Doga ya da yapay ses yok).
- Kayıt, müzik/videoyla birleştirilmeden ÖNCE `ses/ses-isle.sh` ile işlenir (highpass, EQ, kompresör, -14 LUFS, 48 kHz AAC 192k). Ayrıca nefes ve ağız tıkırtısı temizlenir; kelimeler arasına kapı (gate) konmaz.
- Orijinal kayıt asla silinmez ya da üstüne yazılmaz; işlenmiş dosya ayrı kaydedilir.
- Kayıtlar iPhone "Kayıpsız" ALAC `.m4a` olarak gelir. Ayrıntı: `ses/ses-kurallari.md`.
- Konuşma nonstop olmasın: nefes payları ve yer yer susma.

**Metin**
- Sade, açık, doğal cümleler; Ömer'in bile anlamadığı yer kalmasın. Espri ya da imalı laf yok (Çin Odası'ndaki "cevap komik" satırı bu yüzden çıkarıldı).
- Ana soruya ~1:00'e kadar varılır; arka plan araya serpiştirilir (Theseus izlenme verisi: mit bölümünde düşüş).
- Kapanışta "Yorumlara yaz", "abone ol", "haftaya görüşürüz" gibi zorlama satırlar YOK.
- Prompter satır satır (14 Ara, Ömer'in sözü): 4-5 satırlık bloklar okumayı zorlaştırıyor. Her cümle ayrı satırda; uzun cümle durulacak yerde (virgülde) alt satıra iner; paragraflar kısa, aralarında boş satır. Yeniden okuma prompter'ları da aynı biçimde.
- Kayıt düzenleme (14 Ara, Ömer'in sözü): önce bütün konuşma transkripte çevrilir; her cümle için en iyi okuma seçilir (illa sonuncusu değil); okumalar zamanlarıyla etiketli tutulur ki "şurayı başka okumadan al" (tek kelime bile) denebilsin. Teklemeler ve aynı kelimenin iki kez söylenmesi kesilir (bazen 1 sn beklemeden yeniden başlıyor); burun çekme, nefes ve ağız sesleri temizlenir. Kayıttan sonra önce kısa "yeniden oku" listesi gider (ortamı değişmeden), sonra video.
- Nefes durakları (14 Ara, Ömer: "sesimi temizle, bazı yerlerde sustur, duraklat, izleyici nefes alsın"): sonuç cümlelerinden ("Yani ..."), itiraz/cevap kapanışlarından ve bölüm geçişlerinden sonra bilinçli 1-2 sn duraklama bırak. Bu bölüm boyunca müziği kapatmak demek DEĞİL (Ömer, v4 sonrası): müzik alçak da olsa sürer, durakta yükselmez. Kelimeler arasına kapı (gate) koyma. Kodda: `plan.py` EK_ARA + NEFES, `miks.py`.
- Kesimler (14 Ara, Ömer'in v4 notları): hiçbir yer dijital sessizliğe düşmez; boşluklar Ömer'in kendi oda sesiyle dolar, ekler 40 ms çapraz geçişle bağlanır. Kesim noktası whisper'a değil enerjiye/2.5-11 kHz bandına göre bulunur (whisper kelime başlarında geç kalıyor), önde ~120 ms arkada ~180 ms pay. Yarım kalmış ilk okuma atılır, kelime ortasından bölünmez. Bitmiş ses yeniden yazıya dökülüp prompter'la kelime kelime karşılaştırılmadan yüklenmez. Kodda: `ses_kurgu5.py`, `ses_temizle3.py`, `miks.py`. Ayrıntı: `ses-kurallari.md`.
- Görseller (14 Ara): bir görsel yalnız kendi konusu anlatılırken çıkar (ör. ELİZA ekranı sadece ELİZA anlatılırken).
- Görüntü sesi takip etsin (14 Ara): Ömer ne söylüyorsa ekranda tam o anda o olsun (tablo, detaya zoom, telefon, not). Bunu kurguyla yap, metne zorla "Şu tabloya bak / Ekrana bak" cümlesi ekleme: Çin Odası'na 5 tane eklendi, "çok zorlama" diye çıkarıldı. Betimlemeyi de abartma: oda sahnesini canlandırma denemesi "fazla betimlenmiş" diye geri çevrildi.

**Görsel**
- Yalnız **gerçek, kamu malı tablolar/fotoğraflar** (Wikimedia Commons). Yapay zekâ görseli, noir ya da düz çizim "AI slop" sayıldı, kullanılmıyor.
- Kart, etiket, mühür, alıntı gibi kodla çizilen yazılar serbest. Ekranda "oynayan" sohbet ve telefon animasyonlarını seviyor.
- Shorts rozeti: sol üstte, üstten ~%10, sol kenara yakın, Cardo harfli "BALDIRAN" (Galileo Short'taki hâli; Ömer bu fontu çok sevdi). Çok yukarı olursa YouTube arayüzü örter, %15 fazla aşağı.

**Müzik ve efekt**
- Klasik müzik (kamu malı kayıtlar), kısık: yalnız girişte, bölüm başlarında, kilit cümlelerde ve kapanışta (videonun ~1/3'ü), arada sessiz. Konuşmanın altında -13 dB.
- Efektler yapısal olmalı: kancadan sonra intro vuruşu, bölüm geçişi, kilit açıklamalarda vurgu. Tık tık ya da kalem sesi istemiyor.
- Animasyon sesleri olsun: telefon tuşu, mesaj gönderme/gelme, terminal klavyesi.

**Kapak**
- Theseus tarzı: tablodan büyük bir yüz/figür, iri krem Anton başlık, küçük altın etiketler.
- Üstüne çizim, balon, telefon gibi eklemeler istemiyor. Önce fikir sözle konuşulur, sonra çizilir.

**Yükleme**
- Önizlemeler YouTube'a **Gizli** yüklenir (iPhone büyük mp4'leri açamıyor). Ömer "beğenmeme gerek yok, gizli yükle" dedi.
- Başlık, açıklama ve kapak İLK yüklemede verilir (vidIQ'da yükleme ücretsiz, sonradan meta değiştirmek 5 kredi/adet).
- Herkese açmayı Ömer Studio'da kendisi yapar. Onaysız asla herkese açık yayın yok.
- Kredi harcayan her işten önce maliyeti söyle. Ekstra kredi pahalı geliyor; vidIQ her ayın 4'ünde 2.000 krediye yenilenir.

## 2. Çin Odası — nerede kaldık (`uzun-video/cin-odasi/`)

| Parça | Durum |
|---|---|
| Metin v3 | **Son hâli.** `prompter.txt` (Ömer'in okuduğu) ve `kayit-bloklari.md` (blok blok, görsel notlu). 13 Ara gecesi oda bölümü (C20-C23, C28) yeniden yazıldı: kitap Türkçe talimat listesi, "şu işaretleri görürsen şunları yaz"; adam işaretleri resim kopyalar gibi geçiriyor; espri satırı çıktı; C03'teki "Valla" çıktı. Aynı gece Searle yapay zekâya bağlandı: C28 artık oda = yapay zekâ, kâğıtlar = mesajların, kitap = okuduğu milyarlarca cümle; yeni C28b sıradaki kelime tahmini; itirazlara birer yapay zekâ cümlesi (C35, C41); IV'teki C45 çıktı (tekrar olmasın diye), C46 kısaldı. Prompter biçimi (Ömer'in isteği): çizgi/başlık yok, her cümle ayrı satırda, paragraflar arasında boş satır; numaralı kutulu sürüm ona zor geldi, kullanılmaz. Eski sürümler `eski-metinler/` içinde. |
| Kurgu | **Hazır, ses bekliyor.** `montaj/plan.py` (60 çekim, geçici zamanlama ile ~8:59), ekran yazıları kelimelere bağlı. `python3 montaj/plan.py kontrol` → "eksik çapa: yok". |
| Müzik ve efekt | `montaj/miks.py` (sessiz/konuşmalı aralıklar, -25 LUFS), `montaj/sfx.json` (yapısal efekt kimlikleri), animasyon sesleri miksin içinde. |
| Kapak | **SEÇİLDİ: U2** (13 Ara). Dosya proje dosyalarında `baldiran/cin-odasi/kapak/U2.jpg`; ilk gizli yüklemede başlık ve açıklamayla birlikte verilecek (sonradan değiştirmek 5 kredi). 16. tur `kapak/make16.py` (Ömer T1'i seçti; mesajlar bulanık okunmuyordu, ortadaki altın çizgi yanlış duruyordu; tabloyu S1'e, Vermeer mavili kadına geri aldı: "telefon tutuyor gibi") → altın çizgi yok, tablo sağa yumuşak karanlıkla karışıyor, sıcak tonlu telefon, yazılar keskin ve büyük (doku sadece zeminde). U1 tablo ve telefon ayrı, U2 tablo daha büyük, telefon tablonun karanlık kısmına biniyor (önerilen). Önceki 15. tur `kapak/make15.py` (Ömer S3'ü, La Tour'u beğendi; "çizilen telefon tarafında bir olmamışlık var") → sol taraf ve başlık aynı, sağ taraf tabloya uyduruldu: T1 sıcak tonlu telefon, krem/gri balonlar, tuval dokusu; T2 çerçevesiz, mum ışığı gibi parlayan üç mesaj (önerilen). Önceki 14. tur `kapak/make14.py` (Ömer: R'lerin mantığı iyi ama renkler ve Sokrates büstü olmadı; Theseus B düzenini onayladı) → solda kamu malı yağlı boya yüz kendi renkleriyle, ortada ince altın çizgi, sağda gece 02:00 "Yapay Zekâ" sohbeti, altta aralıklı Cardo "ANLIYOR MU, ROL MÜ YAPIYOR?" + küçük altın "YAPAY ZEKÂ". S1 Vermeer mavili kadın, S2 Vermeer dantel ören kız, S3 La Tour kandilli Magdalena (önerilen: mum ışığı telefon ışığını yansıtıyor). Tablolar proje dosyalarında kapak/kaynak/. Önceki 13. tur `kapak/make13.py` (Ömer Q2'yi seçti; başlık "ANLIYOR MU, ROL MÜ YAPIYOR?", sohbetin üstünde kişi adı "Yapay Zekâ", "felsefe kanalına uysun") → R1 sıcak kahve/altın zemin + telefon, R2 Louvre Sokrates büstü (kamu malı, maskot/kaynak/bust_rgb.png + bust_mask.png) telefona bakıyor, R3 karanlıkta büst + telefon ışığı, tek cevap balonu. Önceki 12. tur `kapak/make12.py` → Q1 Çince "你懂吗？" + "ANLIYOR MU?", Q2 gece 02:00 telefon sohbeti + "GERÇEKTEN Mİ?", Q3 eski terminal (ELIZA) "SENİ ANLIYOR MU?"; tablosuz, kodla çizilmiş (Ömer P2'yi de beğenmedi, "illa tablo değil başka bir şey" dedi). Marka logosu (Claude, Gemini, ChatGPT) konmaz. Âdem'in Yaratılışı denendi, görsel aktarma servisi reddetti. Tur geçmişi: 11. tur `kapak/make11.py` → P1 Rembrandt 1659, P2 Antonello Aziz Jerome (odadaki adam), P3 Dürer 1500; sol üstte aralıklı Cardo "YAPAY ZEKÂ" (Ömer: BALDIRAN yazma), altta küçük Cardo soru. Seçim bekleniyor. Önceki 10. tur `kapak/make10.py` → O1/O2/O3: aynı tablolar, Shorts rozetindeki aralıklı Cardo "BALDIRAN" logosu sol üstte, tüm yazı küçük Cardo (Ömer Anton gibi kalın yazıyı beğenmedi). Önceki 9. tur `make9.py` → N1 (Dou, "ARKASINDA KİM VAR?"), N2 (La Tour Magdalen, "SENİ ANLIYOR MU?"), N3 (ikisi yan yana, SEN / YAPAY ZEKÂ, önerilen). **Ömer'in seçimi bekleniyor.** Eski denemeler make.py ... make8.py (hepsi reddedildi). |
| Ses | 14 Ara'da kaydedildi (25 dk, çok okumalı). Kayıt, işlenmiş sürüm ve transkript proje dosyalarında (repoya girmez). |
| YouTube metni | `aciklama-v2.txt` (bölümler + görsel künyeleri; v3 süresine göre zamanlar güncellenecek), başlık "Yapay Zekâ Seni Anlıyor mu? Çin Odası Deneyi". `notlar.md`: kaynaklar ve başlık fikirleri. |

**Kayıt günü adımları: `uzun-video/cin-odasi/kayit-gunu.md`.** Kısaca:
1. Kaydı `ses/ses-isle.sh` ile işle, nefes/tıkırtı temizle.
2. faster-whisper ile kelime zamanlarını çıkar, `montaj/voice_map.json` üret (repoya girmez).
3. `plan.py kontrol` çalıştır.
4. Efektleri yeniden indir.
5. `miks.py` çalıştır.
6. 4 parça render al.
7. Seçilen kapakla Gizli yükle.

## 3. Diğer klasörler
- `uzun-video/theseus/` — çalışan ilk uzun video (yöntem örneği).
- `shorts/galileo/` — "Yanlış Bilinenler #6" Short'u (Ömer'in sesi, gerçek tablolar). Son hâli `kod/galileo_tablo3.py`, ses kesme ve miks `sesli2/`. Okuma metni, prompter ve künye de burada. Not: notlar.md'deki açıklama taslağında "Yorumlara yaz" ve "abone ol" satırları eski; yeni kurala göre kullanılmaz.
- `ses/` — ses işleme zinciri ve ses/müzik kuralları.
- `deneyler/` — Ömer'in REDDETTİĞİ tarz denemeleri (noir, karakalem, maskot, Turing sahneleri). Yalnız referans; yeni videoda kullanma.
- `src/` — eski Remotion Shorts'ları (kod çizimi).

## 4. Repoda olmayanlar (repo herkese açık)
- Ömer'in ses kayıtları, transkriptler, kelime zaman dosyaları (`voice_map*.json`, `kurgu*.json`, `zaman.json`).
- İndirilen tablolar/müzik, Epidemic Sound efektleri, render çıktıları, kapak JPG'leri.
- Bunların hepsi claude.ai'deki proje dosyalarında: `baldiran/` altında (`baldiran/cin-odasi/`, `baldiran/galileo/`, `baldiran/theseus/`, `baldiran/ses-deneme/`). Görseller kaynak adlarından (`img/meta.json`, `KAYNAKLAR.txt`) yeniden indirilebilir.

## 5. Araç notları
- **vidIQ MCP**: yükleme (`vidiq_video_upload` → taslak → gizli yayın) ve kanal verisi.
- **Higgsfield MCP sandbox** (`sandbox_exec`): internetli bulut makine. Kapalı ortamda Wikimedia Commons, YouTube ve Epidemic indirmeleri için kullanılır. Dosya geri taşıma: `media_upload` → curl PUT → `media_confirm`.
- Epidemic efekt kimlikleri `montaj/sfx.json` içinde; her teslim edilen sürüm için yeniden indirilir.
- Önizleme render: `plan.py render <baş> <son> <çıkış> 0.5` dört parça, sonra ffmpeg concat (yaklaşık 2 sn hesap / 1 sn video).
