# Kurgulanmış seste kelime olmayan sesleri bulur: sessizliğe bitişik, en az 0,2 sn süren sessiz harf gibi (ötümsüz) bölgeler
# = nefes, öksürük, ağız sesi. --sil verilirse bunları sessizliğe çevirir (yumuşak geçişle).
import sys, subprocess, numpy as np, json
f = sys.argv[1]; SR = 48000; H = int(.01 * SR); N = int(.03 * SR)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
A = np.frombuffer(raw, np.float32).copy(); nf = (len(A) - N) // H
db = np.zeros(nf); fl = np.zeros(nf); w = np.hanning(N)
for k in range(nf):
    x = A[k * H:k * H + N]; e = np.sqrt(np.mean(x * x)) + 1e-9; db[k] = 20 * np.log10(e)
    S = np.abs(np.fft.rfft(x * w))[5:] + 1e-9; fl[k] = np.exp(np.mean(np.log(S))) / np.mean(S)
ses = db > -45; sesli = ses & (fl < .22)           # sesli (ünlü) çerçeveler
bolge = []; k = 0
while k < nf:
    if ses[k] and not sesli[k]:
        j = k
        while j < nf and ses[j] and not sesli[j]: j += 1
        dur = (j - k) * .01; once = k > 0 and not ses[k - 1]; sonra = j >= nf or not ses[j]
        oncesessiz = k >= 8 and not ses[k - 8:k].any(); sonrasessiz = j + 8 <= nf and not ses[j:j + 8].any()
        if dur >= .18 and (oncesessiz or sonrasessiz) and not sesli[max(0,k-4):k].any() and not sesli[j:j+4].any():
            bolge.append((round(k * .01, 2), round(j * .01, 2), round(float(db[k:j].max()), 1), round(float(fl[k:j].mean()), 2)))
        k = j
    else: k += 1
for b in bolge: print(*b)
print(len(bolge), 'bölge')
if '--sil' in sys.argv:
    for a, b, *_ in bolge:
        i, j = int(a * SR), int(b * SR); f2 = int(.01 * SR)
        A[i:j] = 0; A[max(0, i - f2):i] *= np.linspace(1, 0, min(f2, i)); A[j:j + f2] *= np.linspace(0, 1, len(A[j:j + f2]))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', sys.argv[2]], input=A.tobytes())
