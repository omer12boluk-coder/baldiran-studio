# Farklı günlerde/mesafede çekilmiş kayıtların tınısını ilk kayda (referans) eşitler.
# Kullanım: python3 voice/eqmatch.py voice/omer447.m4a voice/omer450.m4a [voice/omer453.m4a ...]
#   ilk dosya referans; diğerleri için <ad>eq.wav üretir (firequalizer, ±8 dB sınırlı).
# Theseus'ta 450 kaydı 1-3 kHz'de ~5 dB koyuydu; bununla düzeltildi, voice_map eq.wav'lara bakıyor.
import numpy as np, subprocess, sys
def load(f):
    r = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','48000','-f','f32le','-'], capture_output=True); return np.frombuffer(r.stdout, np.float32)
def ltas(x):
    n = 4096; fr = x[:len(x)//n*n].reshape(-1, n)
    rms = 20*np.log10(np.sqrt((fr**2).mean(1))+1e-9); v = fr[rms > np.percentile(rms, 55)]
    S = (np.abs(np.fft.rfft(v*np.hanning(n), axis=1))**2).mean(0); return S/S.sum()
fq = np.fft.rfftfreq(4096, 1/48000)
ref = ltas(load(sys.argv[1]))
cent = [100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500]
for f in sys.argv[2:]:
    S = ltas(load(f)); g = []
    for c in cent:
        m = (fq >= c/2**(1/6)) & (fq < c*2**(1/6)); g.append(10*np.log10(ref[m].sum()/S[m].sum()))
    g = np.array(g); g = np.convolve(np.pad(g, 1, mode='edge'), [.25,.5,.25], 'valid'); g = np.clip(g-np.median(g), -8, 8)
    ent = ';'.join('entry(%d,%.1f)' % (c, x) for c, x in zip(cent, g))
    print(f, ' '.join('%d:%.1f' % (c, x) for c, x in zip(cent, g)))
    out = f.rsplit('.', 1)[0] + 'eq.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',"firequalizer=gain_entry='%s'" % ent,'-ar','48000','-ac','1',out], check=True)
