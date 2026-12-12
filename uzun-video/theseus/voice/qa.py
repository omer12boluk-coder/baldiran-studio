import numpy as np,subprocess,sys
def load(f,sr=48000):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32),sr
for f in sys.argv[1:]:  # kullanım: python3 voice/qa.py voice/omer447.m4a ...
    x,sr=load(f); n=int(.05*sr); m=len(x)//n; fr=x[:m*n].reshape(m,n)
    rms=20*np.log10(np.sqrt((fr**2).mean(1))+1e-9)
    pk=20*np.log10(np.abs(x).max()); clip=int((np.abs(x)>0.98).sum())
    nf=np.percentile(rms,5); sp=np.percentile(rms,90)
    # low-freq rumble/pops: energy <100Hz per frame vs total
    X=np.abs(np.fft.rfft(fr*np.hanning(n),axis=1))**2; fq=np.fft.rfftfreq(n,1/sr)
    lo=10*np.log10(X[:,fq<90].sum(1)+1e-12); tot=10*np.log10(X.sum(1)+1e-12)
    pops=np.where((lo-tot>-3)&(rms>nf+20))[0]
    quiet=rms<nf+6
    hum=10*np.log10(X[quiet][:, (fq>45)&(fq<55)].sum()/X[quiet].sum()+1e-12)
    hiss=10*np.log10(X[quiet][:, fq>4000].sum()/X[quiet].sum()+1e-12)
    # decay after speech: speech frame followed by silence; measure dB drop over next 150ms
    sp_th=nf+25; dec=[]
    for i in range(1,m-4):
        if rms[i-1]>sp_th and rms[i]<rms[i-1]-6:
            dec.append(rms[i-1]-rms[i+2])
    print(f"== {f}: len {len(x)/sr:.1f}s peak {pk:.1f} dBFS clipped {clip} | noise floor {nf:.1f} dB speech(p90) {sp:.1f} => SNR {sp-nf:.1f} dB | hum50 {hum:.1f} dB of quiet energy, hiss>4k {hiss:.1f} dB | pops/handling frames {len(pops)} at {[round(p*0.05,1) for p in pops[:15]]} | median 150ms tail drop {np.median(dec):.1f} dB (n={len(dec)})")
    # loud peaks near clip
    hot=np.where(np.abs(x)>0.89)[0]
    if len(hot): print('  hot peaks at s:',sorted(set(np.round(hot/sr,1)))[:20])
