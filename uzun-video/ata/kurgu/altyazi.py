# Küçük, animasyonsuz altyazı (Ömer, 20 Ara): altyazısız render'ın kaydettiği aralıklardan ASS üretir.
#   SUBMODE=off ./render.sh  -> parts/sub_*.tsv
#   python3 altyazi.py       -> ata_altyazi.ass ;  sonra ffmpeg ile ata.mp4 üstüne basılır (ata_altyazili.mp4)
import os, glob, satir
B = os.path.dirname(os.path.abspath(__file__))
LINES = {l['id']: l['txt'] for l in satir.satirlar() if l.get('txt')}
rows = {}
for f in glob.glob(os.path.join(B, 'parts', 'sub_*.tsv')):
    for ln in open(f):
        i, a, b = ln.split('\t'); rows[i] = (float(a), float(b))
def ts(t): t = max(0, t); return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ev = sorted((a, b, LINES[i]) for i, (a, b) in rows.items() if i in LINES)
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Alt,Lexend,40,&H00E6F0F5,&H00E6F0F5,&H64000000,&H00000000,0,0,0,0,100,100,0,0,1,2.2,0,2,120,120,62,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
with open(os.path.join(B, 'ata_altyazi.ass'), 'w') as f:
    f.write(head)
    for k, (a, b, txt) in enumerate(ev):
        if k + 1 < len(ev): b = min(b, ev[k + 1][0] - 0.02)
        f.write(f'Dialogue: 0,{ts(a)},{ts(b)},Alt,,0,0,0,,{txt}\n')
print(len(ev), 'satır')
