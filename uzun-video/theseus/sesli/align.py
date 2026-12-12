import json,re,difflib,sys
B=json.load(open('blocks.json'))
ones=['','bir','iki','üç','dört','beş','altı','yedi','sekiz','dokuz'];tens=['','on','yirmi','otuz','kırk','elli','altmış','yetmiş','seksen','doksan']
def n2t(n):
    if n==0:return 'sıfır'
    s=''
    if n>=1000: s+=('' if n//1000==1 else n2t(n//1000))+'bin'; n%=1000
    if n>=100: s+=('' if n//100==1 else ones[n//100])+'yüz'; n%=100
    return s+tens[n//10]+ones[n%10]
TR=str.maketrans('çğıöşüâîû','cgiosuaiu')
def norm(t):
    t=t.replace('İ','i').replace('I','ı').lower()
    t=re.sub(r'\d+',lambda m:' '+n2t(int(m.group()))+' ',t)
    t=t.translate(TR); t=re.sub(r"[^a-z ]",' ',t)
    return ' '.join(t.split())
W=[]
for f,tag in [('../voice/w447.json','447'),('../voice/w448.json','448')]:
    off=0 if tag=='447' else 10000
    for s,e,w,p in json.load(open(f)):
        n=norm(w)
        if n: W.append(dict(f=tag,s=s,e=e,w=w,n=n,T=s+off))
blocks=[b for b in B if b['sid'] not in ('e1','e2','e3','e3b','e4','e5','e6','e7','f1','f2','f3')]
DIFF=[]; pos=0; out={}; tprev=0
for b in blocks:
    bt=norm(b['text']); L=len(bt.split())
    best=[];  # (score,i,j)
    for i in range(pos,len(W)):
        if W[i]['T']>W[pos]['T']+140: break
        for j in range(i+max(1,int(L*.75)),min(len(W),i+int(L*1.3)+2)):
            wt=' '.join(x['n'] for x in W[i:j])
            r=difflib.SequenceMatcher(None,bt,wt,autojunk=False).ratio()
            best.append((r,i,j))
    m=max(r for r,_,_ in best)
    # latest take whose score within .06 of max
    cand=[c for c in best if c[0]>=m-.06]
    # among those pick latest start, then best score for that start
    li=max(c[1] for c in cand); c=max([c for c in cand if W[li]['T']-6<=W[c[1]]['T']<=W[li]['T']+1])
    r,i,j=c
    out[b['sid']]=dict(file='omer'+W[i]['f'],a=round(W[i]['s'],2),b=round(W[j-1]['e'],2),score=round(r,3),t=b['t'])
    DIFF.append((b,W[i:j])); print(b['t'],b['sid'],W[i]['f'],round(W[i]['s'],2),round(W[j-1]['e'],2),'max%.2f got%.2f'%(m,r),'|',' '.join(x['w'] for x in W[i:j]))
    pos=j
json.dump(out,open('align_raw.json','w'),ensure_ascii=False,indent=0)

import pickle; pickle.dump((DIFF,W),open('align_dbg.pkl','wb'))
