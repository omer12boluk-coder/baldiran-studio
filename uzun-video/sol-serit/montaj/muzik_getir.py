# musik.json'daki kamu malı kayıtları Commons'tan klasik/ klasörüne indirir (repoya girmez).
import json, os, urllib.request, urllib.parse, time
from getir import indir, UA
KOK = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(KOK, 'klasik'); os.makedirs(D, exist_ok=True)
for m in json.load(open(os.path.join(KOK, 'musik.json'))):
    fn = os.path.join(D, m['dosya'])
    if os.path.exists(fn): continue
    ad = urllib.parse.unquote(m['sayfa'].split('/wiki/')[1])
    q = urllib.parse.urlencode(dict(action='query', titles=ad, prop='imageinfo', iiprop='url', format='json'))
    js = None
    while js is None:
        try: js = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=UA), timeout=60))
        except urllib.error.HTTPError as e: time.sleep(max(int(e.headers.get('retry-after', '30')), 60))
    u = list(js['query']['pages'].values())[0]['imageinfo'][0]['url'].split('?')[0]; print(m['dosya'], u)
    if indir(u, fn + '.dl'): os.rename(fn + '.dl', fn); print('ok', m['dosya'])
    time.sleep(45)
