# Çin Odası (Galileo zincirinin aynısı): kurgulanmış sesi temizler (1. turdan daha derin). Orijinale dokunmaz.
# 0) hafif FFT gürültü azaltma (afftdn nr=10, oda uğultusu/hışırtı)
# 1) nefes/ağız sesi kapısı: konuşma dışı -36 dB (1. turda -24), 10 ms RMS, eşik -32 dBFS,
#    konuşmadan 30 ms önce açılır (1. turda 50), 140 ms sonra kapanır, 15 ms yumuşatma
# 2) adeclick + daha güçlü deesser + 3.2 kHz'de hafif sertlik kesme (-1.5 dB)
# 3) baldiran/ses-isle.sh zinciri (EQ, kompresör, loudnorm -14 LUFS)
import subprocess, numpy as np, wave, sys
sr=48000
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','kurgu-ses-kes.wav','-af','afftdn=nr=10:nf=-58:tn=1','-c:a','pcm_s24le','ses-dn.wav'],check=True)
x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','ses-dn.wav','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,dtype=np.int16).astype(np.float64)/32768
fr=int(.01*sr); n=len(x)//fr
db=20*np.log10(np.sqrt((x[:n*fr].reshape(n,fr)**2).mean(1))+1e-9)
sp=db>-32
m=sp.copy()
for k in range(1,4): m[:-k]|=sp[k:]
for k in range(1,15): m[k:]|=sp[:-k]
# kelime arası kısa boşluklarda (<300 ms) kapı kapanmasın: "böyle bir söz" gibi yerlerde ses kesik duyulmasın (13 Ara düzeltmesi)
i=0
while i<len(m):
    if not m[i]:
        j=i
        while j<len(m) and not m[j]: j+=1
        if i>0 and j<len(m) and j-i<30: m[i:j]=True
        i=j
    else: i+=1
g=np.where(m,1.0,10**(-36/20))
g=np.repeat(g,fr); g=np.concatenate([g,np.full(len(x)-len(g),g[-1])])
k=np.hanning(int(.015*sr)); k/=k.sum(); g=np.convolve(g,k,mode='same')
y=(x*g*32767).clip(-32768,32767).astype(np.int16)
with wave.open('ses-kapili.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','ses-kapili.wav','-af','adeclick=w=55:o=75:t=2,deesser=i=0.4:m=0.5:f=0.5,equalizer=f=3200:t=q:w=1.2:g=-1.5','-c:a','pcm_s24le','ses-declick.wav'],check=True)
subprocess.run(['bash','/mnt/project-files/baldiran/ses-isle.sh','ses-declick.wav','kurgu-ses-islenmis.m4a'],check=True)
print('kapalı oran',1-m.mean())
