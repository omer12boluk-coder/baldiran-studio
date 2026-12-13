# ltas.json'dan grup EQ'su (eq.json) üretir. Hedef: A grubunun ölçülen eğrisi + "boğukluk" düzeltmesi
# (160-800 Hz çamur bandını 2-4 dB in). Diğer gruplar (B, C, D) bu hedefe eşlenir. Düzeltme -10..+8 dB ile sınırlı.
# Kullanım: python3 eq_tasarla.py <ltas.json> <eski_eq.json|-> <çıkış eq.json>
import json, sys, numpy as np
L = json.load(open(sys.argv[1])); E0 = json.load(open(sys.argv[2])) if sys.argv[2] != '-' else {}
BOG = {'125': -1, '160': -2, '200': -3, '250': -3, '315': -4, '400': -4, '500': -4, '630': -3, '800': -2.5, '1000': 0}
bant = list(L['A'].keys())
if not E0:   # ilk tur: ham ölçüm üzerinden hedef
    T = {b: L['A'][b] + BOG.get(b, 0) for b in bant}; json.dump(T, open(sys.argv[3] + '.hedef', 'w'))
else:
    T = json.load(open(sys.argv[3] + '.hedef'))
out = {}
for g, l in L.items():
    d = np.array([T[b] - l[b] for b in bant])
    if E0: d = d * 0.8          # ikinci tur: kalan farkın çoğunu ekle
    d = np.convolve(np.pad(d, 1, mode='edge'), [.25, .5, .25], 'valid')
    if E0: d = d + np.array([E0[g][b] for b in bant])
    d = np.clip(d, -10, 8)
    out[g] = {b: round(float(v), 1) for b, v in zip(bant, d)}
    print(g, ' '.join(f'{b}:{v:+.0f}' for b, v in out[g].items()))
json.dump(out, open(sys.argv[3], 'w'))
