"""Animasyon sesleri (13 Ara, Ömer: "bazı kısımlarda animasyon sesleri olmalı").
Telefon sohbetinde her harfe bir dokunuş, gönderilen mesaja 'gönder', gelen cevaba 'gelen' sesi;
ELİZA terminalinde her harfe eski klavye vuruşu. Zamanlar plan.py'deki katmanlardan okunur,
böylece ses ekrandaki harfle aynı karede olur. Dosyalar sfx/ altında (Epidemic, repoya girmez)."""
import subprocess, numpy as np, plan
SR = 48000
def _oku(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
def _vuruslar(x, esik_db=-30, ara=0.07, boy=0.075):
    """Uzun bir yazma kaydından tek tek tuş vuruşlarını kes."""
    m = np.abs(x).max(1); h = int(0.004 * SR)
    env = np.convolve(m, np.ones(h) / h, 'same'); th = 10 ** (esik_db / 20)
    out = []; i = 0; n = int(boy * SR); pre = int(0.004 * SR)
    while i < len(env) - n:
        if env[i] > th and env[i] >= env[max(0, i - 1)]:
            a = max(0, i - pre); s = x[a:a + n].copy(); f = int(0.03 * SR)
            s[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]; s[:pre] *= np.linspace(0, 1, pre, dtype=np.float32)[:, None]
            pk = np.abs(s).max()
            if pk > th * 1.5: out.append(s / pk)
            i += int(ara * SR)
        else: i += 1
    return out
def olaylar():
    """[(saniye, tür)]: tür = 'tus' (telefon), 'gonder', 'gelen', 'term' (terminal)."""
    ev = []
    for sh in plan.TL:
        a, b = sh['start'], sh['start'] + sh['dur']
        for o in sh.get('ov', []):
            if o[0] == 'phone':
                for e in plan.resolved(sh, o):
                    if e[0] == 'yaz':
                        _, m, t0, t1 = e; n = len(m)
                        ev += [(a + t0 + (t1 - t0) * k / n, 'tus') for k in range(1, n + 1) if m[k - 1] != ' ' or k % 2]
                        ev.append((a + t1, 'gonder'))
                    elif e[0] == 'akis': ev.append((a + e[2], 'gelen'))
            elif o[0] == 'term':
                sat, t_in = plan.resolved(sh, o)
                for m, t0, t1 in sat:
                    if t0 < 0 or not m: continue
                    ev += [(a + t0 + (t1 - t0) * k / len(m), 'term') for k in range(1, len(m) + 1) if m[k - 1] != ' ']
    return sorted(e for e in ev if e[0] >= 0)
def yap(N, db_tus=-21, db_term=-18, db_gonder=-12, db_gelen=-11):
    rng = np.random.default_rng(7); S = np.zeros((N, 2), np.float32)
    tus = _vuruslar(_oku('sfx/klavye.mp3')); trm = _vuruslar(_oku('sfx/terminal.mp3'), -28, 0.09, 0.11)
    tek = {'gonder': _oku('sfx/gonder.mp3'), 'gelen': _oku('sfx/gelen.mp3')}
    for k in tek: tek[k] /= np.abs(tek[k]).max()
    lv = {'tus': db_tus, 'term': db_term, 'gonder': db_gonder, 'gelen': db_gelen}; sayi = {}
    for t, k in olaylar():
        if k == 'tus': s = tus[rng.integers(len(tus))]
        elif k == 'term': s = trm[rng.integers(len(trm))]
        else: s = tek[k]
        g = 10 ** ((lv[k] + (rng.uniform(-2, 1) if k in ('tus', 'term') else 0)) / 20)
        i = int(t * SR); s = s[:N - i]; S[i:i + len(s)] += s * g; sayi[k] = sayi.get(k, 0) + 1
    return S, sayi, len(tus), len(trm)
if __name__ == '__main__':
    for t, k in olaylar(): print(round(t, 2), k)
