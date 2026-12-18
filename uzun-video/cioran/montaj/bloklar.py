"""Cioran senaryosu. Tek kaynak: ../metin.md ('## Metin' bölümü). Her paragraf bir blok (N01, N02...).

python3 bloklar.py   -> ../prompter.txt, ../kayit-bloklari.md, kelime sayısı
"""
import re
from pathlib import Path
KOK = Path(__file__).resolve().parent

def _oku():
    s = (KOK.parent / 'metin.md').read_text(encoding='utf-8')
    s = s.split('## Metin', 1)[1].split('## Doğrulanacaklar', 1)[0]
    bolumler, bloklar = {}, []
    bol = 0; buf = []
    def bitir():
        if buf:
            bloklar.append(dict(id=f'C{len(bloklar) + 1:02d}', bolum=bol, metin='\n' + '\n'.join(buf) + '\n')); buf.clear()
    for ln in s.splitlines():
        ln = ln.strip()
        m = re.match(r'^\*\*\[([IVX]+) · (.+)\]\*\*$', ln)
        if m:
            bitir(); bol += 1; bolumler[bol] = m.group(2); continue
        if not ln or ln.startswith('—') or ln.startswith('---') or ln.startswith('('):
            bitir(); continue
        if bol: buf.append(ln)
    bitir()
    return bolumler, bloklar

BOLUMLER, BLOKLAR = _oku()
# Cioran'ın kendi sesi (Apocalipsa după Cioran, Liiceanu 1990). Saniye; 'sonra' bloğundan hemen sonra çalar, Türkçe altyazılı.
ORIJINAL = [
    dict(id='O2a', sonra='C05', bas=1586.75, son=1595.5, altyazi='Mezarcıyla arkadaştım, çok sempatik bir adamdı. / Benim için en büyük zevkin ona kafatası vermesi olduğunu bilirdi.'),
    dict(id='O2b', sonra='C05', bas=1604.05, son=1611.3, altyazi='— Bu zevk neden? / — Kafataslarıyla futbol oynamak.'),
    dict(id='O1', sonra='C06', bas=1241.4, son=1247.35, altyazi='Çocukluğum cennetti. / Gerçekten.'),
    dict(id='O3', sonra='C08', bas=2279.3, son=2289.7, altyazi='“Bilseydim, seni aldırırdım.” / Bu bana inanılmaz iyi geldi. Ben basit bir kazayım.'),
    dict(id='O4', sonra='C09', bas=2391.8, son=2407.45, altyazi='Hayat ancak unutarak mümkün. / Her akşam unutursun; yanılsamayı mümkün kılan budur. / Sabah gerçekten yeni bir hayata başlarsın.'),
    dict(id='O5', sonra='C23', bas=484.4, son=495.5, altyazi='Dile getirilen her şey daha katlanılır olur. / İfade etmek: ilaç bu.'),
    dict(id='O6', sonra='C27', bas=454.0, son=457.75, altyazi='— Artık iyileştiniz mi? / — İyileşmedim. Yoruldum.'),
]

def prompter():
    out = []; bol = 0
    for b in BLOKLAR:
        if b['bolum'] != bol:
            if bol: out.append('\n— — —  2 saniye sus  — — —\n')
            bol = b['bolum']
        for s in re.split(r'(?<=[.?!:])\s+', ' '.join(b['metin'].split())):
            if s: out.append(s)
        out.append('')
    return '\n'.join(out).strip() + '\n'

def kayit_bloklari():
    out = ['# Cioran — kayıt blokları', '', 'Takıldığında dur, 1 saniye bekle, cümlenin başından yeniden oku. Son okuma alınır.', '']
    for b in BLOKLAR:
        out.append(f"## {b['id']} · {BOLUMLER[b['bolum']]}"); out.append(b['metin'].strip()); out.append('')
    return '\n'.join(out)

def kelime(): return sum(len(b['metin'].split()) for b in BLOKLAR)

if __name__ == '__main__':
    (KOK.parent / 'prompter.txt').write_text(prompter(), encoding='utf-8')
    (KOK.parent / 'kayit-bloklari.md').write_text(kayit_bloklari(), encoding='utf-8')
    n = kelime(); print(len(BLOKLAR), 'blok', n, 'kelime', round(n / 114, 1), 'dk (114 k/dk)')
    for b in BLOKLAR: print(b['id'], b['bolum'], len(b['metin'].split()), b['metin'].strip().split('\n')[0][:60])
