# img/meta.json + MUZIK listesinden KAYNAKLAR.md ve YouTube açıklaması künye bloğu üretir.
import json, os, sys
KOK = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get('IMGDIR', os.path.join(KOK, 'img'))
M = json.load(open(os.path.join(IMG, 'meta.json')))
MUZIK = json.load(open(os.path.join(KOK, 'muzik.json')))
BY = lambda l: l.upper().startswith('CC BY')
out = ['# Çin Odası · Kaynaklar ve lisanslar', '',
       'Bütün görseller Wikimedia Commons üzerinden; kamu malı (Public domain), CC0 ya da CC BY.',
       'CC BY olanlar için videoda ve açıklamada künye zorunlu. Yapay zekâ üretimi görsel yok.', '',
       '## Görseller', '', '| anahtar | eser | lisans | yazar / fotoğrafçı | sayfa |', '|---|---|---|---|---|']
for k, v in sorted(M.items()):
    out.append(f"| {k} | {v['baslik']} | {v['lisans']} | {v['yazar'][:60]} | {v['sayfa']} |")
out += ['', '## Müzik', '', '| parça | sanatçı | lisans | sayfa |', '|---|---|---|---|']
for m in MUZIK:
    out.append(f"| {m['parca']} | {m['sanatci']} | {m['lisans']} | {m['sayfa']} |")
open(os.path.join(KOK, 'KAYNAKLAR.md'), 'w').write('\n'.join(out) + '\n')
d = ['GÖRSELLER', 'Wikimedia Commons; kamu malı, CC0 ve CC BY lisanslı eserler.']
for k, v in sorted(M.items()):
    if BY(v['lisans']): d.append(f"{v['kunye']} ({v['sayfa']})")
d += ['', 'MÜZİK']
for m in MUZIK:
    d.append(f"\"{m['parca']}\" · {m['sanatci']} · {m['lisans']}" + (f" ({m['sayfa']})" if BY(m['lisans']) else ''))
open(os.path.join(KOK, 'aciklama-kunye.txt'), 'w').write('\n'.join(d) + '\n')
print('\n'.join(d))
