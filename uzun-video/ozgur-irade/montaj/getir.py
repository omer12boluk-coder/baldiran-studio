# Görselleri img/meta.json'dan Commons'tan indirir (repoya girmez). 'baslik' yoksa 'ara' ile arar; 429 gelirse bekler.
import json, os, sys, urllib.request, urllib.parse, time, subprocess
KOK = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(KOK, 'img')
sys.path.insert(0, os.path.join(KOK, '..', '..', 'sol-serit', 'montaj'))
from getir import indir, UA
def api(q):
    while True:
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q), headers=UA), timeout=60))
        except urllib.error.HTTPError as e: print('api', e.code, flush=True); time.sleep(max(60, int(e.headers.get('retry-after', '60'))))
M = json.load(open(os.path.join(IMG, 'meta.json')))
for k, v in M.items():
    fn = os.path.join(IMG, k + '.jpg')
    if os.path.exists(fn): continue
    if 'baslik' not in v:
        js = api(dict(action='query', list='search', srsearch=v['ara'], srnamespace=6, srlimit=5, format='json'))
        if 'query' not in js or not js['query']['search']: print('bulunamadı', k, js.get('error'), flush=True); continue
        v['baslik'] = js['query']['search'][0]['title'][5:]; print(k, '->', v['baslik'], flush=True)
        json.dump(M, open(os.path.join(IMG, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
    js = api(dict(action='query', titles='File:' + v['baslik'], prop='imageinfo', iiprop='url|size', format='json'))
    ii = list(js['query']['pages'].values())[0]['imageinfo'][0]; u = ii['url'].split('?')[0]
    if ii['width'] > 3840:
        yol = u.split('/wikipedia/commons/')[1]; u = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{yol}/3840px-{yol.split("/")[-1]}'
    v['sayfa'] = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(v['baslik'].replace(' ', '_'))
    json.dump(M, open(os.path.join(IMG, 'meta.json'), 'w'), ensure_ascii=False, indent=1)
    if indir(u, fn + '.dl'):
        subprocess.run(['convert', fn + '.dl[0]', '-resize', '3000x3000>', '-quality', '92', fn]); os.remove(fn + '.dl'); print('ok', k, flush=True)
    time.sleep(45)
