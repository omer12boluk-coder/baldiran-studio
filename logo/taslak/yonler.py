# Baldıran logo — 4 kaba yön (19 Aralık 2026). SVG üretir, Playwright ile PNG'ye çevirir.
import math, os, pathlib
OUT = pathlib.Path(__file__).parent
NAVY, NAVY2, GOLD, CREAM = '#0e1220', '#1f2a44', '#deb25c', '#efe6d4'

def zemin(extra=''):
    # ferah: koyu lacivert, ortada yumuşak buzlu ışık
    return f'''<defs>
<radialGradient id="g" cx="50%" cy="38%" r="70%"><stop offset="0" stop-color="#2b3756"/><stop offset=".55" stop-color="{NAVY2}"/><stop offset="1" stop-color="{NAVY}"/></radialGradient>
<filter id="blur"><feGaussianBlur stdDeviation="60"/></filter>{extra}</defs>
<rect width="800" height="800" fill="url(#g)"/>
<circle cx="330" cy="300" r="170" fill="{GOLD}" opacity=".10" filter="url(#blur)"/>
<circle cx="520" cy="560" r="200" fill="#6f86b8" opacity=".10" filter="url(#blur)"/>'''

def svg(body, extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" width="800" height="800">{zemin(extra)}{body}</svg>'

# A — Şemsiye: stilize baldıran çiçeği (5 ışın, uçlarda çiçek)
def A():
    cx, cy = 400, 520; L = 230; s = []
    for i, a in enumerate([-160, -125, -90, -55, -20]):
        r = math.radians(a); x, y = cx + L*math.cos(r), cy + L*math.sin(r)
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{CREAM}" stroke-width="16" stroke-linecap="round"/>')
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{38 if i==2 else 32}" fill="{CREAM if i!=2 else GOLD}"/>')
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="660" stroke="{CREAM}" stroke-width="16" stroke-linecap="round"/>')
    s.append(f'<path d="M{cx} 610 q70 -10 110 -60" stroke="{CREAM}" stroke-width="14" fill="none" stroke-linecap="round"/>')
    return svg(''.join(s))

# B — Kâse + soru işareti: soru işaretinin noktası bir kylix (kâse)
def B():
    q = f'<path d="M285 300 a115 115 0 1 1 175 98 c-40 24 -60 48 -60 98 v20" stroke="{CREAM}" stroke-width="56" fill="none" stroke-linecap="round"/>'
    cup = f'''<path d="M300 585 h200 a100 70 0 0 1 -200 0 z" fill="{GOLD}"/>
<rect x="388" y="650" width="24" height="40" fill="{GOLD}"/><rect x="345" y="684" width="110" height="18" rx="9" fill="{GOLD}"/>
<path d="M300 597 q-38 -4 -38 -30" stroke="{GOLD}" stroke-width="12" fill="none" stroke-linecap="round"/>
<path d="M500 597 q38 -4 38 -30" stroke="{GOLD}" stroke-width="12" fill="none" stroke-linecap="round"/>'''
    return svg(q + cup)

# C — "B" içinde yaprak: geometrik B, alt gözü bir yaprak
def C():
    st = f'stroke="{CREAM}" stroke-width="44" fill="none" stroke-linejoin="round" stroke-linecap="round"'
    b = f'<path d="M300 190 V610 H430 a110 110 0 0 0 0 -220 H300 M300 190 H410 a100 100 0 0 1 0 200" {st}/>'
    leaf = f'<path d="M352 560 C352 470 410 432 476 432 C476 520 420 560 352 560 Z" fill="{GOLD}"/><path d="M362 550 L462 446" stroke="{NAVY}" stroke-width="7" stroke-linecap="round"/>'
    return svg(b + leaf)

# D — Çiçeklerden soru işareti: baldıran salkımı soru işareti biçiminde büyür
def D():
    s = []; pts = []
    # soru işareti: üstte yay (180°→420°), sonra aşağı inen sap
    for i in range(9):
        a = math.radians(180 + 240*i/8); pts.append((400 + 120*math.cos(a), 290 + 120*math.sin(a)))
    pts += [(415, 455), (402, 510)]
    for i, (x, y) in enumerate(pts):
        rr = 17 + i*1.8
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="{CREAM}" opacity="{0.6+0.04*i:.2f}"/>')
    s.append(f'<circle cx="402" cy="610" r="44" fill="{GOLD}"/>')
    s.append(f'<line x1="250" y1="700" x2="550" y2="700" stroke="{CREAM}" stroke-opacity=".35" stroke-width="3"/>')
    s.append(f'<path d="M400 686 l14 14 -14 14 -14 -14z" fill="none" stroke="{CREAM}" stroke-opacity=".6" stroke-width="3"/>')
    return svg(''.join(s))

YON = {'A-semsiye': A(), 'B-kase-soru': B(), 'C-b-yaprak': C(), 'D-cicekten-soru': D()}
for k, v in YON.items(): (OUT / f'{k}.svg').write_text(v)

# Karşılaştırma sayfası: büyük + YouTube'daki gibi 98 px ve 36 px daire, koyu ve açık zeminde
cells = ''.join(f'''<div class=c><div class=t>{k}</div><div class=big>{v}</div>
<div class=row><div class=yt style="background:#0f0f0f"><img src="{k}.svg" width=98 height=98><img src="{k}.svg" width=36 height=36></div>
<div class=yt style="background:#fff"><img src="{k}.svg" width=98 height=98><img src="{k}.svg" width=36 height=36></div></div></div>''' for k, v in YON.items())
html = f'''<html><style>body{{margin:0;background:#1b1d22;font:600 22px sans-serif;color:#ddd;display:flex;gap:24px;padding:24px}}
.c{{width:420px}} .big svg{{width:420px;height:420px;border-radius:50%}} .t{{margin:0 0 10px}}
.row{{display:flex;gap:10px;margin-top:14px}} .yt{{flex:1;display:flex;align-items:center;justify-content:space-around;padding:14px;border-radius:10px}}
img{{border-radius:50%}}</style><body>{cells}</body></html>'''
(OUT / 'karsilastirma.html').write_text(html)
