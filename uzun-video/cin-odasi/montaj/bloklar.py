# kayit-bloklari.md -> [(id, bölüm, okunacak metin)]
import os, re
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def oku(p=os.path.join(KOK, 'kayit-bloklari.md')):
    out = []; bolum = None; cur = None
    for ln in open(p, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln.startswith('## '):
            bolum = ln[3:].strip(); cur = None; continue
        m = re.match(r'\*\*(C[\w-]+)\*\*', ln)
        if m:
            cur = [m.group(1), bolum, []]; out.append(cur); continue
        if cur is None or not ln.strip() or ln.startswith(('Ekranda:', 'Görsel:')): continue
        cur[2].append(ln.strip())
    return [(i, b, ' '.join(t)) for i, b, t in out]
if __name__ == '__main__':
    B = oku(); print(len(B), sum(len(t.split()) for _, _, t in B))
    for i, b, t in B: print(i, '|', b, '|', t[:70])
