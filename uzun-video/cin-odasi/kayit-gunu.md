# Çin Odası v3 · kayıt günü (14 Ara) adımları

Kurgu 13 Aralık gecesi v3 metnine göre bitti; yalnız Ömer'in sesi eksik. Ses yokken plan.py her bloğu
~2.0 kelime/sn (Ömer'in v2 hızı) + nefes aralarıyla tahmini süreye koyar. Ses gelince her şey gerçek sürelere kayar:
yazılar, damgalar, telefon yazışması ve tuş sesleri kelime çapalarına bağlı.

1. Kayıt: Ömer `prompter.txt` / `kayit-bloklari.md` sırasıyla okur, iPhone "Kayıpsız" .m4a gönderir. Orijinaller silinmez.
   - Prompter numaralı bloklardan oluşur (BLOK 1-43, `montaj/prompter_yap.py` ile `kayit-bloklari.md`'den üretilir; metni değiştirince yeniden çalıştır). Her BLOK başlığında C-kimliği de yazar (örn. BLOK 3 = C03); `kayit-bloklari.md`'deki her blok satırında da BLOK numarası var. Kayıt adları BLOK numarasıyla gelir (örn. "BLOK 8-15"); voice_map'te C-kimliklerine çevir. Takıldığında bloğun başından yeniden okur: aynı bloğun son temiz okumasını al.
2. Ses işleme: `baldiran/ses-isle.sh` zinciri (+ nefes/ağız tıkırtısı temizliği, kelime arası kapı yok). İşlenen dosya ayrı.
3. Transkript (kelime zamanlı) → takılmaları temiz alımlarla değiştir (`ses_kurgu2.py` deseni)
   → `montaj/voice_map.json` (blok → file, a, b, words). Ses haritaları repoya girmez (.gitignore).
   v2'nin haritası yerelde `voice_map_v2.json` adıyla kenarda; v3 metniyle eşleşmez, kullanma.
4. `python3 plan.py kontrol` → eksik çapa yok olmalı (kelime değiştiyse plan.py'deki çapayı düzelt).
5. Efektler: `sfx.json` id'leriyle Epidemic'ten taze indir, `montaj/sfx/` altına (repoya girmez).
6. `python3 miks.py miks.wav` (müzik yalnız MUZIK pencerelerinde, -25 LUFS, ses altında -13 dB) → -14 LUFS civarı.
7. `python3 plan.py render 0 <TOPLAM> v3.mp4` (4 parça paralel + concat) → ses ile birleştir.
8. YouTube'a Gizli yükle: başlık, açıklama (künyeler dahil) ve Ömer'in seçtiği kapak İLK yüklemede verilsin
   (sonradan düzenleme kredi yiyor). Yayını Ömer kendisi açar.
