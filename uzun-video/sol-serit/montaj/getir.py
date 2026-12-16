# Görselleri img/meta.json'daki Commons sayfalarından indirir (görseller repoda tutulmuyor). 429 gelirse bekler.
import json, os, urllib.request, urllib.parse, time, subprocess
KOK = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(KOK, 'img')
UA = {'User-Agent': 'BaldiranStudio/1.0 (educational video; free-licensed images)'}
def indir(u, fn):
    for t in range(30):
        try:
            open(fn, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()); return True
        except urllib.error.HTTPError as e:
            w = max(int(e.headers.get('retry-after', '30')), 150) if e.code == 429 else 20 * (t + 1); print('tekrar', e.code, w); time.sleep(w)
        except Exception as e: print('tekrar', e); time.sleep(20 * (t + 1))
    return False
if __name__ == '__main__':
    M = json.load(open(os.path.join(IMG, 'meta.json')))
    for k, v in M.items():
        fn = os.path.join(IMG, k + '.jpg')
        if os.path.exists(fn): continue
        ad = urllib.parse.unquote(v['sayfa'].split('/wiki/')[1])[5:]
        w = 3000 if v['w'] > 3000 else v['w']
        q = urllib.parse.urlencode(dict(action='query', titles='File:' + ad, prop='imageinfo', iiprop='url', iiurlwidth=w, format='json'))
        js = None
        while js is None:
            try: js = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=UA), timeout=60))
            except urllib.error.HTTPError as e: time.sleep(int(e.headers.get('retry-after', '30')) + 5)
        ii = list(js['query']['pages'].values())[0]['imageinfo'][0]; u = ii['url'].split('?')[0]
        # önce upload.wikimedia.org üzerindeki hazır küçük kopya (2560 px, önbellekte), olmazsa özgün dosya
        if v['w'] > 3840:   # Wikimedia yalnız standart küçük boyları verir (…, 1920, 3840)
            yol = u.split('/wikipedia/commons/')[1]; ad_ = yol.split('/')[-1]
            u = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{yol}/3840px-{ad_}'; print(k, u)
        if indir(u, fn + '.dl'):
            subprocess.run(['convert', fn + '.dl[0]', '-resize', '3000x3000>', '-quality', '92', fn]); os.remove(fn + '.dl'); print('ok', k)
        time.sleep(45)
