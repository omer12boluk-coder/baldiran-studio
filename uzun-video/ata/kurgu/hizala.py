# Ömer'in kayıtları gelince: python3 hizala.py k1.m4a k2.m4a k3.m4a k4.m4a
# 1) her kaydı faster-whisper (small, tr) ile kelime zamanlı yazıya döker
# 2) kelimeleri prompter satırlarına eşler (difflib), her satırın başlangıç/bitişini bulur
# 3) klip yerlerinde sese boşluk açarak voice.wav'ı kurar, zaman.json'u yazar
# Sonra: ./render.sh  (görüntü ve ses yeni zamanlara oturur)
import sys, os, re, json, difflib, subprocess, numpy as np, wave
import satir
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000
os.environ.setdefault('HF_HUB_OFFLINE', '1')

def norm(w): return re.sub(r"[^a-zçğıöşüâî0-9]", '', w.lower().replace('İ', 'i').replace('I', 'ı'))
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def words_of(path):
    from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8')
    a = load(path)[::3]  # 16 kHz
    segs, _ = m.transcribe(a, language='tr', word_timestamps=True, vad_filter=False,
                           initial_prompt='Tonga, Ata, Stephen, Sione, Kolo, Mano, Golding, Warner, Bregman, Salisbury')
    return [(w.start, w.end, norm(w.word)) for s in segs for w in s.words if norm(w.word)]

def align(lines, words):
    """satır -> (başlangıç, bitiş) kaydın içinde"""
    sw = []; owner = []
    for li, L in enumerate(lines):
        for w in L['txt'].split():
            if norm(w): sw.append(norm(w)); owner.append(li)
    hw = [w[2] for w in words]
    sm = difflib.SequenceMatcher(None, sw, hw, autojunk=False)
    m = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): m[a + k] = b + k
    res = {}
    for li, L in enumerate(lines):
        idx = [m[k] for k in range(len(sw)) if owner[k] == li and k in m]
        if idx: res[L['id']] = [words[min(idx)][0], words[max(idx)][1]]
    # eşleşmeyenleri komşulardan doldur
    ids = [L['id'] for L in lines]
    for j, i in enumerate(ids):
        if i not in res:
            prev = next((res[ids[q]][1] for q in range(j - 1, -1, -1) if ids[q] in res), 0.0)
            nxt = next((res[ids[q]][0] for q in range(j + 1, len(ids)) if ids[q] in res), prev + 2)
            res[i] = [prev + 0.1, max(prev + 0.2, nxt - 0.1)]
    return res

if __name__ == '__main__':
    files = sys.argv[1:]
    allL = satir.satirlar(); Z = {}; voice = []; T = 0.0
    for k, f in enumerate(files, 1):
        lines = [L for L in allL if L['k'] == k]
        tl = [L for L in lines if L['txt']]
        a = load(f); ws = words_of(f); r = align(tl, ws)
        json.dump(ws, open(os.path.join(B, f'k{k}_words.json'), 'w'), ensure_ascii=False)
        first = r[tl[0]['id']][0]; last_t = r[tl[-1]['id']][1]
        cur = max(0.0, first - 0.4)        # kaydın baştaki 3 sn sessizliği atılır
        for j, L in enumerate(lines):
            if L['txt']:
                s, e = r[L['id']]; Z[L['id']] = [round(T + s - cur, 3), round(T + e - cur, 3)]
            else:  # klip: önceki satırın bitişinden kes, klip süresi kadar boşluk
                pe = r[lines[j - 1]['id']][1] + 0.25
                voice.append(a[int(cur * SR):int(pe * SR)]); T += pe - cur; cur = pe
                d = float(re.search(r'~(\d+)', L['klip']).group(1))
                Z[L['id']] = [round(T + 0.15, 3), round(T + d - 0.1, 3)]
                voice.append(np.zeros(int((d + 0.3) * SR), np.float32)); T += d + 0.3
        tail = min(len(a) / SR, last_t + max(1.0, lines[-1]['sus'] or 1.0))
        voice.append(a[int(cur * SR):int(tail * SR)]); T += tail - cur
        voice.append(np.zeros(int(0.6 * SR), np.float32)); T += 0.6
        print(f'KAYIT {k}: {len(tl)} satır, {len(ws)} kelime, eşleşen {len(r)}')
    Z['END'] = round(T + 1.5, 3)
    v = np.concatenate(voice)
    # ses yüksekliği: konuşma -18 dB RMS civarı
    rms = np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2)) + 1e-9; v = np.clip(v * (0.125 / rms), -1, 1)
    w = wave.open(os.path.join(B, 'voice.wav'), 'w'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    st = np.repeat((v * 32767).astype(np.int16)[:, None], 2, 1); w.writeframes(st.tobytes()); w.close()
    json.dump(Z, open(os.path.join(B, 'zaman.json'), 'w'), indent=0)
    print('zaman.json + voice.wav hazır, süre', Z['END'])
