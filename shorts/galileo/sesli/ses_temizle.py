# Galileo: Ömer'in kurgulanmış sesini temizler. Orijinale dokunmaz.
# 1) nefes/ağız sesi kapısı: konuşma dışındaki kısık bölgeleri -24 dB kısar (10 ms RMS, eşik -32 dBFS,
#    konuşmadan 50 ms önce açılır, 120 ms sonra kapanır, 15 ms yumuşatma)
# 2) adeclick (ağız şaklamaları) + hafif deesser
# 3) baldiran/ses-isle.sh zinciri (EQ, kompresör, loudnorm -14 LUFS)
import subprocess, numpy as np, wave
sr=48000
x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i','kurgu-ses.wav','-f','s16le','-ac','1','-ar',str(sr),'-'],capture_output=True).stdout,dtype=np.int16).astype(np.float64)/32768
fr=int(.01*sr); n=len(x)//fr
db=20*np.log10(np.sqrt((x[:n*fr].reshape(n,fr)**2).mean(1))+1e-9)
sp=db>-32
m=sp.copy()
for k in range(1,6): m[:-k]|=sp[k:]      # 50 ms önce aç
for k in range(1,13): m[k:]|=sp[:-k]     # 120 ms sonra kapat
g=np.where(m,1.0,10**(-24/20))
g=np.repeat(g,fr); g=np.concatenate([g,np.full(len(x)-len(g),g[-1])])
k=np.hanning(int(.015*sr)); k/=k.sum(); g=np.convolve(g,k,mode='same')
y=(x*g*32767).clip(-32768,32767).astype(np.int16)
with wave.open('ses-kapili.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','ses-kapili.wav','-af','adeclick=w=55:o=75:t=2,deesser=i=0.25:m=0.5:f=0.5','-c:a','pcm_s24le','ses-declick.wav'],check=True)
subprocess.run(['bash','/mnt/project-files/baldiran/ses-isle.sh','ses-declick.wav','galileo-ses-islenmis.m4a'],check=True)
print('kapalı oran',1-m.mean())
