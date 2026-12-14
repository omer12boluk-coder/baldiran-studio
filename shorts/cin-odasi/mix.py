# Çin Odası Short miksi: Ömer'in sesi + Satie Gnossienne 3 (konuşmada kısılır, nefes duraklarında hafifçe iner, kesilmez)
# + animasyon sesleri (telefon tuşları, gönder, gelen, terminal tuşları; short.py'deki harflerle aynı an) + damga. -14 LUFS.
#   python3 mix.py cikti.wav
import sys, subprocess, numpy as np
sys.argv_ = sys.argv; sys.argv = ['x']
import short as s
O = sys.argv_[1]
SR = 48000
MON = s.REPO + '/uzun-video/cin-odasi/montaj'
V = s.KOK + '/ses/kisa-ses.wav'; M = MON + '/klasik/g3.ogg'
D = s.TOPLAM; N = int(D * SR)

def oku(f):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
def vuruslar(x, esik_db=-30, ara=0.07, boy=0.075):
    """Uzun bir yazma kaydından tek tek tuş vuruşlarını kes (uzun videonun anim_sfx.py'si ile aynı)."""
    m = np.abs(x).max(1); h = int(0.004 * SR)
    env = np.convolve(m, np.ones(h) / h, 'same'); th = 10 ** (esik_db / 20)
    out = []; i = 0; n = int(boy * SR); pre = int(0.004 * SR)
    while i < len(env) - n:
        if env[i] > th and env[i] >= env[max(0, i - 1)]:
            a = max(0, i - pre); q = x[a:a + n].copy(); f = int(0.03 * SR)
            q[-f:] *= np.linspace(1, 0, f, dtype=np.float32)[:, None]; q[:pre] *= np.linspace(0, 1, pre, dtype=np.float32)[:, None]
            pk = np.abs(q).max()
            if pk > th * 1.5: out.append(q / pk)
            i += int(ara * SR)
        else: i += 1
    return out

rng = np.random.default_rng(7); S = np.zeros((N, 2), np.float32)
tus = vuruslar(oku(MON + '/sfx/klavye.mp3')); trm = vuruslar(oku(MON + '/sfx/terminal.mp3'), -28, 0.09, 0.11)
tek = {'gonder': oku(MON + '/sfx/gonder.mp3'), 'gelen': oku(MON + '/sfx/gelen.mp3'), 'damga': oku('/mnt/project-files/baldiran/buridan/sfx/damga.mp3')}
for k in tek: tek[k] /= np.abs(tek[k]).max()
lv = {'tus': -21, 'term': -18, 'gonder': -12, 'gelen': -11, 'damga': -9}; sayi = {}
for t, k in s.olaylar():
    q = tus[rng.integers(len(tus))] if k == 'tus' else trm[rng.integers(len(trm))] if k == 'term' else tek[k]
    gg = 10 ** ((lv[k] + (rng.uniform(-2, 1) if k in ('tus', 'term') else 0)) / 20)
    i = int(t * SR); q = q[:N - i]; S[i:i + len(q)] += q * gg; sayi[k] = sayi.get(k, 0) + 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', '/tmp/cs_sfx.wav'],
               input=S.tobytes(), check=True)

# nefes durakları: parçalar arası boşluklar ve son
pp = s.K['parcalar']
dur = [(a['son'], b['bas']) for a, b in zip(pp, pp[1:])] + [(pp[-1]['son'], D)]
vol = '+'.join(f"(between(t,{a+.15:.2f},{c-.15:.2f}))" for a, c in dur)
fc = [f"[0:a]aresample=48000,aformat=channel_layouts=mono,apad=whole_dur={D},asplit=2[v1][key];[v1]aformat=channel_layouts=stereo[v]",
      f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D},asetpts=N/SR/TB,volume=9.9dB,afade=t=in:d=0.8,afade=t=out:st={D-1.8:.2f}:d=1.78[m0]",
      "[key]aformat=channel_layouts=stereo[k];[m0][k]sidechaincompress=threshold=0.015:ratio=8:attack=30:release=500[md0]",
      f"[md0]volume='1-0.29*min(1,{vol})':eval=frame[md]",
      f"[2:a]aresample=48000,apad=whole_dur={D}[sfx]",
      f"[v][md][sfx]amix=inputs=3:normalize=0,atrim=0:{D}[o]"]
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', V, '-i', M, '-i', '/tmp/cs_sfx.wav', '-filter_complex', ';'.join(fc),
                '-map', '[o]', '-c:a', 'pcm_s24le', '/tmp/cs_premix.wav'], check=True)
out = subprocess.run(['ffmpeg', '-hide_banner', '-i', '/tmp/cs_premix.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float([l for l in out.splitlines() if l.strip().startswith('I:')][-1].split()[1])
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '/tmp/cs_premix.wav', '-af', f"volume={-14-I:.2f}dB,alimiter=limit=0.84:attack=5:release=50:level=0,atrim=0:{D}",
                '-ar', '48000', '-c:a', 'pcm_s16le', O], check=True)
print(subprocess.run(['ffmpeg', '-hide_banner', '-i', O, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.splitlines()[-8:])
print('nefes:', [(round(a, 2), round(c, 2)) for a, c in dur]); print('sfx:', sayi, len(tus), len(trm))
