# kayit-bloklari.md -> ../prompter.txt (Ömer'in okuyacağı metin: her cümle ayrı satırda, uzun cümle virgülde iner, bloklar arası boş satır)
import re, os
from bloklar import oku
out = []
for i, b, t in oku():
    for s in re.split(r'(?<=[.?!:])\s+(?=["A-ZÇĞİÖŞÜ])', t):
        if len(s) > 62 and ', ' in s:
            parts = s.split(', ')
            cur = parts[0]
            for p in parts[1:]:
                if len(cur) > 28: out.append(cur + ','); cur = p
                else: cur += ', ' + p
            out.append(cur)
        else: out.append(s)
    out.append('')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prompter.txt'), 'w').write('\n'.join(out).strip() + '\n')
