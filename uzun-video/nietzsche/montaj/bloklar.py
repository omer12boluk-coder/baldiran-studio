"""Nietzsche senaryosu. Tek kaynak: ../metin.md ('## Metin' bölümü). Her paragraf bir blok (N01, N02...).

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
            bloklar.append(dict(id=f'N{len(bloklar) + 1:02d}', bolum=bol, metin='\n' + '\n'.join(buf) + '\n')); buf.clear()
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
ORIJINAL = []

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
    out = ['# Nietzsche — kayıt blokları', '', 'Takıldığında dur, 1 saniye bekle, cümlenin başından yeniden oku. Son okuma alınır.', '']
    for b in BLOKLAR:
        out.append(f"## {b['id']} · {BOLUMLER[b['bolum']]}"); out.append(b['metin'].strip()); out.append('')
    return '\n'.join(out)

def kelime(): return sum(len(b['metin'].split()) for b in BLOKLAR)

if __name__ == '__main__':
    (KOK.parent / 'prompter.txt').write_text(prompter(), encoding='utf-8')
    (KOK.parent / 'kayit-bloklari.md').write_text(kayit_bloklari(), encoding='utf-8')
    n = kelime(); print(len(BLOKLAR), 'blok', n, 'kelime', round(n / 114, 1), 'dk (114 k/dk)')
    for b in BLOKLAR: print(b['id'], b['bolum'], len(b['metin'].split()), b['metin'].strip().split('\n')[0][:60])
