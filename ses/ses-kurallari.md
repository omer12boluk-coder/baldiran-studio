# Baldıran ses ve efekt kuralları

- Kalem sesi her yazıda çalmaz (Ömer, 11 Aralık 2026). Ekrana çıkan etiket, alıntı ve işaret noktaları sessizdir. Kalem sesi yalnızca elle çizim anlarında olur: haritada çizilen rota, bir figürün etrafına çizilen çember. Bir videoda en fazla birkaç kez.
- Müzik konuşmanın altında kısılır; tema yalnızca açılışta, bölüm geçişlerinde, doruk anında ve kapanışta öne çıkar.
- Epidemic Sound efektleri her yeni video için yeniden indirilir (lisans video başına).
- Kevin MacLeod müziği kullanılırsa açıklamaya CC BY 3.0 atfı yazılır.

## Ömer'in ses kaydı işleme (12 Aralık 2026, Ömer'in isteği; DENEME ONAYI BEKLİYOR)
- Ömer'in kaydı müzik ve videoyla birleştirilmeden ÖNCE `baldiran/ses-isle.sh` ile işlenir: highpass 80, 300 Hz -3, 4 kHz +4, highshelf 8 kHz +2, kompresör (-20dB, 3:1, 10/150, makeup 2), loudnorm -14 LUFS / TP -1.5 / LRA 7 (iki geçişli). Çıkış 48 kHz AAC 192k.
- Orijinal kayıt asla silinmez ya da üzerine yazılmaz; işlenmiş ses ayrı dosya (`<ad>-islenmis.m4a`).
- Kayıtlar iPhone Ses Kayıtları "Kayıpsız" (ALAC .m4a) gelir; ffmpeg 6.1 bunu okuyor (test edildi).
- Ömer deneme dosyasını onaylamadan hiçbir videoya uygulanmaz. Deneme: `baldiran/ses-deneme/`.
