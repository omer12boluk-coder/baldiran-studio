# Kayıt 4 (İyilik adına), ses/y601 (19 Aralık). En iyi tekrarlar, sessizlik kırpılır, cümleler sırayla dizilir.
# Görseller (k4.py) bu dosyanın yazdığı k4_zaman.json'daki cümle zamanlarına göre çizilir.
# Çıktılar: voice_k4.wav, k4_zaman.json {ad: [başlangıç, bitiş]}
import numpy as np, subprocess, os, json, wave
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; HOP = int(0.02 * SR)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(r, np.int16).astype(float) / 32768
X = load(os.path.join(B, '..', 'ses', 'y601.m4a'))
n = len(X) // HOP; R = np.sqrt(np.mean(X[:n * HOP].reshape(n, HOP) ** 2, 1) + 1e-12); FLOOR = np.percentile(R, 15)
THR = max(FLOOR * 5, 10 ** (-42 / 20))
def trim(a, b):
    r = R[int(a * 50):int(b * 50)]; on = np.where(r > THR)[0]
    if not len(on): raise SystemExit(f'ses yok {a}-{b}')
    i0 = int(a * 50) + on[0]; i1 = int(a * 50) + on[-1]; k = 0
    while i0 > 0 and R[i0 - 1] > THR * 0.5 and k < 40: i0 -= 1; k += 1
    k = 0
    while i1 + 1 < len(R) and R[i1 + 1] > THR * 0.5 and k < 40: i1 += 1; k += 1
    return i0 / 50 - 0.07, (i1 + 1) / 50 + 0.14

# (ad, kaynak başı, kaynak sonu, önündeki boşluk)  'KLIP'/'SUS': ses yok, süre kadar boşluk
LINES = [
    ('g1', 4.3, 7.6, 0.5),        # Seçime bakınca işler daha da karışıyor.
    ('d1', 8.0, 14.3, 0.8),       # Death Note'ta Light Yagami ... öldürebiliyor.
    ('d2', 15.0, 17.7, 0.45),     # Ve bunu suçlulara karşı kullanıyor.
    ('d3', 19.0, 20.4, 0.6),      # Amacı kötü değil.
    ('d4', 20.8, 23.1, 0.3),      # Suçun olmadığı bir dünya istiyor.
    ('d5', 23.45, 29.7, 0.6),     # Ama defterdeki isimler çoğaldıkça ...
    ('d6', 29.9, 33.8, 0.5),      # Sonunda kendini yeni dünyanın tanrısı ilan ediyor.
    ('KLIP', 6.4, None, 0.5),     # Light: "Shin sekai no kami to naru" (klip/I_light.mp4, Japonca ses, 6.4 sn)
    ('r1', 113.8, 115.65, 0.6),   # Tarihte bunun gerçeği de var. (son tekrar)
    ('r2', 116.5, 119.3, 0.4),    # Fransız Devrimi'nin liderlerinden Robespierre,
    ('r3', 120.5, 123.8, 0.35),   # 1794'te meclis kürsüsünde şöyle dedi:
    ('r4', 124.2, 130.8, 0.5),    # "Terör dediğimiz şey ... değildir.
    ('r5', 131.2, 134.1, 0.35),   # Yani terör, erdemin bir ürünüdür."
    ('r6', 143.1, 149.75, 0.8),   # Başka bir deyişle: İnsanları korkutmak ve öldürmek, iyi olmanın bir parçasıydı.
    ('SUS', 2.0, None, 0.6),      # giyotin sesi
    ('r7', 155.0, 157.1, 0.0),    # Erdem adına giyotin çalıştı.
    ('r8', 157.3, 161.75, 0.45),  # Resmi kayıtlara göre, on altı bin civarında insan idam edildi.
    ('r9', 166.7, 170.8, 0.9),    # Birkaç ay sonra, sıra Robespierre'in kendisine geldi. (2. tekrar; 162.5'teki yarım kalmış)
    ('r10', 'AT', 167.72, 0),     # 'sıra' kelimesi: r9'un içinde, görsel için işaret
    ('s1', 171.5, 175.3, 1.0),    # Light da Robespierre de, kendini iyi sanıyordu.
    ('s2', 175.6, 178.7, 0.35),   # Ama ikisinde de aynı cümleyi duyuyoruz:
    ('s3', 178.9, 180.6, 0.5),    # "Doğruyu ben biliyorum.
    ('s4', 180.9, 183.6, 0.35),   # Bu yüzden sizin canınız bana ait."
    ('s5', 191.4, 193.95, 0.9),   # Demek ki iyi niyet de kurtarmıyor. (son tekrar)
    ('s6', 194.4, 198.5, 0.4),    # Kendini haklı sanmak, kötülüğün en iyi kılığı olabilir.
]
t, out, clips = 0.0, {}, []
prev = None
for name, a, b, gap in LINES:
    st = t + gap
    if b is None: out[name] = [st, st + a]; t = st + a; continue
    if a == 'AT':
        p = out[prev]; x = p[0] + (b - p[2]); out[name] = [x, p[1], b]; continue
    s, e = trim(a, b); clips.append((s, e, st)); out[name] = [st, st + e - s, s]; t = st + e - s
    prev = name
END = t + 3.0; out['END'] = END
v = np.zeros(int(END * SR) + SR)
for s, e, st in clips:
    x = X[int(s * SR):int(e * SR)].copy(); f = int(0.012 * SR)
    x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3); i = int(st * SR); v[i:i + len(x)] += x
v = v[:int(END * SR)]
raw = os.path.join(B, 'voice_k4_raw.wav')
w = wave.open(raw, 'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
CH = 'highpass=f=90,equalizer=f=220:t=q:w=1.0:g=-3,equalizer=f=3200:t=q:w=1.2:g=3,lowpass=f=14000,acompressor=threshold=-22dB:ratio=2:attack=10:release=150:makeup=2,loudnorm=I=-16:TP=-1.5:LRA=11'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', CH + ',apad', '-t', str(END), '-ar', str(SR), '-ac', '1', os.path.join(B, 'voice_k4.wav')], check=True)
json.dump(out, open(os.path.join(B, 'k4_zaman.json'), 'w'), indent=0)
for k, v in out.items():
    if k != 'END': print(f'{k:5s} {v[0]:6.2f}-{v[1]:6.2f}')
print('K4 süre', round(END, 2))
