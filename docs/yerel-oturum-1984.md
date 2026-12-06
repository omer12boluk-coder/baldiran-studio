# Yerel Claude oturumuna yapıştırılacak görev (1984 film kesitleri)

Claude masaüstü uygulamasında **yeni bir Code oturumu** aç, klasör olarak **Downloads**'u seç (bu bilgisayarda çalışan oturum), aşağıdaki kutuyu olduğu gibi yapıştır.

---

## AŞAMA 1 — önizleme dosyaları (küçük, ~30 MB)

```
Downloads klasöründe 1984 filminin video dosyası var (HEVC, ~1 GB). Bunu bir YouTube videosu için kısa kesitler seçmekte kullanacağız; bulutta çalışan başka bir Claude oturumu sahneleri seçecek. Senden sadece küçük önizleme dosyaları istiyorum. Filmi değiştirme, silme.

1. Klasörde 1984 film dosyasını bul (en büyük video dosyası; adı 1984 ya da Nineteen Eighty-Four içerir). Hangi dosyayı seçtiğini bana söyle.
2. ffmpeg kurulu mu bak (ffmpeg -version). Yoksa kurmadan önce bana sor; onaylarsam: winget install --id Gyan.FFmpeg -e
3. Downloads içinde "baldiran-1984" adında yeni bir klasör aç ve şunları oraya üret:
   a) Sadece ses, küçük:  ffmpeg -i "<FILM>" -vn -ac 1 -ar 16000 -c:a libopus -b:a 24k baldiran-1984/ses.ogg
   b) Her 10 saniyeden bir küçük kare, zaman damgalı adla:
      ffmpeg -i "<FILM>" -vf "fps=1/10,scale=320:-2" -q:v 6 baldiran-1984/kare_%04d.jpg
      (kare_0001 = 0. saniye, kare_0002 = 10. saniye, ... yani saniye = (numara-1)*10)
   c) Film bilgisi:  ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of json "<FILM>" > baldiran-1984/bilgi.json
4. baldiran-1984 klasörünü zip'le (baldiran-1984.zip) ve boyutunu söyle. Başka bir şey yapma.
```

Sonra: **baldiran-1984.zip**'i Drive'a yükle (küçük, birkaç dakika), linki bulut oturumuna (bana) at. Ben sahneleri bulup saniyesi saniyesine bir kesim listesi yazacağım.

---

## AŞAMA 2 — gerçek kesitler (ben listeyi verince)

Ben `kesimler.txt` içeriğini vereceğim (her satır: ad başlangıç bitiş). Yerel oturuma şunu yapıştır, altına listeyi ekle:

```
Aynı film dosyasından aşağıdaki listedeki her satır için 1080p H.264 bir kesit üret, Downloads/baldiran-1984/kesitler/ içine koy:
ffmpeg -ss <başlangıç> -to <bitiş> -i "<FILM>" -vf "scale=-2:1080" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k kesitler/<ad>.mp4
Bitince kesitler klasörünü zip'le ve boyutunu söyle. Başka bir şey yapma.
<LİSTE BURAYA>
```

Kesitler toplam ~2–3 dakika, ~100 MB civarı; Drive'a yükleyip linki bana at.
