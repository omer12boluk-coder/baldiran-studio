# prompter.txt -> satırlar (id, kayıt, metin, sus) ve zaman tahmini.
# Ömer'in kaydı gelince zaman.json (whisper hizalaması) tahminin yerini alır.
import os, re, json
B = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(B, '..', 'prompter.txt')
WPS = 2.15  # Ömer ~129 kelime/dk

def satirlar():
    out = []; k = None; n = 0; gap = 0.0
    for raw in open(P, encoding='utf-8'):
        s = raw.strip()
        m = re.match(r'=== KAYIT (\d+)', s)
        if m: k = int(m.group(1)); n = 0; gap = 0.0; continue
        if k is None: continue
        if not s: gap += 0.45; continue
        sus = 0.0
        m = re.search(r'\[SUS ([\d.]+) sn\]', s)
        if m:
            sus = float(m.group(1)); s = s[:m.start()].strip()
            if out and not s: out[-1]['sus'] += sus; continue
        if s.startswith('[KLİP]'):
            out.append(dict(id=f'{k}.{n:02d}k', k=k, klip=s, txt='', pre=gap, sus=sus)); gap = 0.0; continue
        n += 1; out.append(dict(id=f'{k}.{n:02d}', k=k, txt=s, pre=gap, sus=sus)); gap = 0.0
    return out

def tahmin():
    t = 0.0; Z = {}
    for L in satirlar():
        t += L['pre']
        if L['txt']:
            d = len(L['txt'].split()) / WPS + 0.3
        else:
            d = float(re.search(r'~(\d+)', L['klip']).group(1)) if '~' in L['klip'] else 6
        Z[L['id']] = [round(t, 2), round(t + d - 0.2, 2)]; t += d + L['sus']
    Z['END'] = round(t + 1.0, 2); return Z

def zaman():
    p = os.path.join(B, 'zaman.json')
    return json.load(open(p)) if os.path.exists(p) else tahmin()

if __name__ == '__main__':
    Z = tahmin()
    for L in satirlar(): print(L['id'], Z[L['id']][0], L['txt'] or L['klip'])
    print('END', Z['END'])
