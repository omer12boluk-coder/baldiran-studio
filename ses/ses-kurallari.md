# Baldıran ses notları

- Müzik konuşmanın altında kısılır ki ses net duyulsun.
- Epidemic Sound efektleri her yeni video için yeniden indirilir (lisans video başına).
- Kevin MacLeod müziği kullanılırsa açıklamaya CC BY 3.0 atfı yazılır.

## Ömer'in ses kaydı işleme (12 Aralık 2026, Ömer'in isteği; Çin Odası'ndan beri kullanılıyor)
- Ömer'in kaydı müzik ve videoyla birleştirilmeden ÖNCE `baldiran/ses-isle.sh` ile işlenir: highpass 80, 300 Hz -3, 4 kHz +4, highshelf 8 kHz +2, kompresör (-20dB, 3:1, 10/150, makeup 2), loudnorm -14 LUFS / TP -1.5 / LRA 7 (iki geçişli). Çıkış 48 kHz AAC 192k.
- Orijinal kayıt asla silinmez ya da üzerine yazılmaz; işlenmiş ses ayrı dosya (`<ad>-islenmis.m4a`).
- Kayıtlar iPhone Ses Kayıtları "Kayıpsız" (ALAC .m4a) gelir; ffmpeg 6.1 bunu okuyor (test edildi).
- İlk deneme dosyası: `baldiran/ses-deneme/`.
