# Kurgulanmış seste kesim kenarlarını tarar: konuşmadan araya (oda sesine) geçişte, son 40 ms hâlâ yüksekse = kırpık kuyruk;
# aradan konuşmaya geçişte ilk 20 ms çok yüksekse = kırpık baş. Kullanım: python3 kenar_kontrol.py kurgu.wav
import sys, subprocess, numpy as np
SR = 16000
A = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
H = SR // 100; n = len(A) // H
db = np.array([20 * np.log10(np.sqrt(np.mean(A[k * H:(k + 1) * H] ** 2)) + 1e-9) for k in range(n)])
ses = db > -45
# aralar: en az 0,25 sn konuşmasız
k = 0; sorun = []
while k < n:
    if not ses[k]:
        j = k
        while j < n and not ses[j]: j += 1
        if j - k >= 25 and k > 5 and j < n - 5:
            once = db[k - 4:k]            # aradan hemen önceki 40 ms
            dus = db[k - 4] - db[k]       # aranın başında ne kadar hızlı düştü
            if db[k - 2] > -33 and dus > 18: sorun.append(('KUYRUK', round(k / 100, 2), round(float(db[k - 2]), 1)))
            if db[j + 1] > -30 and db[j + 1] - db[j - 1] > 22: sorun.append(('BAŞ', round(j / 100, 2), round(float(db[j + 1]), 1)))
        k = j
    else: k += 1
for s in sorun: print(*s)
print(len(sorun), 'şüpheli kenar')
