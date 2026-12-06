# Arşimet Shorts — tasarım (6 Ara 2026)

## Amaç
Bugünün ikinci Shorts'u. "Tek şok anı + tek fikir + izleyiciye soru" kalıbı. Aynı zamanda kod çizimlerinin kalitesini yükseltmenin ilk denemesi (Ömer'in örneği: @YusufKayaalp çizim tarzı).

- Başlık: **Arşimet: Kılıç Boynundayken Çizmeye Devam Eden Adam #shorts** (Ömer seçti: A)
- Ses: Doga, hazır (`public/ar1/voice.mp3`, 47,9 sn, 9 satır; 14 kredi harcandı)
- Yayın hedefi: bugün 15:00; yetişmezse 15:30–16:00 (Ömer onayıyla)

## Yaklaşımlar (seçilen: 1)
1. **Karma, 4 yapay zekâ görseli + yükseltilmiş kod çizimi** — ~48 kredi görsel. SEÇİLDİ.
2. Çoğu kod + 2 görsel (~24 kredi) — süs zayıf kalır.
3. Her sahneye görsel (8 görsel, ~96 kredi) — yüz tutarsızlığı, süreye yetişmez.

## Yeni çizim dili (Yusuf Kayaalp tarzından alınanlar, Baldıran renkleriyle)
- **Kalın siyah kontur** (#1a1410, 5–7 px) + düz renk + tek ton gölge. Şimdiki konturdan arınmış "yumuşak" çizimin yerine.
- **Polaroid çerçeve**: yapay zekâ görselleri beyaz/krem kenarlı, hafif eğik, gölgeli fotoğraf kartı içinde; altında el yazısı gibi kalın etiket (ARŞİMET). Görsel + kod birleşimini doğal yapar.
- **Kart etiketler**: krem dolgu, siyah kontur, yuvarlak köşe, alt gölge; vurgu kelime altın.
- **Zemin**: koyu lacivert üstünde ince ızgara (çizim kâğıdı hissi) — Arşimet'in geometri temasına da uyar.
- **Başlık yazısı**: Anton, krem/altın, siyah kontur + gölge, altında kırmızı çizgi vurgusu.
- Karakterler: konturlu, büyük kafalı karikatür oranı (yeni `Person2`); Arşimet beyaz sakallı, Roma askeri kırmızı pelerin + miğfer.

Tüm yeni parçalar `src/kit2.tsx` içinde; eski videolar etkilenmez.

## Sahneler (satır zamanlarına göre)
| # | Ses | Görüntü |
|---|---|---|
| 1 | Asker kılıcını çekti… (0–3,6) | Kod: ızgara zemin, kumda çizen Arşimet (Person2) ve arkada kılıç çeken asker silüeti; kanca yazısı |
| 2 | Milattan önce 212, Sirakuza… (3,6–10,4) | Görsel 1 polaroid: Roma gemileri Sirakuza surlarında; "MÖ 212 · SİRAKUZA" kart etiket |
| 3 | Şehrin en ünlü adamı… (10,4–15,5) | Görsel 2 tam ekran Ken Burns: kumda çemberlere eğilmiş Arşimet + üstünde kodla çizilen altın çemberler |
| 4 | Bu adam Arşimet'ti… (15,5–21,9) | Görsel 3 polaroid "ARŞİMET'İN PENÇESİ": makine gemiyi kaldırıyor; yanında kod ile pençe/kaldıraç şeması |
| 5 | Bir asker yaklaştı… (21,9–24,7) | Görsel 4: kılıçlı Roma askeri; gölge kod katmanıyla çemberlere uzanır |
| 6 | "Çemberlerimi bozma." (24,7–31,4) | Kod: Arşimet + asker; konturlu konuşma balonu |
| 7 | Asker kılıcını indirdi. (31,4–33,2) | Kod: kılıç iner → ani kararma, çember dağılır (kan/şiddet gösterilmez) |
| 8 | Marcellus… (33,2–42,1) | Kod: kart "MARCELLUS'UN EMRİ: SAĞ YAKALAYIN" + üstü çizili; sönmüş çember |
| 9 | Peki sen… (42,1–47,9) | Kod: soru kartı |

## Kurallar
- Kısaltma yok (ses metninde "Milattan önce iki yüz on iki"); ekranda "MÖ 212" yazılabilir.
- "Birçok anlatıma göre" ses metninde var; açıklamada kaynak: Plutarkhos, Marcellus'un Hayatı 19 · Valerius Maximus 8.7.
- Şiddet gösterilmez. Kanal adı/logo yok, sadece BALDIRAN alt yazısı.
- Yayından önce faster-whisper kontrolü; video Ömer'e gösterilir, "yayınla" beklenir.

## Builder'a kalanlar
Görsel promptlarının ifadesi, kontur kalınlığı/gölge ofseti gibi ince ayarlar, animasyon zamanlamaları.
