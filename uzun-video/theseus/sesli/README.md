# Theseus'un gemisi: Ömer'in sesiyle sürüm

## Şu an
- T01–T42 Ömer'in kayıtlarından (Yeni Kayıt 447 ve 448). Her blok için son temiz çekim seçildi.
- V. bölüm (T43–T50) ve kapanış (T51–T53) kayıtta yok. Bu sahneler sessiz, altyazılı ve tahmini sürede; altlarında yalnız müzik var.
- Müzik: Erik Satie, Gymnopédie No. 1 (Robin Alciatore kaydı) ve Gnossienne No. 1 (La Pianista kaydı). İkisi de Wikimedia Commons'ta kamu malı.
- Efektler: Epidemic Sound. Her yeni video sürümü için yeniden indirilir (snd_v5 bu sürüm içindir).

## V. bölüm kaydı gelince
1. Kaydı voice/ klasörüne koy (ör. voice/omer449.m4a).
2. `python3 sesli/kayit_ekle.py voice/<kayıt>.m4a` çalıştır: yazıya döker, blokları bulur, voice_map.json'a ekler.
3. Efektleri yeniden indir (yeni klasör, ör. snd_v6) ve `SFXDIR=snd_v6/ bash sesli/build.sh` çalıştır.
   Sadece değişen bölüm (V + kapanış) yeniden çizilir; ilk dört bölüm hazır parçalardan alınır.

## Dosyalar
- vplan.py: zaman çizelgesini kayıtlardan kurar, bölümleri ve altyazıları üretir.
- vmix.py: ses + müzik (ses varken kısılır) + efekt miksi.
- build.sh: değişen bölümleri çizer, birleştirir, miksi ekler: sesli/theseus_sesli.mp4
- voice_map.json: hangi sahne kaydın hangi saniyeleri. Elle düzeltilebilir; "text" alanı altyazıyı okunan hale uydurur.
