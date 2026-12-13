# Tüy kalem / kalemle kağıda yazma sesi sentezi (kod ile, telifsiz). Çıkış: kalem-{1..4}.wav 48 kHz mono
import numpy as np, wave
sr=48000
def bant(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr)
    w=np.clip((f-lo*0.7)/(lo*0.3),0,1)*np.clip((hi*1.3-f)/(hi*0.3),0,1)
    return np.fft.irfft(X*w,len(x))
def yumusak(n,hz,rng):
    k=max(2,int(sr/hz)); c=rng.standard_normal(n//k+2)
    return np.interp(np.arange(n),np.arange(len(c))*k,c)
def kalem(sure,seed):
    rng=np.random.default_rng(seed); n=int(sure*sr)
    # bütün süre için önceden süzülmüş gürültüler (kesim kenarında tık olmasın)
    B=[bant(rng.standard_normal(n),lo,hi) for lo,hi in ((1500,3200),(2600,5200),(4000,8000))]
    B=[b/np.abs(b).max() for b in B]
    govde=bant(rng.standard_normal(n),700,1500); govde/=np.abs(govde).max()
    tane=bant((rng.random(n)<.01)*rng.standard_normal(n),3000,8000); tane/=np.abs(tane).max()+1e-9
    env=np.zeros(n); mix=np.zeros((3,n)); t=0.0
    while t<sure-0.05:
        L=rng.uniform(.04,.14) if rng.random()>.2 else rng.uniform(.015,.03); g=rng.uniform(.015,.09)
        a=int(t*sr); m=min(int(L*sr),n-a)
        if m<300: break
        u=np.linspace(0,1,m); e=np.sin(np.pi*u**rng.uniform(.6,1.4))**1.2
        e*=np.clip(1+.5*yumusak(m,45,rng),0.2,2)*rng.uniform(.55,1.0)
        env[a:a+m]=e
        w0=rng.dirichlet([2,2,1]); w1=rng.dirichlet([2,2,1])
        for j in range(3): mix[j,a:a+m]=np.linspace(w0[j],w1[j],m)
        t+=L+g
    y=env*(sum(mix[j]*B[j] for j in range(3))+.25*govde+.5*tane)
    y/=np.abs(y).max()+1e-9; return y*10**(-6/20)
for i,(d,s) in enumerate([(0.9,11),(1.0,23),(0.75,37),(0.6,51)],1):
    y=np.concatenate([kalem(d,s),np.zeros(int(.05*sr))])
    with wave.open(f'kalem-{i}.wav','wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((y*32767).astype(np.int16).tobytes())
print('ok')
