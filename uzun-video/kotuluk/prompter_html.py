"""prompter.txt -> prompter.html (renkli işaretli okuma sayfası). Kullanım: python3 prompter_html.py"""
import html, re
lines = open('prompter.txt', encoding='utf-8').read().split('\n')
out, kay, cur = [], [], None
def wc(ls): return sum(len(l.split()) for l in ls if l and not l.startswith('['))
head, body = [], []
i = 0
while i < len(lines) and not lines[i].startswith('==='):
    head.append(lines[i]); i += 1
secs = []
for l in lines[i:]:
    m = re.match(r'=== KAYIT (\w+) · (.*) ===', l)
    if m: secs.append([m.group(1), m.group(2), []]); continue
    secs[-1][2].append(l)
e = html.escape
parts = []
for n, t, ls in secs:
    w = wc(ls); dk = w / 129
    parts.append(f'<section id="k{n}"><h2><span>KAYIT {n}</span> {e(t)}<small>{w} kelime · ~{int(dk)+1} dk</small></h2>')
    for l in ls:
        if l.startswith('[SUS'):
            m = re.match(r'\[SUS ([^\]]*)\]\s*(.*)', l)
            parts.append(f'<div class="sus">⏸ SUS {e(m.group(1))}<em>{e(m.group(2))}</em></div>')
        elif l.startswith('[KLİP]'):
            who, en, tr, sure = [x.strip() for x in l[6:].split('|')]
            parts.append(f'<div class="klip"><b>▶ SEN SUS · VİDEODA KONUŞUYOR: {e(who)} ({e(sure)})</b>'
                         f'<p class="en">“{e(en)}”</p><p class="tr">Altyazı: {e(tr)}</p>'
                         f'<i>Klip bitince aşağıdaki satırdan devam et.</i></div>')
        elif l.strip() == '':
            parts.append('<div class="gap"></div>')
        else:
            parts.append(f'<p>{e(l)}</p>')
    parts.append(f'<div class="end">KAYIT {n} BİTTİ · durdur, kaydet: kayit-{n}</div></section>')
nav = ''.join(f'<a href="#k{n}">{n}</a>' for n, _, _ in secs)
hd = '<br>'.join(e(x) for x in head if x.strip())
doc = f'''<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Prompter · Bazı İnsanları Kötü Yapan Ne?</title><style>
body{{background:#0e1220;color:#efe6d4;font:30px/1.45 Georgia,serif;margin:0;padding:0 6vw 40vh}}
nav{{position:sticky;top:0;background:#0e1220ee;padding:10px 0;font:18px sans-serif;border-bottom:1px solid #333}}
nav a{{color:#deb25c;margin-right:14px;text-decoration:none;border:1px solid #deb25c55;padding:2px 10px;border-radius:6px}}
.head{{font:17px/1.5 sans-serif;color:#9aa;margin:20px 0 40px}}
h2{{color:#deb25c;font:700 26px sans-serif;border-top:2px solid #deb25c;padding-top:18px;margin-top:70px}}
h2 span{{background:#deb25c;color:#0e1220;padding:2px 10px;border-radius:4px;margin-right:8px}}
h2 small{{display:block;font:400 16px sans-serif;color:#9aa;margin-top:6px}}
section{{scroll-margin-top:50px}} p{{margin:0}} .gap{{height:.9em}}
.sus{{color:#7fd1ff;font:700 22px sans-serif;margin:14px 0;padding:8px 14px;border-left:5px solid #7fd1ff;background:#7fd1ff14}}
.sus em{{font-weight:400;color:#bfe6ff;margin-left:12px}}
.klip{{border:2px solid #ff6b5b;background:#ff6b5b1a;border-radius:8px;padding:12px 16px;margin:16px 0;font-family:sans-serif}}
.klip b{{color:#ff8a7d;font-size:19px}} .klip .en{{font:italic 24px Georgia,serif;color:#ffd9d3;margin:8px 0 4px}}
.klip .tr{{font-size:20px;color:#efe6d4}} .klip i{{font-size:15px;color:#ff8a7d}}
.end{{margin-top:28px;font:700 16px sans-serif;color:#0e1220;background:#8fd18f;padding:6px 12px;border-radius:5px;display:inline-block}}
</style></head><body><nav>Kayıt: {nav}</nav><div class="head">{hd}</div>{"".join(parts)}</body></html>'''
open('prompter.html', 'w', encoding='utf-8').write(doc)
print([(n, t, wc(ls)) for n, t, ls in secs])
