import json,urllib.request,urllib.parse,time,os,re
UA={'User-Agent':'BaldiranStudio/1.0 (educational video; public domain art)'}
want=json.load(open('dl.json')); allf={}
for fn in ['found1.json','found2.json','found3.json']:
    for k,L in json.load(open(fn)).items():
        for x in L: allf[x['t']]=x
meta=json.load(open('img/meta.json')) if os.path.exists('img/meta.json') else {}
STD=[3840,1920,1280,960,500]
for k,pref in want.items():
    m=[x for t,x in allf.items() if t.startswith(pref)]
    if not m: print('NOMATCH',k); continue
    x=m[0]; meta[k]=x
    if os.path.exists(f'img/{k}.jpg'): continue
    u=x['u'].split('?')[0]
    mm=re.match(r'https://(?:upload|thumb).wikimedia.org/wikipedia/commons/(thumb/)?([0-9a-f]/[0-9a-f]{2})/([^/]+)',u)
    h,name=mm.group(2),mm.group(3)
    sz=next(s for s in STD if s<x['w'] and s<=1920) if x['w']>500 else None
    url=f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h}/{name}/{sz}px-{name}' if sz else u
    if name.lower().endswith(('.tif','.tiff')): url+='.jpg'
    for tr in range(3):
        try:
            data=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
            open(f'img/{k}.jpg','wb').write(data); print('ok',k,sz,len(data),x['lic']); break
        except Exception as e:
            print('retry',k,sz,e); time.sleep(40)
    time.sleep(8)
json.dump(meta,open('img/meta.json','w'),ensure_ascii=False,indent=0)
print('DONE')
