---
name: baldiran-noir
description: Baldıran kanalının animasyonlu sahneleri (Turing deneyi, Çin Odası gibi kurgu sahneleri) için zorunlu tarz. Noir silüet: karanlık oda, tek sıcak ışık, siyah silüetler, kodla çizilir, kredisiz. Uzun video, Shorts ya da kapakta animasyon/canlandırma gerektiğinde kullan.
---

# Baldıran noir silüet tarzı

Ömer 12 Aralık 2026'da altı tarz arasından (noir, kâğıt kesik, hamur, düz vektör, suluboya, tebeşir) **noir silüeti** seçti. Bundan sonraki bütün animasyonlu sahneler bu tarzla yapılır. Başka tarz denemek için önce Ömer'e sor.

Elenenler: karakalem (beğenmedi), yapay zekâ görseli, "paint çizimi" gibi duran düz çizimler, tamamen kodla yapılmış yavaş videolar.

## Görsel kurallar
- **Fon:** lacivert-siyah (#090b12 civarı), zemin çizgisinin altı biraz açık. Sis, film greni ve vinyet her karede.
- **Tek ana ışık:** altın (#ffdb99 civarı) asılı lamba veya kapı aralığı. Işık hacimli koni olarak görünür, yerde ışık havuzu yapar, hafifçe titrer.
- **İkinci ışık gerekirse soğuk mavi:** kapı altı, ekran, telefon. Asla üçüncü bir renk yok (terminal yazısı gibi küçük ayrıntılar hariç).
- **Figürler tamamen siyah silüet.** Yüz, göz, ağız çizilmez. Profil kafa, burun ve saç şekli yeter. Işığa bakan kenarda ince altın çizgi (kenar ışığı) otomatik gelir.
- **Işıkta duran kâğıt, kitap, ekran** krem/mavi boyanır; yazılar mürekkep siyahı.
- **Vurgu öğeleri** (soru işareti, elle çizilen çember, başlık, %73 gibi rakam) parlayan altın, Anton fontu.
- Kanal renkleri: lacivert #0e1220, altın #deb25c, krem #efe6d4.

## Hareket kuralları
- Durağan kare yok: her planda en az hafif kamera kayması/yakınlaşma (`kamera()`), lamba titremesi ve sis kayması zaten var.
- Hızlı, sade hareketler: kâğıt kayar, baş döner, sayfa çevrilir, kapı kapanır, perde titrer. Ayrıntılı el/yüz animasyonu yok.
- Uzun aksiyonu (ör. kâğıt gelir → eşleştirilir → geri gider) 2-3 plana böl, planlar arası kesme.
- Sahne süresi Ömer'in o bloğu okuduğu süreye eşit olur; sahne fonksiyonları `sure` alır ve zamanlamayı orana göre ölçekler.

## Kod
- Motor: `uzun-video/ortak/noir/noir.py` — `Kare(t)`; `isik()`, `havuz()`, `lamba()`, `silu()`, `kagit()`, `boya()`, `parla()`, `bitir()`; şekil yardımcıları `poly, elips, dik, cizgi, yazi, tasi, kamera, cember_ciz`; zaman `ease, aralik`.
- Figürler: `uzun-video/ortak/noir/figur.py` — `adam_oturan` (bakış, el hedefi, omuz silkme, topuz), `adam_ayakta` (kol 'yan'/'one'/'omuz', yürüyüş, baş sallama), `kapi` (açılır, aralık ışığı), `masa`, `lamba`, `kitap_acik` (sayfa çevirir), `kagit` (Çince yazılı), `perde` (titrer, açılır), `ekran`, `islemci`.
- Örnek sahne seti: `uzun-video/cin-odasi/anim/sahneler.py` (C06, C09, C10, C13, C15, C17, C18, C22, C23, C24, C27, C28, C30, C33, C34, C38, C40, C42). Yeni video için aynı kalıpla `<video>/anim/sahneler.py` yaz, `SAHNE = {'C22': (fonksiyon, varsayılan_sure)}`.
- Çizim: `python3 ciz.py C22 out.mp4 [sure]`, tek kare `python3 ciz.py C22 kare.png 4.0 --kare`, kontrol için `python3 ciz.py kontak k.jpg`, hepsi art arda `python3 ciz.py makara m.mp4 5` (sahne başı en çok 5 sn).
- Gereken: python3, numpy, opencv-python-headless, Pillow, ffmpeg; Çince için `fonts-wqy-zenhei`. 4 çekirdekte 1080p kare başı ~1,5 sn.
- Çıkan klipler uzun video akışında tablo çekimlerinin yerine konur (bkz. `baldiran-uzun-video` "Animasyonlu sahneler").

## Kontrol listesi
1. Her yeni sahneden önce `--kare` ile 2-3 kare çiz, bak: silüet okunuyor mu, ışık tek kaynaktan mı geliyor, yazı kırpılmış mı.
2. `kontak` ile bütün sahneleri yan yana gör; aynı odadaki sahnelerde lamba, kapı, masa aynı yerde kalsın (süreklilik).
3. Kredi harcama, yapay zekâ görseli kullanma. Ömer'in onayı olmadan hiçbir şeyi yükleme ya da yayınlama.
4. Maskot fikri: aynı silüet adam (profil, lamba altında) ileride kanal maskotu/profil resmi olabilir; Ömer karar verince burada not et.
