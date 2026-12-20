# Baldıran — kanal stüdyosu (Claude Code devir notu)

Ömer Bölük'ün yüzsüz, Türkçe felsefe/tarih YouTube kanalı **Baldıran** için video üretim projesi.
Bu dosyayı her oturumun başında oku. **En güncel durum ve çalışma notları: `HANDOFF.md` (13 Aralık 2026).**
**Ömer'in yorumları öneri, kural değil; yaratıcı kararlar serbest.** Yeni bir tarz, yapı ya da fikir denemek için izin gerekmez; yalnız para, yayın ve büyük yeni işler önce Ömer'le konuşulur (aşağıda). Bu projede Superpowers kullanılıyor: yeni bir video = önce `brainstorming`, sonra plan, sonra onay.
Superpowers becerileri projenin içinde: `.claude/skills/` (sürüm notu `.claude/skills/SUPERPOWERS.md`). **Oturumun başında `.claude/skills/using-superpowers/SKILL.md` oku**; beceri listesinde görünmüyorsa ilgili `SKILL.md` dosyasını elle aç (yeni video → `brainstorming` → `writing-plans` → onay → `executing-plans`; hata → `systematic-debugging`; bitti demeden önce → `verification-before-completion`).

## Kanal
- Kanal: Baldıran · @baldirantv · id `UCH_5LQsrtOMoiqbdxC0PtYg` (hesap: omer.12boluk@gmail.com)
- Konsept: felsefe ve tarih, sorgulayarak. Ertel / telefon tamiri içerikleri bu kanala GİRMEZ.
- Hedef: para kazanmayı açmak (ilk kapı: 500 abone + 90 günde 3 yükleme + 12 ayda 3.000 saat uzun video VEYA 90 günde 3M Shorts izlenmesi). Para önemli değil, açılması önemli.
- Karargâh sayfası (claude.ai artifact): slug `2e1f8273-2f36-4064-8361-c153be142a50` — videolar tablosu, konu sırası, yapılacaklar.

## Ömer'e sorulacaklar
- Kredi harcayan her işten önce maliyeti söyle (Ömer bunu istedi).
- Yayın kararı Ömer'in: bitmiş videoyu önce göster, "yayınla" demeden herkese açık yayına alma.
- Büyük bir yeni işe (yeni video, yön değişikliği) girmeden önce Ömer'le kısaca konuş, sonra yap.

## Instagram (5 Aralık 2026)
- Hesap: **@baldirantv** (eski omerboluk.tech), Üretici hesap, Ertel hesaplarından AYRI Hesaplar Merkezi'nde (5 Ara taşındı). vidIQ'ya bağlı: platformAccountId `29138653849151023`, canPublish true.
- İletişim e-postası hâlâ doseersatis@ (Ertel); Ömer kendi Gmail'ine geçirecek — Meta değişikliği geçici kilitledi, 24-48 saat sonra accountscenter.instagram.com'dan denenecek.
- vidIQ bağlantı adresi iPhone'da Instagram uygulamasına atlıyor ("profil mevcut değil") → adresi Safari adres çubuğuna YAPIŞTIR ya da bilgisayarda aç.
- Reels sırası (her gün 19:30, günde 1): 5 Ara Sokrates (Ömer isteğiyle 12:55'te atıldı: https://www.instagram.com/reel/DgkACDiKhHS/) · 6 Marcus · 7 Diyojen · 8 Farabi · 9 Platon · 10 Theseus (YouTube'a çıktıysa). Hatırlatıcılar claude.ai zamanlanmış görevleri 'Baldıran Reels: …' (yeni sohbete bağlı).
- **Kapak sorunu (5 Ara):** vidIQ Reels aracı kapak resmi seçtirmiyor, Instagram videonun ilk karesini alıyor (Sokrates Reels'i kapaksız/silik göründü). Çözüm: Reels için YouTube linki yerine kendi mp4'ümüzü ver (`vidiq_video_upload` localFile) ve videonun İLK 1-2 karesi kapak gibi olsun (başlık + görsel, kararmadan başlamasın). Eski videolar için Ömer kapağı uygulamadan elle değiştirir.
- **Ömer'in kalıcı izni:** YouTube'a yayınlanmasına onay verilen her Shorts, YouTube'dan ~1 gün sonra aynı Reels olarak Instagram'a da gider; ayrıca onay sorulmaz (`vidiq_instagram_publish_reel`, videoUrl = YouTube linki). Açıklama Türkçe + 5-8 etiket + kaynak. Onaylanmamış hiçbir şey gitmez.
- Ertel / telefon tamiri içerikleri bu hesapta da yok; eski gönderiler arşivlenir.

## Pratik notlar (deneyimle öğrenildi)
- Senaryoda kısaltma yazma: "MS 161" yerine "Milattan sonra 161" (okurken takılmasın; ses motoru "em es" demişti).
- Yayından önce sesi faster-whisper (`small`, `language="tr"`) ile yazıya dök, yanlış okumaları yakala.
- **Yayındaki bir videoyu düzeltmek için aynı videoyu tekrar yükleme.** Diyojen'in 2. yüklemesi akışa hiç girmedi; ilk sürümü gizliden açmak işe yaradı.
- **Senaryo (Ömer, 20 Ara):** tek hikâye + karakter + büyüyen olay + ters köşe; fikir listesi değil (Kötülük videosu bu yüzden sarmadı). İzleyici unutur: başta geçen bir şeye geri dönülen her yerde kısa hatırlat ("Romanı hatırlayın…", "hani şu bacağı kırılan çocuk"). "Yorumlarda buluşalım" ve yorum/abone çağrıları yazma.
- Yorum içeren iddialar yorum olarak söylenir ("birçok yoruma göre"). Açıklamada kaynak.

## Şimdiye kadarki yöntemler (araç, zorunlu değil)
- **Kod çizimi Shorts:** parçalar `src/kit.tsx`: Person, Column, Fire, Ud, Letter, Bubble, Label, Notes, Stage, Captions, Hook, BigQuote, Chrome, Scenes. Kanal renkleri lacivert #0e1220, altın #deb25c, krem #efe6d4; fontlar Anton / Cardo / Fira Sans.
- **Theseus yöntemi (uzun video):** Ömer'in sesi + kamu malı tablolar üzerinde hızlı kesmeler ve Ken Burns + kodla çizilen kartlar + Satie + Epidemic efektleri. Python/Pillow/ffmpeg, Remotion'sız. Beceri: `.claude/skills/baldiran-uzun-video/SKILL.md`, kod: `uzun-video/theseus/`.
- **Noir silüet animasyon motoru:** `uzun-video/ortak/noir/` (beceri `.claude/skills/baldiran-noir/`).
- **Eski yöntem:** vidIQ image_generate görselleri + Remotion (Sokrates uzun videosu). Diyojen uzun video denemesi birleştirilmemiş dalda: `claude/diogenes-long-video-yahhjt`.
- **Karma:** tablo görselleri + kod haritası/madalyon — bkz. `src/Mohac.tsx`.
- Hangisinin kullanılacağına video video karar verilir; yeni bir tarz da denenebilir.

## Araçlar
- **vidIQ MCP** (Boost planı, ayda 2.000 kredi, her ayın 4'ünde yenilenir):
  - Ses: `vidiq_voiceover_generate`, ses **Doga** `voiceId IuRRIAcbQK5AQk1XevPj`, `scriptLines` ile (her satırın startSeconds'ı gelir). ~14 kredi / Shorts, ~100 kredi / 8 dk.
  - Yükleme: `vidiq_video_upload` (herkese açık mp4 URL'si, ≤299 MB) → `vidiq_social_post_draft_create` (YOUTUBE, categoryId 27, privacyStatus public, publishAt) → Ömer onayı → `vidiq_social_post_publish`.
  - Gizlilik değişikliği: `vidiq_update_video` (5 kredi).
- **Remotion** (bu proje): `npm i` → `npx remotion studio` (önizleme) → `npx remotion render <Id> out/x.mp4`. Uzun videoyu parçalar halinde render edip ffmpeg concat ile birleştir. Remotion ücretsiz lisans (birey / ≤3 kişi).
- Remotion becerileri projede yüklü: `.claude/skills/remotion-*` (giriş `remotion-best-practices`; not `.claude/skills/REMOTION-SKILLS.md`). Video kodu yazmadan önce ilgili olanı oku.
- Beceri bulucu: `.claude/skills/find-skills` (`npx skills find <arama>`). Yeni beceri kurmadan önce oku + Ömer'e sun (`.claude/skills/FIND-SKILLS.md`).
- Ek beceriler (kapak, Vox anlatım dili, YouTube SEO, faster-whisper, ffmpeg): `.claude/skills/EK-BECERILER.md` — bu projede nasıl kullanılacakları orada.
- Higgsfield MCP: bulut sandbox (ffmpeg, faster-whisper, Chromium) — lokal makinede gerek kalmayabilir.

## Dosyalar
- `uzun-video/` — Theseus yöntemiyle uzun videolar (README orada).
- `src/kit.tsx` — ortak çizim parçaları (Shorts).
- `src/Marcus.tsx`, `src/Farabi.tsx` — kod çizimi Shorts örnekleri (yayında/planlı).
- `src/Diyojen.tsx` — tablo tarzı dikey Shorts (görseller `public/d1/` — bu pakette yok).
- `src/Sokrates3.tsx` + `src/scenes3.json` — ilk uzun video (7:58, 8 bölüm; görseller `public/s3/` bu pakette yok).
- `src/Theseus.tsx` — karma Shorts (görseller + ses `public/th1/`, künye `docs/kunye/2026-12-05-theseus.md`). Fontlar artık yerel: `public/fonts/` + `src/fonts.ts` (render'da Google Fonts'a gitmez).
- `src/Mohac.tsx` — karma stil denemesi (yayınlanmadı). Madalyonlar `public/mo/`.
- Ses dosyaları ve büyük görseller pakete konmadı; vidIQ'dan yeniden indirilebilir ya da yeniden üretilir.

## Durum (13 Aralık 2026 gecesi)
- **Gerçek Sineklerin Tanrısı (Ata, uzun, 10:33)** VumFPClma1w — 20 Ara gizli yüklendi (altyazılı, kapak Y2), telif taraması temiz; Ömer kendisi açıyor.
- Çin Odası: metin v3 son hâli, kurgu hazır, kapak seçimi (N1/N2/N3) ve Ömer'in ses kaydı bekleniyor. Ayrıntı ve adımlar: `HANDOFF.md`, `uzun-video/cin-odasi/kayit-gunu.md`.
- Yeni videolar Ömer'in sesiyle.

## Durum (12 Aralık 2026 eki)
- **Theseus'un Gemisi (uzun, Ömer'in sesi)** AvhcztHQWzM — 11 Ara ~20:45 yayında. 16 saatte 163 izlenme, 3,1 saat izlenme, ort. 3:05 (%39), TO %2,1. Kod: `uzun-video/theseus/`.
- Theseus Shorts lRVhU6zLJs0 — %23,7 kalma (tablo açılışı zayıf; ilk karede büyük soru olmalı).
- Sıradaki uzun video: "Yapay zekâ seni anlıyor mu?" (Çin Odası) — `uzun-video/cin-odasi/`, Ömer'in kaydı bekleniyor; noir sahneler `uzun-video/cin-odasi/anim/` içinde (18 sahne hazır).
- Kanal yönü: güncel bir soru, filozof o soruyu çözmenin aracı ("bu kadar eskilere gitmeden").

## Durum (5 Aralık 2026)
| Video | ID | Durum |
|---|---|---|
| Sokrates'i Neden İdam Ettiler? (Shorts, kod) | yKJttpaUf6g | yayında, ~1.170 izlenme, %39 kalma |
| Platon'un Mağarası (Shorts, kod) | vYQaYEyUjLM | yayında, ~430 |
| Diyojen (Shorts, tablo) | lT4ecBBkztk | yayında (2. sürüm qpLpB3Czq_k gizli) |
| Marcus Aurelius (Shorts, kod) | 8fpo67AMzuw | yayında 5 Ara 10:35 |
| Sokrates uzun video | 3_-V-Yu1Ne4 | planlı 5 Ara 20:00 |
| Farabi (Shorts, kod) | ekV7C00p_1g | planlı 7 Ara 19:30 |
| Theseus'un Gemisi (Shorts, karma, 50 sn) | — | vidIQ taslağı postId aa4f1624-bfdf-4cd1-aa48-a605e0d106c0 (6 Ara 19:30 önerildi, Ömer'in saat onayı bekleniyor); dosya `out/theseus-tel.mp4` yeniden render: `npx remotion render Theseus` |
| Mohaç (karma) | — | vidIQ taslağı, yayınlanmayacak (onaysız yapıldı) |

Zamanlanmış görevler (claude.ai): "Baldıran Shorts üretimi" (Salı/Cuma 13:36, taslak bırakır), "Baldıran haftalık rapor" (Pazartesi 10:36; kredi sınırı şu an 6 — Ömer onaylarsa 25).

## Ömer'in yapacakları (Studio)
Varsayılan yükleme ayarları (dil Türkçe, kategori Eğitim) · uzun videoya bitiş ekranı · oynatma listeleri · sabit yorum · 20:00 sonrası Sokrates Shorts'una "İlgili video" · iş e-postası.
