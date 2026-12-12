import json,urllib.request,urllib.parse,sys,re
UA={'User-Agent':'BaldiranStudio/1.0 (educational video; public domain art)'}
def api(p):
    p.update(format='json');u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
Q=json.load(open('queries.json'))
out={}
import time
for key,q in Q.items():
    time.sleep(5)
    try:
        r=api({'action':'query','generator':'search','gsrsearch':q+' filetype:bitmap','gsrnamespace':6,'gsrlimit':4,'prop':'imageinfo','iiprop':'url|size|extmetadata','iiurlwidth':2400})
        pages=sorted(r.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',9))
        L=[]
        for p in pages:
            ii=p['imageinfo'][0];m=ii.get('extmetadata',{})
            lic=m.get('LicenseShortName',{}).get('value','')
            L.append(dict(t=p['title'],w=ii['width'],h=ii['height'],lic=lic,u=ii.get('thumburl',ii['url'])))
        out[key]=L
        for x in L: print(key,'|',x['t'][:70],'|',x['w'],'x',x['h'],'|',x['lic'])
    except Exception as e: print(key,'ERR',e)
json.dump(out,open('found3.json','w'))
