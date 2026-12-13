# kayit-bloklari.md -> prompter.txt: her blok numaralı, büyük başlıklı, araları belirgin.
# Ömer (13 Ara): "Bölümleri daha kesik yap, durup baştan başlayabileceğim kısımları daha belirgin yap."
# 13 Ara gecesi: Ömer bu kutulu sürümü okumakta zorlandı ("çizgiler olmasın, satırları daha sık ayır"). Asıl prompter.txt
# elle yazıldı (her cümle ayrı satır). Bu betik artık sadece prompter-bloklu.txt üretir; prompter.txt'nin üstüne yazmaz.
# BLOK numarası sadece prompter içindir; kurgu C-kimliklerini kullanır (başlıkta ikisi de yazar).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bloklar
KOK = bloklar.KOK
OKUNUS = [('John Searle', 'John Searle [Con Sörl]'), ('Alan Turing', 'Alan Turing [Elın Tyuring]'),
          ('Joseph Weizenbaum', 'Joseph Weizenbaum [Cozıf Vayzınbaum]'), ('ELİZA adında', 'ELİZA [İlayza] adında')]
B = bloklar.oku()
L = ['YAPAY ZEKÂ SENİ ANLIYOR MU? / PROMPTER (v3, 13 Aralık gecesi)', '',
     'NASIL OKUNUR',
     '- Metin ' + str(len(B)) + ' kısa bloğa bölündü. Her blok kendi başına okunur.',
     '- Her bloktan önce 1 saniye sus.',
     '- Takılırsan durma: 1 saniye sus, o BLOĞUN BAŞINDAN yeniden oku. Hatalı kısmı ben keserim.',
     '- İstersen her bloğu ayrı kaydet, istersen arka arkaya. Kaydın adı: ilk blok numarası (örnek: BLOK 8-15).',
     '- Arkadaşına anlatır gibi, yavaş oku. Her noktada kısa dur.', '',
     'OKUNUŞLAR',
     "- Searle → Sörl   (Searle'ün → Sörl'ün, Searle'e → Sörl'e, Searle'ü → Sörl'ü)",
     '- John Searle → Con Sörl', "- Alan Turing → Elın Tyuring   (Turing'e → Tyuring'e)",
     '- Joseph Weizenbaum → Cozıf Vayzınbaum', '- ELİZA → İlayza', '']
CIZ = '━' * 34
onceki = None
for n, (i, bolum, t) in enumerate(B, 1):
    if bolum != onceki:
        if onceki is not None: L += ['', '', '▼▼▼  BÖLÜM BİTTİ · 2 SANİYE SUS, NEFES AL  ▼▼▼']
        L += ['', '', '█████  ' + bolum.replace('i', 'İ').replace('ı', 'I').upper() + '  █████']
        onceki = bolum
    for a, b in OKUNUS:
        t = t.replace(a, b, 1)
    L += ['', CIZ, f'■ BLOK {n}      ({i})', CIZ, '', t]
L += ['', '', '■■■ SON ■■■', '']
open(os.path.join(KOK, 'prompter-bloklu.txt'), 'w', encoding='utf-8').write('\n'.join(L))
print(len(B), 'blok yazıldı')
