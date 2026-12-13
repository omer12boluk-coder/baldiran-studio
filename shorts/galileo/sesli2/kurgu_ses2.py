# Ömer'in 2. kaydından (13 Ara) Short sesini keser + zaman.json üretir. Orijinale dokunmaz. Sadece kesme + kısa fade.
import subprocess, json, sys
SRC='/mnt/project-files/baldiran/galileo/ses/galileo-kayit2-orijinal.m4a'
WORDS=sys.argv[1]  # whisper kelimeleri [[w,bas,son],...]
# (bas, son, sonraki boşluk, satırlar)
SEG=[(3.50,8.40,.55,'A'),(14.95,20.70,.30,'L3'),(21.76,28.40,.35,'L4'),(29.08,33.15,.55,'L5'),
     (34.55,42.80,.45,'L6'),(53.08,61.48,.45,'L7'),(71.82,76.05,.25,'L8'),(76.78,82.92,.45,'L8'),(83.74,88.50,0,'L9')]
LEAD=0.15; KART=2.4
# yeni zaman çizelgesi
pos=LEAD; segs=[]
for a,b,g,l in SEG:
    segs.append((a,b,pos,l)); pos+=(b-a)+g
son_konusma=segs[-1][2]+(SEG[-1][1]-SEG[-1][0])
kart_bas=round(son_konusma+0.45,2); TOP=round(kart_bas+KART,2)
parts=[]
for i,(a,b,g,l) in enumerate(SEG):
    d=b-a
    parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={d-0.03:.3f}:d=0.03,apad=pad_dur={g}[s{i}]")
fc=';'.join(parts)+';'+''.join(f'[s{i}]' for i in range(len(SEG)))+f"concat=n={len(SEG)}:v=0:a=1,adelay={int(LEAD*1000)},apad=whole_dur={TOP}[o]"
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',SRC,'-filter_complex',fc,'-map','[o]','-ar','48000','-ac','1','-c:a','pcm_s16le','kurgu-ses.wav'],check=True)
# kelimeleri eşle
W=json.load(open(WORDS))
kel=[]
for w,s,e in W:
    best=None
    for a,b,p,l in segs:
        ov=min(b,e)-max(a,s)
        if ov>0.04 and (best is None or ov>best[0]): best=(ov,a,b,p,l)
    if best:
        _,a,b,p,l=best
        ns=p+max(0,s-a); ne=p+min(b-a,e-a)
        kel.append([w,round(ns,2),round(ne,2),l])
# satır: A -> L1 / L2 ('Yine' ile başlar)
for i,k in enumerate(kel):
    if k[3]=='A':
        if k[0]=='Yine':
            for kk in kel[i:]:
                if kk[3]=='A': kk[3]='L2'
            break
        k[3]='L1'
# metin düzeltmeleri
DUZ={'Hikayeyi':'Hikâyeyi','Hikaye':'Hikâye','Hakimlerin':'Hâkimlerin'}
SAYI=[(['bin','altı','yüz','otuz','üç.'],'1633.'),(['bin','yedi','yüz','elli',"yedi'de"],"1757'de"),(['yüz','on','beş'],'115')]
out=[];i=0
while i<len(kel):
    hit=False
    for seq,rep in SAYI:
        if [k[0] for k in kel[i:i+len(seq)]]==seq:
            out.append([rep,kel[i][1],kel[i+len(seq)-1][2],kel[i][3]]); i+=len(seq); hit=True; break
    if hit: continue
    k=kel[i]; out.append([DUZ.get(k[0],k[0])]+k[1:]); i+=1
for i,k in enumerate(out):
    if k[0]=='Yine' and i+2<len(out) and out[i+1][0]=='de' and out[i+2][0]=='dönüyor.':
        k[0]='"Yine'; out[i+2][0]='dönüyor."'
# satır sınırları
ids=['L1','L2','L3','L4','L5','L6','L7','L8','L9']
bas={}
for k in out: bas.setdefault(k[3],k[1])
satir=[]
for j,l in enumerate(ids):
    b=0.0 if l=='L1' else round(bas[l]-0.12,2)
    satir.append({'id':l,'bas':b})
for j in range(len(satir)-1): satir[j]['son']=satir[j+1]['bas']
satir[-1]['son']=kart_bas
satir.append({'id':'KART','bas':kart_bas,'son':TOP})
json.dump({'satirlar':satir,'kelimeler':[{'w':w,'bas':s,'son':e} for w,s,e,l in out],'toplam':TOP},open('zaman.json','w'),ensure_ascii=False,indent=1)
print(satir); print(len(out),'kelime', TOP)
print(' | '.join(f"{k[3]}:{k[0]}" for k in out))
