# Milgram İtaat Deneyi · kaynaklar ve telif testi (17 Aralık 2026)

Konu seçimi: Ömer "psikolojiye doğru, görsel olarak güçlü, gerçek bir konu" istedi; Claude Milgram'ı seçti.

## Kaynaklar (vidIQ YouTube içe aktarma ile indirildi; dosyalar repoya girmez)
| Kaynak | YouTube | Süre | Not |
|---|---|---|---|
| Obedience (Milgram'ın kendi belgeseli, 1962 çekimleri) | FgO3ZHcuMQ0 | 44:27, 320x240 | Ana görüntü kaynağı. Gerçek oturumlar. |
| Experimenter (2015, sinema filmi) | NtoDZ5C3FeU | 1:38:05, 640x360 | Tam film yüklemesi. Renkli, az ve kısa kullan. |
| ABC Milgram tekrarı (Burger, 2007 civarı) | JnYUl6wlBF4 | 27:11, 320x240 | ABC logolu, düşük kalite; neredeyse hiç kullanma. |

Önemli anlar (Obedience): 06:00 cihaz yakın plan · 03:20 öğrencinin bağlanması · 10:00-11:40 ilk öğretmen reddediyor ("I wouldn't go on") · 12:44-13:16 kalp şikâyeti, "Let me out", "The experiment requires that you go on", "You have no other choice" · 17:55-18:35 "Let me out of here" · 24:00-38:00 tereddüt eden öğretmen (en güçlü yüz görüntüleri).
Experimenter: 14:20-14:45 450 volt sahnesi ("He could be dead in there", "The experiment requires that you continue"); 26:49 ve 65:56 "You have no other choice".

## Telif testi
- `kesitler.txt` içindeki 12 parça (98 sn, her parçada numara/kaynak/ses etiketi), `kes.sh` ile kesildi.
- 17 Ara 23:20 YouTube'a Gizli yüklendi: **dwwSNHGwqTk** ("TEST - Milgram telif kontrolu (gizli)").
- Sonuç (Studio > Claims, 23:23): **"No claims were found in this video"**, ihtar yok. Orijinal sesli iki parça (Obedience 12:57, Experimenter 14:20) dahil temiz.
- Sınırlar: yalnız test edilen parçalar temiz; bitmiş video yayından önce yine Gizli yüklenip kontrol edilecek. Elle şikâyet (özellikle Experimenter) ve para kazanma incelemesindeki "tekrar kullanılmış içerik" riski testin dışında: Ömer'in yorumu ve bizim çizimlerimiz ana gövde olmalı.

## Kod
- `tr.py`: faster-whisper (base.en) döküm; ses ffmpeg ile okunur (av sürüm uyumsuzluğu). Model indirirken `HF_HUB_DISABLE_XET=1` gerekir.
- `kes.sh` + `kesitler.txt`: etiketli kesit üretimi (kaynak|başlangıç|süre|on/off|etiket).
