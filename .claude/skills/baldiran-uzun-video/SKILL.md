---
name: baldiran-uzun-video
description: Baldıran kanalı için uzun video (7-10 dk) üretirken kullan. Theseus'un Gemisi (AvhcztHQWzM, 11 Aralık 2026) yöntemi - Ömer'in kendi sesi, kamu malı tablolar, hızlı kesmeler, kodla çizilen kartlar, Satie müziği, Epidemic efektleri. Senaryo, kayıt, hizalama, çekim planı, render, miks, kapak, yükleme ve uzun videodan Shorts çıkarma adımlarını kapsar.
---

# Baldıran uzun video yöntemi (Theseus yöntemi)

Bu beceri, kanalın ilk tuttuğu uzun videonun (Theseus'un Gemisi, 7:52, ilk gün 3,1 saat izlenme) nasıl yapıldığını adım adım anlatır. Kodun tamamı `uzun-video/theseus/` içinde. Yeni bir uzun video için bu klasörü kopyala (ör. `uzun-video/cin-odasi/`), sahne listesini ve tabloları değiştir.

**Önce `CLAUDE.md` oku.** Kredi harcamadan önce maliyeti söyle, yayın kararı Ömer'in. Bu beceri bir yöntem anlatıyor, zorunlu bir kalıp değil: yapı, görsel tarz, müzik ve kurgu video video değişebilir.

## Theseus'ta Ömer'in yorumları (öneri, kural değil)

- Beğendi: gerçek tablolar üzerinde 3-4 saniyelik hızlı kesmeler, yavaş zoom/kaydırma (Ken Burns), kodla çizilen küçük kartlar (kâğıt etiket, kırmızı mühür, isim plakası, alıntı kartı, harita rotası, kırmızı ip, sayaç), kendi sesi, Satie piyanosu.
- Beğenmedi: tamamen kodla çizilmiş yavaş video ("paint çizimi gibi"), yapay zekâ görselleri ("AI slop"), düz yapay ses (Doga sesi uzun videoda soğuk kaldı), her yazıda kalem sesi.
- Kanal yönü (12 Aralık 2026): "bu kadar eskilere gitmeden". Konu bugünden bir soru, filozof ise o soruyu çözmenin aracı (ör. "Yapay zekâ seni anlıyor mu?" / Searle'ün Çin Odası).

## Akış

### 1. Senaryo ve okuma blokları
- Senaryo Türkçe, konuşur gibi, kısaltmasız ("Milattan sonra 161"). Theseus'ta bölümler I-V idi, her bölüm başında 2 sn sessizlik vardı.
- İki dosya üret: prompter (Ömer'in telefondan okuyacağı temiz metin: her cümle ayrı satırda, paragraflar arasında boş satır; ayrıntı `HANDOFF.md`) ve `kayit-bloklari.md` (aynı metin, kimlikli bloklar: T01, T02… veya C01…). Örnekler: `uzun-video/theseus/metin/`, `uzun-video/cin-odasi/`.
- Blokları `sesli/blocks.json` içine `{id, text}` olarak koy. `script_tr.py` içindeki SHOTS listesi her bloğun ekranda hangi tabloyla gösterileceğini tutar.

### 2. Kayıt (Ömer yapar)
- Ömer telefonla sessiz bir odada okur, e-postayla ya da sohbetten gönderir (m4a). Takıldığı yeri baştan okur; hatalı çekimi kod ayıklar.
- Kayıtları `voice/` içine koy. Kayıtlar ve kelime zamanlamaları (`voice/w*.json`) repoya **konmaz** (repo herkese açık). Ömer'in Theseus kayıtları claude.ai projesinin dosyalarında: `baldiran/theseus/ses/` (`omer-kayit-447.m4a`, `448.m4a`, `450eq.flac`, `453eq.flac`). `python3 getir.py --ses <klasör>` onları doğru adlarla `voice/` içine koyar.

### 3. Sesi hizala ve temizle
```bash
pip install faster-whisper pillow numpy   # ffmpeg de gerekli
python3 voice/tr2.py voice/omer447.m4a voice/w447.json   # kelime zamanları (small, tr)
python3 sesli/kayit_ekle.py voice/omer447.m4a            # blokları bulur, son temiz çekimi seçer, voice_map.json'a yazar
python3 voice/eqmatch.py voice/omer447.m4a voice/omer450.m4a   # ilk dosya referans; diğerleri için <ad>eq.wav üretir (farklı gün kaydını ilk kayda benzetir)
python3 voice/qa.py voice/omer447.m4a                     # ses kontrolü: tepe, kırpılma, uğultu, gürültü tabanı
```
- `voice_map.json` elle düzeltilebilir; `text` alanı altyazıyı okunanla eşler.
- Farklı ortamda yapılan kayıt boğuk çıkarsa (Theseus'ta 450 kaydı 1-3 kHz'de ~5 dB düşüktü) `eqmatch.py` kullan (±8 dB sınırlı).

### 4. Görseller: kamu malı tablolar
- Kaynak: çoğunlukla Wikimedia Commons (kamu malı / CC0). Kamu malı şart değil (17 Ara 2026): kullanılacak her şey önce Gizli yüklemede YouTube Studio "Kontroller" ile test edilir; telif gelmiyorsa kullanılır, gelirse çıkarılır. `gorsel/q.py` arama, `gorsel/queries.json` örnek aramalar.
- Her görsel `img/meta.json` içine: ad, Commons adresi (`u`), genişlik, lisans. Ekranda sağ üstte künye satırı çıkar: `plan2.py` içindeki `CRED` sözlüğü (ressam · eser · yıl · müze).
- Bir videoda ~25-30 tablo yeter; aynı tablo farklı kadrajlarla tekrar kullanılır.
- Kurgu sahneleri (ör. Turing deneyi, Çin Odası) için seçeneklerden biri noir silüet motoru (bkz. aşağıda "Animasyonlu sahneler" ve `baldiran-noir` becerisi).

### 5. Çekim planı (`plan2.py`)
- Her anlatım bloğu 3-4 sn'lik çekimlere bölünür. Çekim kurucuları:
  - `S(img, fx, fy, z0, z1, fx1, fy1, fit, dark, ov, w)`: tablo, odak noktası, zoom başı/sonu, kayma, karartma, üst katman.
  - `SP` iki tablo yan yana, `G4` dörtlü ızgara, `CH` bölüm kartı.
- Üst katmanlar (`ov`): `tag` kâğıt etiket, `stamp` kırmızı mühür, `plate` isim plakası, `quote` alıntı kartı, `circ` çember, `route` harita rotası, `string` kırmızı ip, `planks` kalas çubuğu, `count` sayaç, `dot`, `title`, `num`.
- Çizim yardımcıları `r2.py` içinde. Renkler: lacivert #0e1220, altın #deb25c, krem #efe6d4. Fontlar `fonts/` (Anton, Cardo, Fira Sans, OFL).
- 1920x1080, 24 fps.

### 6. Zaman çizelgesi ve render (`sesli/`)
```bash
python3 sesli/vplan.py info     # toplam süre, bölüm sınırları
python3 sesli/vplan.py sheet 0,10,20,30,40 kontak.jpg   # seçilen sahnelerden kareler: kontak sayfası (render'dan önce mutlaka bak)
SFXDIR=snd_v6/ bash sesli/build.sh   # değişen bölümleri 4 paralel çizer, birleştirir, miksler -> sesli/theseus_sesli.mp4
```
- `vplan.py` zamanlamayı kayıttan kurar: blok başı 0,15 sn önce, bloklar arası 0,40 sn, ilk blok 0,7 sn, bölüm kartı 2,4 sn. Altyazılar whisper kelime zamanlarına oturur.
- Bölümler ayrı parça olarak render edilir; yalnız değişen bölüm yeniden çizilir (hash ile).
- Bulut sandbox'ta çalışır (Higgsfield `sandbox_exec`, ücretsiz) ya da yerelde. 8 dk video 4 çekirdekte ~15-20 dk.

### 7. Müzik ve efekt (`sesli/vmix.py`)
- Ses zinciri: highpass 80, lowpass 14k, kompresör, loudnorm -16. Son çıkış -15 LUFS, alimiter 0.89, AAC 192k.
- Müzik: Erik Satie, Gymnopédie No. 1 (Robin Alciatore) ve Gnossienne No. 1 (La Pianista), Commons'ta kamu malı (`snd_pd/meta.json`, `getir.py` indirir). Konuşma altında kısılır; tema yalnız açılış, bölüm geçişleri, doruk ve kapanışta öne çıkar.
- Efektler: Epidemic Sound, Higgsfield `search_sound_effects` + `download_sound_effect` (ücretsiz). **Her yeni video için yeniden indir** (lisans video başına), yeni klasöre (`snd_v7/`…), `SFXDIR` ile ver. Repoya konmaz. Kullanılan adlar ve aramalar:
  - `sfx_hull` gemi gövdesi gıcırtısı (ship hull creak), `whoosh` bölüm/başlık, `card` kart kayması (card slide), `stamp1/2` mühür (stamp), `rope` ip, `pencil_fast` kalem (yalnız rota ve çember!), `nail` çekiç (nail hammer), `clock` tik tak (clock tick).
- Lisans notları: `ses/ses-kurallari.md`. Kevin MacLeod kullanılırsa CC BY 3.0 atfı.

### 8. Kontrol
- `ffmpeg -i out.mp4 -af ebur128 -f null -` ile ses düzeyi.
- Son videoyu faster-whisper ile yazıya dök, senaryoyla karşılaştır.
- Kontak sayfasına ve 3-4 rastgele kareye bak: künye satırı doğru tabloyu mu söylüyor, yazı taşıyor mu.
- Ömer'e önce 20-30 sn'lik bir parça göster, sonra tamamını.

### 9. Kapak ve YouTube metni
- `thumb/make.py`: tablo + büyük Anton yazı (Theseus'ta "HÂLÂ SEN MİSİN?"). 2-3 seçenek çıkar, Ömer seçer.
- Metin örneği: `theseus/metin/youtube-metin.md` (başlık, bölümlü açıklama, kaynaklar, müzik/efekt/tablo künyeleri, etiketler).

### 10. Yükleme (kredi kuralı önemli)
1. Higgsfield `media_upload` → `curl -X PUT` → `media_confirm` ile dosyanın herkese açık adresini al.
2. `vidiq_video_upload` ile **başlık, açıklama, etiket ve kapağı ilk yüklemede ver** (ücretsiz). Sonradan her düzenleme 5 vidIQ kredisi.
3. **Gizli (Private)** yükle. Ömer YouTube Studio'dan kendisi yayınlar (ücretsiz).
4. Yayındaki videoyu düzeltmek için aynı videoyu tekrar yükleme.

### 11. Uzun videodan Shorts (`short1/`)
- `short1/build.py`: uzun videodan zaman aralıkları (SEGS) seçer, aynı miks tamponlarını kullanır.
- `short1/render.sh`: 1080x1920, bulanık arka plan, ön bant y=640, altın çizgiler, ASS altyazı, kapanış kartı, altın ilerleme çubuğu.
- Veri (Theseus Shorts lRVhU6zLJs0): tablo ile açılış %23,7 kalmada kaldı (öncekiler %40-55).

## Maliyet
- Bu yöntemin kendisi kredisiz: tablolar, Satie, Epidemic efektleri, render ve Higgsfield sandbox ücretsiz.
- Kredi harcayan yerler: vidIQ metadata düzenleme (5), vidIQ analiz (5), yapay ses (vidIQ Doga ~25 kredi/dk). Hepsi önce Ömer'e sorulur.

## Repoda olmayanlar
- Tablolar ve Satie: `python3 uzun-video/theseus/getir.py` Commons'tan indirir.
- Ömer'in kayıtları: claude.ai projesi dosyaları `baldiran/theseus/ses/` → `getir.py --ses`.
- Epidemic efektleri: yeniden indirilir (yukarıda).
- Kelime zamanları: `voice/tr2.py` ile yeniden üretilir.

## Animasyonlu sahneler
Kurgu sahneleri (Turing'in taklit oyunu, Çin Odası, düşünce deneyleri) kodla ve kredisiz çizilebilir. Hazır araçlardan biri noir silüet motoru (`.claude/skills/baldiran-noir/SKILL.md`); başka bir tarz da seçilebilir.
- Sahne listesi kayıt bloklarındaki "Görsel: Kod çizimi" satırlarından çıkar; her blok bir sahne fonksiyonu olur, süresi Ömer'in o bloğu okuma süresidir.
- Gerçek tablo ve kamu malı fotoğraf olan bloklar (Rembrandt, Ramón y Cajal vb.) Theseus yöntemiyle kalır; noir sahneler aralarına girer.

## Kamera bölümleri (Ömer kameraya çıkınca)
Çin Odası'ndan itibaren Ömer bazı bölümleri (kapanıştaki kendi görüşü ve "Peki sen ne düşünüyorsun?", istenirse açılış sorusu) kameraya konuşabilir. Ana anlatım yine ses kaydıdır.
- Hazırlık: `bash uzun-video/ortak/kamera_hazirla.sh girdi.mov hazir/kamera1` → noir sahnelerle uyumlu renk, 1920x1080/24 fps kareler + `ses.wav`.
- Çekim planında `K('hazir/kamera1/kare', ofs=...)` kamera çekimi, `N('C22', 'anim/sahneler.py')` noir animasyon çekimidir (`plan2.py`). Tablo çekimleri `S(...)` ile aynı listeye karışır.
- Kamera sesini de diğer kayıtlar gibi `voice/eqmatch.py` ile ana kayda eşle; dudak senkronu için kamera bölümünde ses ve görüntü aynı dosyadan gelir, kaydırma yapma.
- Çekim önerisi: yatay, telefon göz hizasında ve yakın (göğüs planı), sessiz oda. Noir'e en uygun ışık: perde kapalı, yanda tek sıcak lamba, arka plan karanlık. Gündüz ışığında çekilirse renk düzeltmesi yine uygulanır.

