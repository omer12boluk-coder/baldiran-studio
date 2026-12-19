# Baldıran logosu — B yönü (kâse + soru işareti), 19 Aralık 2026.
# SVG üretir; render.js ile PNG'ye çevrilir. Kredisiz, tamamen kodla.
import pathlib, random
OUT = pathlib.Path(__file__).parent
NAVY, NAVY2, GOLD, CREAM = '#0e1220', '#1f2a44', '#deb25c', '#efe6d4'

def mark(q=CREAM, cup=GOLD):
    """800x800 kutuda simge: soru işareti, noktası bir kylix (kâse)."""
    return f'''<g transform="translate(0 -36)">
<path d="M290 305 a112 112 0 1 1 172 94 c-38 23 -62 46 -62 96 v14" stroke="{q}" stroke-width="58" fill="none" stroke-linecap="round"/>
<path d="M292 580 h216 a108 74 0 0 1 -216 0 z" fill="{cup}"/>
<path d="M386 650 h28 l6 42 h-40 z" fill="{cup}"/>
<rect x="338" y="686" width="124" height="20" rx="10" fill="{cup}"/>
<path d="M296 593 q-44 -4 -44 -36" stroke="{cup}" stroke-width="17" fill="none" stroke-linecap="round"/>
<path d="M504 593 q44 -4 44 -36" stroke="{cup}" stroke-width="17" fill="none" stroke-linecap="round"/>
</g>'''

def glow_defs(c1, c2, c3):
    return f'''<radialGradient id="g" cx="50%" cy="36%" r="72%"><stop offset="0" stop-color="{c1}"/><stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></radialGradient>
<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>'''

def profil(var):
    if var == 'B3':  # açık, havadar
        defs = glow_defs('#fbf7ef', '#efe6d4', '#d9cdb6'); q, ring = NAVY, NAVY
        glows = f'<circle cx="300" cy="280" r="180" fill="{GOLD}" opacity=".18" filter="url(#blur)"/>'
    else:
        defs = glow_defs('#2e3a5a', NAVY2, NAVY); q, ring = CREAM, CREAM
        glows = (f'<circle cx="320" cy="290" r="170" fill="{GOLD}" opacity=".11" filter="url(#blur)"/>'
                 f'<circle cx="530" cy="570" r="200" fill="#6f86b8" opacity=".12" filter="url(#blur)"/>')
    deco = ''
    if var in ('B1', 'B3'):  # ferah: ince halka + elmas (büyükte görünür, küçükte kaybolur)
        deco = (f'<circle cx="400" cy="400" r="352" fill="none" stroke="{ring}" stroke-opacity=".22" stroke-width="3"/>'
                f'<path d="M400 34 l12 12 -12 12 -12 -12z" fill="{GOLD}"/>')
    body = mark(q) if var != 'B2' else f'<g transform="translate(400 400) scale(1.12) translate(-400 -400)">{mark(q)}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" width="800" height="800"><defs>{defs}</defs><rect width="800" height="800" fill="url(#g)"/>{glows}{deco}{body}</svg>'

def filigran():
    # şeffaf 150x150: yarı saydam lacivert daire içinde simge (açık sahnede de okunsun)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 800" width="150" height="150">
<defs><filter id="s"><feDropShadow dx="0" dy="6" stdDeviation="14" flood-color="#000" flood-opacity=".55"/></filter></defs>
<circle cx="400" cy="400" r="392" fill="{NAVY}" fill-opacity=".72"/>
<circle cx="400" cy="400" r="392" fill="none" stroke="{CREAM}" stroke-opacity=".35" stroke-width="10"/>
<g transform="translate(400 400) scale(1.05) translate(-400 -400)" filter="url(#s)">{mark()}</g></svg>'''

FONTS = '''<style>@font-face{font-family:Jost;src:url(Jost-VF.ttf)}@font-face{font-family:Lexend;src:url(Lexend-VF.ttf)}</style>'''

def banner():
    W, H = 2560, 1440
    random.seed(7)
    # bulanık "mum ışığında oda" zemini: kodla çizilmiş yumuşak ışık lekeleri
    blobs = ''.join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(200,1240)}" r="{random.randint(80,260)}" fill="{random.choice([GOLD,"#6f86b8","#2e3a5a","#8a5a2b"])}" opacity="{random.uniform(.05,.14):.2f}"/>' for _ in range(26))
    cx, cy = W/2, H/2   # güvenli alan 1546x423: x 507-2053, y 508-931
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{FONTS}
<defs>{glow_defs('#27324f', '#161d31', '#0a0d17')}
<filter id="b2" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="70"/></filter>
<linearGradient id="pane" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity=".025"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>
<g filter="url(#b2)">{blobs}<ellipse cx="760" cy="720" rx="300" ry="230" fill="{GOLD}" opacity=".16"/></g>
<!-- buzlu cam panel, güvenli alanın içinde -->
<rect x="560" y="540" width="1440" height="360" rx="18" fill="url(#pane)" stroke="#fff" stroke-opacity=".14" stroke-width="2"/>
<g transform="translate(600 548) scale(0.43)">{mark()}</g>
<line x1="990" y1="570" x2="990" y2="870" stroke="#fff" stroke-opacity=".16" stroke-width="2"/>
<text x="1060" y="712" font-family="Jost" font-weight="300" font-size="132" letter-spacing="34" fill="{CREAM}">BALDIRAN</text>
<line x1="1062" y1="752" x2="1930" y2="752" stroke="#fff" stroke-opacity=".28" stroke-width="2"/>
<path d="M1496 742 l10 10 -10 10 -10 -10z" fill="{GOLD}"/>
<text x="1062" y="822" font-family="Lexend" font-weight="300" font-size="42" fill="{CREAM}" fill-opacity=".9">Güncel sorular. <tspan fill="{GOLD}">Eski</tspan> cevaplar.</text>
<text x="1066" y="588" font-family="Lexend" font-weight="400" font-size="26" letter-spacing="6" fill="{CREAM}" fill-opacity=".55">FELSEFE · TARİH</text>
</svg>'''

def onizleme_html():
    # banner'ın TV / masaüstü / telefon kırpımları + profil çeşitleri YouTube boyutlarında
    prof = ''.join(f'''<div class=c><div class=t>{v}</div><img class=big src="profil-{v}.png">
<div class=row><div class=yt style="background:#0f0f0f"><img src="profil-{v}.png" width=98><img src="profil-{v}.png" width=36></div>
<div class=yt style="background:#fff"><img src="profil-{v}.png" width=98><img src="profil-{v}.png" width=36></div></div></div>''' for v in ('B1', 'B2', 'B3'))
    return f'''<html><style>body{{margin:0;background:#1b1d22;font:600 22px sans-serif;color:#ddd;padding:24px}}
.p{{display:flex;gap:24px}} .c{{width:420px}} .big{{width:420px;border-radius:50%}} img{{border-radius:50%}} .t{{margin-bottom:10px}}
.row{{display:flex;gap:10px;margin-top:14px}} .yt{{flex:1;display:flex;align-items:center;justify-content:space-around;padding:14px;border-radius:10px}}
.wm{{margin-left:20px;width:300px}} .wm .v{{position:relative;width:300px;height:169px;background:linear-gradient(135deg,#6b6455,#d8cfbd 60%,#fff);border-radius:8px}}
.wm img{{position:absolute;right:10px;bottom:10px;width:48px;opacity:.9;border-radius:0}}
.bn{{margin-top:28px}} .bn .box{{position:relative;width:1280px;height:720px;background:url(banner.png) center/cover}}
.safe{{position:absolute;left:253.5px;top:254px;width:773px;height:211.5px;outline:2px dashed #ff5a5a}}
.desk{{position:absolute;left:0;top:254px;width:1280px;height:211.5px;outline:2px dashed #5ac8ff}}</style><body>
<div class=p>{prof}<div class=wm><div class=t>Filigran (videoda, sağ alt)</div><div class=v><img src="filigran.png"></div></div></div>
<div class=bn><div class=t>Banner 2560×1440 — kırmızı: güvenli alan (telefon), mavi: masaüstü şeridi</div><div class=box><div class=desk></div><div class=safe></div></div></div></body></html>'''

for v in ('B1', 'B2', 'B3'): (OUT / f'profil-{v}.svg').write_text(profil(v))
(OUT / 'filigran.svg').write_text(filigran())
(OUT / 'banner.svg').write_text(banner())
(OUT / 'onizleme.html').write_text(onizleme_html())
